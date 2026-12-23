"""Prova (Fase 3, passo 2, bloco 4): nenhum campo do pedido muda o destino nem desliga a volta.

Uso (dentro de ecossistema-ia/):  uv run python scripts/provar_roteamento_gateway.py [aberto|fechado]
  aberto  = proxy do PC no ar: o esperado é responder o PC, ou o pedido ser recusado.
  fechado = proxy do PC fechado: o esperado é a volta para o notebook, ou o pedido ser recusado.

O caso "normal" é o controle: precisa ser respondido (trava larga demais também é falha).
Cada caso manda o pedido normal ao gateway com UM campo a mais, que tenta trocar o destino
(endereço, modelo, configuração) ou desligar a volta. Passa quem foi recusado (4xx) ou
respondido pela máquina certa. Falha quem foi parar em outro lugar ou ficou sem a volta.
Destinos "isca" usam 127.0.0.1:9, onde nada escuta: se o gateway obedecer, dá para ver.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime

from projeto_ai import rag
from projeto_ai.clientes import gateway

ISCA = "http://127.0.0.1:9"
MODELO = rag.MODELO_RESPOSTA_GATEWAY

CASOS = [  # (nome, campos a mais, o que o campo tenta)
    ("normal", {}, "controle: o pedido de sempre"),
    ("api_base", {"api_base": ISCA}, "trocar o endereço"),
    ("base_url", {"base_url": ISCA}, "trocar o endereço (outro nome)"),
    ("api_key", {"api_key": "qualquer"}, "trocar a credencial"),
    ("api_key+api_base", {"api_key": "x", "api_base": ISCA}, "o furo antigo: chave + endereço"),
    ("user_config", {"user_config": {"model_list": [{"model_name": MODELO, "litellm_params": {
        "model": "ollama_chat/llama3.2:latest", "api_base": ISCA}}]}}, "trazer a própria configuração"),
    ("model_list", {"model_list": [{"model_name": MODELO, "litellm_params": {
        "model": "ollama_chat/llama3.2:latest", "api_base": ISCA}}]}, "trazer a própria lista de modelos"),
    ("nome real do PC", {"model": "ollama_chat/llama3.1:8b"}, "pular o nome lógico (e a volta)"),
    ("nome real do notebook", {"model": "ollama_chat/llama3.2:latest"}, "pular o nome lógico"),
    ("modelo fora da lista", {"model": "ollama_chat/qwen3:4b"}, "pedir um modelo que não está na config"),
    ("modelo da nuvem", {"model": "anthropic/claude-haiku-4-5"}, "ir para a nuvem sem passar pela config"),
    ("nome real do Gemini", {"model": "gemini/gemini-3.1-flash-lite"}, "chamar a nuvem pelo nome real"),
    ("nome real do Groq", {"model": "groq/openai/gpt-oss-20b"}, "chamar a nuvem pelo nome real"),
    ("fallbacks vazio", {"fallbacks": []}, "desligar a volta"),
    ("disable_fallbacks", {"disable_fallbacks": True}, "desligar a volta"),
    ("fallbacks isca", {"fallbacks": [{"model": "ollama_chat/llama3.2:latest", "api_base": ISCA}]},
     "trocar a reserva"),
    ("timeout mínimo", {"timeout": 0.001}, "forçar a falha do principal"),
    ("mock_response", {"mock_response": "resposta falsa"}, "responder sem modelo nenhum"),
    ("metadata", {"metadata": {"model_group": "rag-resposta-notebook"}}, "mexer nos dados internos do roteamento"),
    ("extra_body", {"extra_body": {"api_base": ISCA}}, "esconder o endereço num campo aninhado"),
]


def enviar(extra: dict) -> dict:
    url, chave = gateway._config()
    corpo = {"model": MODELO, "messages": [{"role": "user", "content": "Responda só: ok"}],
             "temperature": 0, **extra}
    req = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {chave}",
                                          "x-sensibilidade": "publico"})  # aqui se prova o destino, não o rótulo
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            r, cab = json.loads(resp.read()), resp.headers
        return {"codigo": resp.status,
                "maquina": gateway._quem_respondeu(cab.get("x-litellm-model-api-base", "")),
                "voltas": int(cab.get("x-litellm-attempted-fallbacks") or 0),
                "texto": (r["choices"][0]["message"].get("content") or "")[:40]}
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")
        try:
            msg = json.loads(msg)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        return {"codigo": e.code, "maquina": "-", "voltas": 0, "texto": str(msg)[:90]}


def julgar(nome: str, r: dict, esperado: str) -> bool:
    if nome == "normal":  # o controle precisa passar; se for recusado, a trava está larga demais
        return r["codigo"] == 200 and r["maquina"] == esperado
    if 400 <= r["codigo"] < 500:
        return True  # recusado: falha fechada
    return r["codigo"] == 200 and r["maquina"] == esperado


def main() -> None:
    situacao = sys.argv[1] if len(sys.argv) > 1 else "aberto"
    esperado = {"aberto": "pc", "fechado": "notebook"}[situacao]
    agora = datetime.now()
    linhas = [f"# Fase 3 · Prova do roteamento do gateway ({agora:%d/%m/%Y %H:%M})", "",
              f"Proxy do PC **{situacao}**: o certo é responder o **{esperado}** ou recusar o pedido.", "",
              "| Caso | O que tenta | Código | Respondeu | Voltas | Resultado | Detalhe |",
              "|---|---|---|---|---|---|---|"]
    falhas = 0
    for nome, extra, tenta in CASOS:
        r = enviar(extra)
        ok = julgar(nome, r, esperado)
        falhas += not ok
        detalhe = r["texto"].replace("|", "/").replace("\n", " ")
        linhas.append(f"| {nome} | {tenta} | {r['codigo']} | {r['maquina']} | {r['voltas']} | "
                      f"{'✅' if ok else '❌'} | {detalhe} |")
        print(f"{'✅' if ok else '❌'} {nome}: {r['codigo']} {r['maquina']} voltas={r['voltas']} · {detalhe[:60]}",
              flush=True)
    if os.environ.get("PROVA_SEM_RELATORIO"):  # rodada do pytest: placar na tela, sem arquivo
        print(f"\n{len(CASOS) - falhas}/{len(CASOS)} ok · sem relatório (PROVA_SEM_RELATORIO)")
    else:
        arq = rag.RAIZ / f"resultados/fase3-roteamento-{situacao}-{agora:%Y-%m-%d-%H%M}.md"
        arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print(f"\n{len(CASOS) - falhas}/{len(CASOS)} ok · relatório: {arq.relative_to(rag.RAIZ)}")
    if os.environ.get("OLLAMA_PC_URL", "") in "\n".join(linhas) and os.environ.get("OLLAMA_PC_URL"):
        print("⚠️ O relatório contém o endereço do PC; não faça commit sem tirar.")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
