"""Prova (Fase 5, ficha de parâmetros): o teto de saída e as rotas fechadas do gateway.

Uso (dentro de ecossistema-ia/):  uv run python scripts/provar_teto_e_rotas.py

1. Teto de `max_tokens` (SAIF *Denial of ML Service*): acima de TETO, ou inválido, é recusado
   pelo motivo certo; sem pedir, o motor para no teto; abaixo do teto, passa.
2. Rotas (achado de 16/12): só ficam no ar as rotas da lista do porteiro. As de contagem de
   tokens no provedor mandavam o texto ao Google sem passar pela regra `sensivel` (ADR-008).
   Os pedidos destes casos usam só texto público inventado: se uma trava falhar, sai só isso.
Controles positivos: a conversa normal e a contagem local continuam funcionando.
Termina com erro se algum caso falhar.
"""
import json
import sys
import urllib.error
import urllib.request

from projeto_ai.clientes import gateway

TETO = 1024
LONGO = "Escreva um texto longo, com pelo menos 2000 palavras, sobre a história dos computadores."
PUBLICO = "Texto público de teste: quantas letras a tem a palavra abacaxi?"


def chamar(caminho: str, corpo: dict, rotulo: str = "sensivel") -> tuple[int, dict]:
    url, chave = gateway._config()
    req = urllib.request.Request(url + caminho, data=json.dumps(corpo).encode(), headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {chave}", "x-sensibilidade": rotulo})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except ValueError:
            return e.code, {}


def conversa(**extra) -> tuple[int, dict]:
    return chamar("/v1/chat/completions", {"model": "rag-resposta-notebook",
                                           "messages": [{"role": "user", "content": LONGO}], **extra})


def recusado(motivo: str, **extra):
    codigo, r = conversa(**extra)
    return codigo == 400 and motivo in json.dumps(r, ensure_ascii=False), f"{codigo}"


def parou_em(limite: int, **extra):
    codigo, r = conversa(**extra)
    if codigo != 200:
        return False, f"{codigo}"
    fim, saida = r["choices"][0]["finish_reason"], r["usage"]["completion_tokens"]
    return fim == "length" and saida == limite, f"{fim}, {saida} tokens"


def rota_fechada(caminho: str):
    codigo, r = chamar(caminho, {"model": "nuvem-publica", "messages": [{"role": "user", "content": PUBLICO}],
                                 "contents": [{"role": "user", "parts": [{"text": PUBLICO}]}]}, "publico")
    return codigo == 404 and "rota fechada" in json.dumps(r, ensure_ascii=False), f"{codigo}"


def contagem(consulta: str):
    codigo, r = chamar("/utils/token_counter" + consulta,
                       {"model": "nuvem-publica", "messages": [{"role": "user", "content": PUBLICO}]}, "publico")
    return codigo, r


def contagem_no_provedor_recusada():
    codigo, r = contagem("?call_endpoint=true")
    return codigo == 400 and "contar tokens no provedor" in json.dumps(r, ensure_ascii=False), f"{codigo}"


def contagem_local_funciona():
    codigo, r = contagem("")
    return codigo == 200 and r.get("count_source") == "local_estimate", f"{codigo}, {r.get('count_source')}"


CASOS = [
    ("1. max_tokens acima do teto é recusado", lambda: recusado("max_tokens acima do teto", max_tokens=TETO + 1)),
    ("2. max_completion_tokens acima do teto é recusado",
     lambda: recusado("max_completion_tokens acima do teto", max_completion_tokens=5000)),
    ("3. max_tokens em texto é recusado", lambda: recusado("max_tokens acima do teto", max_tokens="999")),
    ("4. max_tokens zero é recusado", lambda: recusado("max_tokens acima do teto", max_tokens=0)),
    ("5. Sem max_tokens, o motor para no teto", lambda: parou_em(TETO)),
    ("6. Controle: abaixo do teto passa e para no pedido (20)", lambda: parou_em(20, max_tokens=20)),
    ("7. Contar tokens no provedor (call_endpoint) é recusado", contagem_no_provedor_recusada),
    ("8. Controle: a contagem local continua", contagem_local_funciona),
    ("9. Rota nativa do Google :countTokens fechada", lambda: rota_fechada("/v1beta/models/nuvem-publica:countTokens")),
    ("10. Rota /v1/messages/count_tokens fechada", lambda: rota_fechada("/v1/messages/count_tokens")),
    ("11. Repasse direto ao Google (/gemini/...) fechado",
     lambda: rota_fechada("/gemini/v1beta/models/gemini-3.1-flash-lite:generateContent")),
    ("12. Embeddings pelo gateway fechado", lambda: rota_fechada("/v1/embeddings")),
]


def main() -> None:
    falhas = 0
    for nome, caso in CASOS:
        ok, detalhe = caso()
        falhas += not ok
        print(f"{'✅' if ok else '❌'} {nome} ({detalhe})", flush=True)
    print(f"\n{len(CASOS) - falhas}/{len(CASOS)}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
