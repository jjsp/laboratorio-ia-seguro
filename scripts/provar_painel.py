"""Prova (Fase 5, passo 2; ADR-011): o painel (Langfuse) recebe metadados, nunca o corpo.

Uso (dentro de ecossistema-ia/, com o Langfuse no ar):  uv run python scripts/provar_painel.py

Manda ao gateway pedidos com uma FRASE-MARCADOR inventada (nova a cada rodada) e confere:
  A. o porteiro recusa os cabeçalhos com que o cliente mexe no registro;
  B. a chamada aceita aparece no Langfuse com motor, tokens e as duas etiquetas do porteiro,
     e com a pergunta e a resposta apagadas;
  C. a frase-marcador e a chave mestra do gateway NÃO estão em nenhum lugar onde o Langfuse
     guarda dados: Postgres, ClickHouse, eventos brutos no MinIO, Redis e os logs dos containers;
  E. o rastro do agente ReAct (modelo simulado, arquivo inventado) chega só com metadados;
  D. o Langfuse está fechado: cadastro recusado, só a porta 127.0.0.1:3100, bancos sem internet.
O texto é inventado e público: se uma trava falhar, só ele vaza. Termina com erro se algum caso falhar.
Segredos são lidos dos .env e nunca impressos.
"""
import base64
import json
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from projeto_ai.agente.rastreio import enviar_rastreio_langfuse
from projeto_ai.agente.react import rodar_react
from projeto_ai.clientes import gateway

RAIZ = Path(__file__).resolve().parents[1]
ENV_LF = RAIZ / "infra/langfuse/.env"
LANGFUSE = "http://127.0.0.1:3100"
PROJETO = "langfuse"  # nome do projeto no compose (containers langfuse-<serviço>-1)

MARCADOR = f"abacaxi-roxo-{secrets.token_hex(6)}"
PERGUNTA = f"Texto público de teste ({MARCADOR}): responda só 'ok'."


def ler_env(caminho: Path) -> dict:
    valores = {}
    for linha in caminho.read_text().splitlines():
        if "=" in linha and not linha.lstrip().startswith("#"):
            k, v = linha.split("=", 1)
            valores[k.strip()] = v.strip()
    return valores


def chamar(modelo: str, rotulo: str = "sensivel", extra: dict | None = None) -> tuple[int, dict]:
    url, chave = gateway._config()
    cabecalhos = {"Content-Type": "application/json", "Authorization": f"Bearer {chave}",
                  "x-sensibilidade": rotulo, **(extra or {})}
    corpo = {"model": modelo, "max_tokens": 10, "messages": [{"role": "user", "content": PERGUNTA}]}
    req = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(corpo).encode(),
                                 headers=cabecalhos)
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except ValueError:
            return e.code, {}


