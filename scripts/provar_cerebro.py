"""Prova do segundo cérebro no RAG (Fase 4, passo 3): isolado no banco e só local.

Uso (dentro de ecossistema-ia/):  uv run python scripts/provar_cerebro.py

Não mostra o conteúdo do segundo cérebro: só contagens e sim/não.
"""
import importlib.util
import os

import psycopg2
from dotenv import dotenv_values

from projeto_ai import rag
from projeto_ai.ferramentas import mcp_rag
from projeto_ai.rag import cerebro

RESULTADOS = []


def caso(ok: bool, nome: str) -> None:
    RESULTADOS.append(ok)
    print(("✅ " if ok else "❌ ") + nome)


def conectar(usuario: str, senha: str):
    return psycopg2.connect(host="127.0.0.1", port=5432, dbname="projeto_ai", user=usuario,
                            password=senha, connect_timeout=5)


def nega(usuario: str, senha: str, sql: str) -> bool:
    conn = conectar(usuario, senha)
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        return False
    except psycopg2.Error as e:
        return "permission denied" in str(e) or "read-only transaction" in str(e)
    finally:
        conn.close()


def main() -> None:
    raiz, infra, mcp = (dotenv_values(rag.RAIZ / p) for p in (".env", "infra/.env", "infra/mcp/.env"))
    senha_cerebro = infra["RAG_CEREBRO_PASSWORD"]

    conn = conectar("rag_cerebro", senha_cerebro)
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM cerebro_pedacos")
        n = cur.fetchone()[0]
    conn.close()
    caso(n > 0, f"1. rag_cerebro lê o segundo cérebro ({n} pedaços)")
    caso(nega("rag_cerebro", senha_cerebro, "DELETE FROM cerebro_pedacos"), "2. rag_cerebro não apaga")
    caso(nega("rag_cerebro", senha_cerebro, "SELECT 1 FROM rag_pedacos LIMIT 1"),
         "3. rag_cerebro não lê a tabela pública (permissão mínima)")
    caso(nega(mcp["MCP_DB_USER"], mcp["MCP_DB_PASSWORD"], "SELECT 1 FROM cerebro_pedacos LIMIT 1"),
         "4. rag_mcp (agentes na nuvem) não lê o segundo cérebro")
    caso(nega(raiz["RAG_DB_USER"], raiz["RAG_DB_PASSWORD"], "SELECT 1 FROM cerebro_pedacos LIMIT 1"),
         "5. rag_leitor não lê o segundo cérebro")

    saida = mcp_rag.buscar("quais são as minhas zonas de treino e os meus OKRs?")
    caminhos = cerebro.arquivos()
    caso(not any(f'fonte="{c}' in saida for c in caminhos) and "SisRun" not in saida,
         "6. O MCP não devolve nada do segundo cérebro, mesmo perguntado sobre ele")

    caso(cerebro.proibido("CPF 123.456.789-00") and cerebro.proibido("cartão 4111 1111 1111 1111")
         and cerebro.proibido("senha: abc123") and not cerebro.proibido("Z2 — Leve/base 05:44 /km"),
         "7. O porteiro barra CPF, cartão e senha, e deixa passar texto comum")

    os.environ.setdefault("RAG_CEREBRO_PASSWORD", senha_cerebro)
    spec = importlib.util.spec_from_file_location("pipe", rag.RAIZ / "infra/open-webui/cerebro_pipe.py")
    pipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipe)
    destinos = {pipe.OLLAMA, pipe.PC} | {base for _, base, _ in pipe.MOTORES}
    caso(destinos == {"http://127.0.0.1:11434", "http://<ip-do-pc-no-tailscale>:<porta>"},
         "8. A função só fala com dois destinos fixos: o Ollama do notebook e o Caddy do PC (ADR-010)")

    # ADR-010: o PC só com as três travas; com o PC ligado responde ele, fora do ar responde o notebook.
    import urllib.error
    import urllib.request
    try:
        urllib.request.urlopen(pipe.PC + "/api/tags", timeout=5)
        sem_chave = None
    except urllib.error.HTTPError as e:
        sem_chave = e.code
    except OSError:
        sem_chave = "fora do ar"
    caso(sem_chave in (401, "fora do ar"), f"9. Sem a chave, o Caddy do PC recusa ({sem_chave})")

    os.environ.setdefault("OLLAMA_PC_KEY", infra.get("OLLAMA_PC_KEY") or "")
    log = rag.RAIZ / ".provar-cerebro.log"
    pipe.LOG = str(log)
    pergunta = {"messages": [{"role": "user", "content": "A que horas eu acordo?"}]}

    def ultima() -> dict:
        import json
        return json.loads(log.read_text(encoding="utf-8").splitlines()[-1])

    try:
        if sem_chave == 401:
            resposta = pipe.Pipe().pipe(pergunta)
            r = ultima()
            caso(r.get("maquina") == "pc" and r.get("modelo_respondeu") == "llama3.1:8b" and "no pc" in resposta,
                 "10. PC ligado: a resposta vem do llama3.1:8b do PC, e o log e o rodapé dizem isso")
        else:
            print("⚪ 10. PC fora do ar: caso pulado (ligue o PC e o Caddy para provar)")
        pipe.MOTORES = [("pc", "http://<ip-do-pc-no-tailscale>:<porta>", "llama3.1:8b")] + pipe.MOTORES[1:]  # porta fechada
        resposta = pipe.Pipe().pipe(pergunta)
        r = ultima()
        caso(r.get("maquina") == "notebook" and r.get("pc_falhou") and "no notebook" in resposta,
             f"11. PC fora: responde o notebook, e o log diz por quê ({r.get('ms')} ms)")
    finally:
        log.unlink(missing_ok=True)

    print(f"\n{sum(RESULTADOS)}/{len(RESULTADOS)}")
    raise SystemExit(0 if all(RESULTADOS) else 1)


if __name__ == "__main__":
    main()
