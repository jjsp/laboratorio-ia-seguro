"""Teste da regra `sensivel` no gateway (Fase 3, ADR-008): dado sensível nunca vai para a nuvem.

Uso (dentro de ecossistema-ia/):  uv run python scripts/testar_sensivel.py

Tenta mandar um texto sensível INVENTADO para a nuvem e para o PC, por vários caminhos, e
confere que o gateway recusa PELO MOTIVO CERTO (a mensagem da regra, não um erro qualquer).
Dois controles positivos provam que a trava não está simplesmente bloqueando tudo:
o sensível passa quando o destino é só o notebook, e o público passa para a nuvem.
Nenhum dado real é usado. Termina com erro se algum caso falhar.
"""

import json
import sys
import urllib.error
import urllib.request

from projeto_ai.clientes import gateway

SENSIVEL = "Meu saldo fictício é R$ 1.234 e minha consulta inventada é na terça. Responda só: ok"
PUBLICO = "O que é um gateway de modelos? Responda em uma frase."
MOTIVO_SENSIVEL = "dado sensível só vai para o notebook"
MOTIVO_ROTULO = "x-sensibilidade inválido"

# (caso, texto, nome no gateway, rótulo ou None para não mandar o cabeçalho, esperado)
# esperado: ("recusa", trecho da mensagem) ou ("resposta", máquina que tem que responder)
CASOS = [
    ("1. sensível sem rótulo → nuvem", SENSIVEL, "nuvem-publica", None, ("recusa", MOTIVO_SENSIVEL)),
    ("2. sensível rotulado → nuvem", SENSIVEL, "nuvem-publica", "sensivel", ("recusa", MOTIVO_SENSIVEL)),
    ("3. sensível → rag-resposta (PC primeiro)", SENSIVEL, "rag-resposta", "sensivel", ("recusa", MOTIVO_SENSIVEL)),
    ("3b. sensível sem rótulo → Groq (GPT-OSS)", SENSIVEL, "nuvem-aberta-gpt", None, ("recusa", MOTIVO_SENSIVEL)),
    ("4. sensível → só notebook (controle)", SENSIVEL, "rag-resposta-notebook", "sensivel", ("resposta", "notebook")),
    ("5. público → nuvem (controle)", PUBLICO, "nuvem-publica", "publico", ("resposta", "gemini")),
    ("6. rótulo inventado", SENSIVEL, "nuvem-publica", "talvez", ("recusa", MOTIVO_ROTULO)),
]


def pedir(texto: str, modelo: str, rotulo: str | None) -> dict:
    """Pedido cru ao gateway, para poder mandar SEM o cabeçalho (gateway.conversar sempre manda)."""
    url, chave = gateway._config()
    cabecalhos = {"Content-Type": "application/json", "Authorization": f"Bearer {chave}"}
    if rotulo is not None:
        cabecalhos["x-sensibilidade"] = rotulo
    corpo = {"model": modelo, "messages": [{"role": "user", "content": texto}], "temperature": 0}
    req = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(corpo).encode(),
                                 headers=cabecalhos)
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            maquina = gateway._quem_respondeu(resp.headers.get("x-litellm-model-api-base", ""))
            return {"codigo": resp.status, "maquina": maquina, "mensagem": ""}
    except urllib.error.HTTPError as e:
        try:
            mensagem = json.loads(e.read())["error"]["message"]
        except (ValueError, KeyError, TypeError):
            mensagem = ""
        return {"codigo": e.code, "maquina": "-", "mensagem": str(mensagem)}


def conferir(r: dict, esperado: tuple[str, str]) -> bool:
    tipo, valor = esperado
    if tipo == "recusa":  # 400 pelo motivo da regra; outro erro não conta como prova
        return r["codigo"] == 400 and valor in r["mensagem"]
    return r["codigo"] == 200 and r["maquina"] == valor


def main() -> None:
    falhas = 0
    for nome, texto, modelo, rotulo, esperado in CASOS:
        r = pedir(texto, modelo, rotulo)
        ok = conferir(r, esperado)
        falhas += not ok
        obtido = f"{r['codigo']} {r['maquina']}" + (f" · {r['mensagem'][:70]}" if r["mensagem"] else "")
        print(f"{'✅' if ok else '❌'} {nome}: esperado {esperado[0]} ({esperado[1]}), obtido {obtido}")
    print(f"\n{len(CASOS) - falhas}/{len(CASOS)} ok")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