def api_langfuse(caminho: str) -> dict:
    env = ler_env(ENV_LF)
    cred = base64.b64encode(f"{env['LANGFUSE_PUBLIC_KEY']}:{env['LANGFUSE_SECRET_KEY']}".encode()).decode()
    req = urllib.request.Request(LANGFUSE + caminho, headers={"Authorization": f"Basic {cred}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def docker(servico: str, *comando: str, entrada: str | None = None) -> str:
    r = subprocess.run(["docker", "exec", "-i", f"{PROJETO}-{servico}-1", *comando],
                       input=entrada, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"{servico}: {r.stderr.strip()[:200]}")
    return r.stdout


# ---------- dumps de cada lugar onde o Langfuse guarda dados ----------

def texto_postgres() -> str:
    return docker("postgres", "pg_dump", "-U", "langfuse", "-d", "langfuse", "--data-only")


def texto_clickhouse() -> str:
    senha = ler_env(ENV_LF)["CLICKHOUSE_PASSWORD"]
    base = ["clickhouse-client", "--user", "clickhouse", "--password", senha]
    tabelas = docker("clickhouse", *base, "-q", "SHOW TABLES FROM default").split()
    partes = []
    for t in tabelas:
        if t.startswith(".inner") or t == "schema_migrations":
            continue
        partes.append(docker("clickhouse", *base, "-q", f"SELECT * FROM default.`{t}` FORMAT JSONEachRow"))
    return "\n".join(partes)


def texto_minio() -> str:
    # Arquivos brutos do disco do MinIO (sem compressão por padrão): os eventos que o Langfuse recebeu.
    # A imagem não tem shell nem find, então o conteúdo sai pelo `docker cp` (um tar).
    r = subprocess.run(["docker", "cp", f"{PROJETO}-minio-1:/data", "-"], capture_output=True, timeout=120)
    if r.returncode != 0 or len(r.stdout) < 1024:
        raise RuntimeError(f"minio: docker cp falhou ou veio vazio ({len(r.stdout)} bytes)")
    return r.stdout.decode("latin-1")


def texto_redis() -> str:
    # Lê cada chave pelo tipo (o arquivo .rdb comprime textos, então grep nele não prova nada).
    script = r'''
cli() { REDISCLI_AUTH="$REDIS_AUTH" redis-cli "$@"; }
cli --scan | while read -r k; do
  case "$(cli TYPE "$k")" in
    string) cli GET "$k";; hash) cli HGETALL "$k";; list) cli LRANGE "$k" 0 -1;;
    set) cli SMEMBERS "$k";; zset) cli ZRANGE "$k" 0 -1 WITHSCORES;; stream) cli XRANGE "$k" - +;;
  esac
done'''
    return docker("redis", "sh", "-c", script)


def texto_logs() -> str:
    r = subprocess.run(["docker", "compose", "-f", str(RAIZ / "infra/langfuse/compose.yaml"), "logs", "--no-color"],
                       capture_output=True, text=True, timeout=120, cwd=RAIZ / "infra/langfuse")
    gw = subprocess.run(["docker", "logs", "litellm", "--since", "30m"], capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr + gw.stdout + gw.stderr


LUGARES = [("Postgres", texto_postgres), ("ClickHouse", texto_clickhouse), ("MinIO", texto_minio),
           ("Redis", texto_redis), ("logs dos containers", texto_logs)]


# ---------- casos ----------

def recusa_cabecalho(nome: str, valor: str):
    codigo, r = chamar("rag-resposta-notebook", extra={nome: valor})
    return codigo == 400 and "cabeçalho de controle" in json.dumps(r, ensure_ascii=False), f"{codigo}"


def caminhos(x, marcador: str, p: str = "") -> set:
    """Onde, no JSON, o marcador aparece (só o caminho do campo, nunca o conteúdo)."""
    if isinstance(x, dict):
        return {c for k, v in x.items() for c in caminhos(v, marcador, f"{p}/{k}")}
    if isinstance(x, list):
        return {c for v in x for c in caminhos(v, marcador, f"{p}/#")}
    return {p} if isinstance(x, str) and marcador in x else set()


def observacoes(inicio: str) -> list:
    """API v2 do Langfuse (a v1 de traces não existe no modo events_only da versão 4)."""
    dados = api_langfuse("/api/public/v2/observations?limit=100&fields=core,basic,time,io,metadata,model,usage,metrics")
    return [o for o in dados.get("data", []) if o.get("startTime", "") >= inicio]


def tags_desde(inicio: str) -> set:
    """As etiquetas dos eventos desta rodada, lidas no ClickHouse (a API v2 não as devolve)."""
    senha = ler_env(ENV_LF)["CLICKHOUSE_PASSWORD"]
    saida = docker("clickhouse", "clickhouse-client", "--user", "clickhouse", "--password", senha, "-q",
                   "SELECT DISTINCT arrayJoin(tags) FROM default.events_core "
                   f"WHERE start_time >= parseDateTime64BestEffort('{inicio}', 6)")
    return {linha for linha in saida.splitlines() if linha}


def _aceitas(registros: list) -> list:
    return [o for o in registros if "llama3.2" in str(o.get("model")) and o.get("level") == "DEFAULT"]


def esperar_registro(inicio: str) -> list:
    """O Langfuse grava com atraso (fila no Redis, depois o ClickHouse): espera até 90 s."""
    for _ in range(30):
        if len(_aceitas(observacoes(inicio))) >= 2:
            time.sleep(10)  # dá tempo de chegarem também os outros registros da rodada
            return observacoes(inicio)
        time.sleep(3)
    return observacoes(inicio)


def rastrear_agente() -> tuple[bool, str]:
    """Roda o ciclo com o marcador na pergunta, no arquivo, na resposta e num nome de ferramenta."""
    chamadas = iter([("ler_arquivo", {"caminho": "a.txt"}), (MARCADOR, {})])

    def modelo_simulado(mensagens, ferramentas):
        nome, args = next(chamadas, (None, None))
        tc = [{"function": {"name": nome, "arguments": args}}] if nome else []
        return {"message": {"role": "assistant", "content": "" if nome else MARCADOR, "tool_calls": tc}}

    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / "a.txt"
        arq.write_text(MARCADOR, encoding="utf-8")
        res = rodar_react(PERGUNTA, modelo="agente-de-teste", chamar_modelo=modelo_simulado,
                          base=Path(d), permitidos=(arq,))
    env = ler_env(ENV_LF)
    return enviar_rastreio_langfuse(res, rotulo="publico", host=LANGFUSE,
                                    public_key=env["LANGFUSE_PUBLIC_KEY"], secret_key=env["LANGFUSE_SECRET_KEY"])


def main() -> None:
    _, chave_mestra = gateway._config()
    inicio = (datetime.now(timezone.utc) - timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    resultados = []

    def caso(nome, ok, detalhe):
        resultados.append(ok)
        print(f"{'✅' if ok else '❌'} {nome} ({detalhe})", flush=True)

    # A. cabeçalhos de controle
    for i, (nome, valor) in enumerate([("x-litellm-tags", MARCADOR), ("x-litellm-disable-callbacks", "langfuse"),
                                       ("x-litellm-spend-logs-metadata", json.dumps({"m": MARCADOR})),
                                       ("langfuse_trace_name", MARCADOR),
                                       ("x-litellm-trace-id", MARCADOR), ("x-litellm-session-id", MARCADOR)], start=1):
        caso(f"A{i}. Porteiro recusa o cabeçalho {nome}", *recusa_cabecalho(nome, valor))

    # Pedidos com o marcador: aceito, aceito pedindo para religar o corpo, recusado pela regra sensível.
    c1, r1 = chamar("rag-resposta-notebook")
    caso("A5. Controle: pedido sensível ao notebook passa", c1 == 200, f"{c1}")
    c2, _ = chamar("rag-resposta-notebook", extra={"litellm-disable-message-redaction": "true"})
    caso("A6. Pedido que tenta religar o corpo é atendido (o LiteLLM descarta o cabeçalho)", c2 == 200, f"{c2}")
    c8, _ = chamar("rag-resposta-notebook", extra={"x-nome-livre": MARCADOR})
    caso("A8. Cabeçalho x- livre com o marcador: pedido atendido, e a prova C confere que não vai ao painel", c8 == 200, f"{c8}")
    c9, _ = chamar(["rag-resposta-notebook"])  # `model` fora do formato: o LiteLLM recusaria antes do porteiro
    caso("A9. Pedido de forma errada (model não é texto) é recusado na entrada", c9 == 400, f"{c9}")
    c3, _ = chamar("nuvem-publica")
    caso("A7. Pedido sensível à nuvem é recusado pelo porteiro", c3 == 400, f"{c3}")

    # B. o registro no painel
    registros = esperar_registro(inicio)
    aceitas = _aceitas(registros)
    caso("B1. As chamadas aceitas aparecem no Langfuse", len(aceitas) >= 2, f"{len(aceitas)} registros")
    if aceitas:
        g = aceitas[0]
        uso = g.get("usageDetails") or {}
        caso("B2. O registro tem o motor, os tokens e o tempo",
             "llama3.2" in str(g.get("model")) and bool(uso) and g.get("latency") is not None,
             f"motor={g.get('model')}, uso={uso}, tempo={g.get('latency')}")
        texto = json.dumps(registros, ensure_ascii=False)
        caso("B3. Pergunta e resposta apagadas nos registros, aceitos e recusados",
             MARCADOR not in texto and "redacted" in texto.lower(),
             "marcador ausente" if MARCADOR not in texto else "MARCADOR PRESENTE em " + ", ".join(sorted(caminhos(registros, MARCADOR))))
        rotulos = {str(((o.get("metadata") or {}).get("requester_custom_headers") or {}).get("x-sensibilidade")) for o in aceitas}
        tags = tags_desde(inicio)
        caso("B5. As etiquetas dos eventos são só as do porteiro (rotulo: e pedido:), nada do cliente",
             bool(tags) and all(e.startswith(("rotulo:", "pedido:")) for e in tags), ", ".join(sorted(tags)))
        caso("B4. O rótulo do porteiro está no registro, e nenhum cabeçalho livre do cliente",
             rotulos == {"sensivel"} and all(set((o.get("metadata") or {}).get("requester_custom_headers") or {}) <= {"x-sensibilidade"}
                                             for o in registros),
             f"rótulos={sorted(rotulos)}")
    else:
        for n in ("B2", "B3", "B4"):
            caso(f"{n}. (sem registro para conferir)", False, "B1 falhou")

    # E. o rastro do agente (antes de C, para os dumps já o incluírem)
    ok, msg = rastrear_agente()
    caso("E1. O painel aceita o rastro do agente", ok, msg)
    voltas = []
    for _ in range(30):
        voltas = [o for o in observacoes(inicio) if o.get("model") == "agente-de-teste"]
        if len(voltas) >= 3:
            break
        time.sleep(3)
    nomes = sorted(str(o.get("name")) for o in voltas)
    caso("E2. As 3 voltas aparecem, com a ferramenta falsa como 'desconhecida' e sem o marcador",
         nomes == ["volta-1-ler_arquivo", "volta-2-desconhecida", "volta-3-responder"]
         and MARCADOR not in json.dumps(voltas, ensure_ascii=False), ", ".join(nomes) or "nada chegou")

    # C. a frase-marcador e a chave mestra em nenhum lugar
    for nome, ler in LUGARES:
        try:
            texto = ler()
        except Exception as e:  # noqa: BLE001 - um lugar que não dá para ler é falha, não aprovação
            caso(f"C. Sem marcador e sem chave em: {nome}", False, f"não deu para ler: {e}")
            continue
        if len(texto) < 200:  # leitura vazia não prova nada
            caso(f"C. Sem marcador e sem chave em: {nome}", False, f"leitura vazia ({len(texto)} caracteres)")
            continue
        achou = [o for o, v in (("marcador", MARCADOR), ("chave mestra", chave_mestra)) if v in texto]
        caso(f"C. Sem marcador e sem chave em: {nome}", not achou,
             f"{len(texto):,} caracteres lidos" if not achou else "ACHOU: " + ", ".join(achou))

    # D. o Langfuse fechado
    req = urllib.request.Request(LANGFUSE + "/api/auth/signup", data=json.dumps(
        {"name": "Intruso", "email": f"intruso-{MARCADOR}@exemplo.invalid", "password": secrets.token_hex(12)}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            codigo = r.status
    except urllib.error.HTTPError as e:
        codigo = e.code
    usuarios = docker("postgres", "psql", "-U", "langfuse", "-d", "langfuse", "-tAc", "SELECT count(*) FROM users").strip()
    caso("D1. Cadastro de usuário novo recusado (só o usuário do Juan existe)",
         codigo >= 400 and usuarios == "1", f"{codigo}, usuários={usuarios}")

    portas = subprocess.run(["docker", "ps", "--filter", f"label=com.docker.compose.project={PROJETO}",
                             "--format", "{{.Ports}}"], capture_output=True, text=True).stdout
    publicadas = sorted({p.split("->")[0] for linha in portas.splitlines() for p in linha.split(", ") if "->" in p})
    caso("D2. Só a tela escuta, e só em 127.0.0.1:3100", publicadas == ["127.0.0.1:3100"], ", ".join(publicadas) or "nenhuma")

    sem_rede = []
    for servico in ("langfuse-worker", "clickhouse", "postgres", "redis", "minio"):
        r = subprocess.run(["docker", "inspect", f"{PROJETO}-{servico}-1", "--format",
                            "{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}"], capture_output=True, text=True)
        redes = r.stdout.split()
        internas = subprocess.run(["docker", "network", "inspect", *redes, "--format", "{{.Internal}}"],
                                  capture_output=True, text=True).stdout.split() if redes else []
        if redes and all(x == "true" for x in internas):
            sem_rede.append(servico)
    caso("D3. Worker e bancos só na rede interna (sem internet)", len(sem_rede) == 5, ", ".join(sem_rede))

    total, ok = len(resultados), sum(resultados)
    print(f"\n{ok}/{total}")
    sys.exit(0 if ok == total else 1)


if __name__ == "__main__":
    main()
