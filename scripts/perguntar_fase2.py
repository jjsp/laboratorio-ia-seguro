"""Pergunta ao RAG da Fase 2: busca híbrida → modelo local → resposta com a fonte citada.

Uso (dentro de ecossistema-ia/):  uv run python scripts/perguntar_fase2.py [--motor gateway] "sua pergunta"

Tudo local: a busca usa o usuário só de leitura, e a resposta vem do Ollama.
A resposta é só exibida; nada do que o modelo escreve é executado.
"""

import sys

from projeto_ai import rag
from projeto_ai.clientes import gateway
from projeto_ai.base.db import get_connection
from projeto_ai.clientes.ollama import conversar, embeddings


def perguntar(pergunta: str, motor: str = "notebook") -> dict:
    """motor: quem gera a RESPOSTA ("notebook", "pc" ou "gateway"). A busca é sempre no notebook.

    "gateway" (Fase 3): o pedido vai ao LiteLLM, que escolhe a máquina sozinho.
    "nuvem" (ADR-007): pelo gateway, ao Gemini gratuito. Só serve porque a base é pública."""
    vetor = embeddings(rag.MODELO_EMBEDDINGS, [rag.PREFIXO_PERGUNTA + pergunta])[0]
    conn = get_connection(leitor=True)
    try:
        with conn.cursor() as cur:
            trechos = rag.buscar(cur, pergunta, vetor)
            semelhanca = rag.semelhanca_maxima(cur, vetor)
    finally:
        conn.close()
    if semelhanca < rag.LIMIAR_SEMELHANCA:  # porteiro: fora da base, o modelo nem é chamado
        return {"resposta": rag.NAO_SEI, "pensamento": "", "tokens_entrada": 0, "tokens_saida": 0,
                "carga_s": 0.0, "total_s": 0.0, "tokens_por_s": 0.0, "trechos": trechos,
                "citadas": [], "inventadas": [], "sem_apoio": [], "semelhanca": semelhanca,
                "barrada": True, "maquina": "-", "voltas": 0}
    prompt = rag.montar_prompt(pergunta, trechos)
    if motor in rag.MOTORES_PELO_GATEWAY:  # a janela de contexto fica na config do gateway
        # A base do RAG é só de documentos públicos (rag.FONTES), então o rótulo é "publico".
        r = gateway.conversar(rag.MODELOS_POR_MOTOR[motor], prompt, temperatura=0.0, sistema=rag.SISTEMA,
                              sensibilidade="publico")
    else:
        r = {**conversar(rag.MODELOS_POR_MOTOR[motor], prompt, temperatura=0.0, sistema=rag.SISTEMA,
                         contexto=rag.CONTEXTO_TOKENS, motor=motor), "maquina": motor, "voltas": 0}
    validas, inventadas = rag.citacoes(r["resposta"], len(trechos))
    return {**r, "trechos": trechos, "citadas": validas, "inventadas": inventadas,
            "sem_apoio": rag.termos_sem_apoio(r["resposta"], trechos, pergunta),
            "semelhanca": semelhanca, "barrada": False}


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit('Uso: uv run python scripts/perguntar_fase2.py "sua pergunta"')
    motor = "notebook"
    if sys.argv[1] in ("--motor", "-m"):
        motor, sys.argv[1:] = sys.argv[2], sys.argv[3:]
    r = perguntar(" ".join(sys.argv[1:]), motor)
    print(r["resposta"], "\n")
    print("Fontes:")
    for n, t in enumerate(r["trechos"], 1):
        marca = "citada" if n in r["citadas"] else "não citada"
        print(f"  [{n}] {t['arquivo']} › {t['secao']}  ({marca})")
    if r["inventadas"]:
        print(f"⚠️ O modelo citou trechos que não existem: {r['inventadas']}")
    if r["sem_apoio"]:
        print(f"⚠️ Nomes ou números que não estão nos trechos: {r['sem_apoio']}")
    if r["barrada"]:
        print(f"(Fora da base: semelhança {r['semelhanca']:.2f} < {rag.LIMIAR_SEMELHANCA}; o modelo não foi chamado.)")
    if not r["barrada"]:
        print(f"Respondeu: {r['maquina']}" + (f" (voltou para a reserva {r['voltas']}×)" if r["voltas"] else ""))
    print(f"\n{r['total_s']:.1f} s · {r['tokens_entrada']}→{r['tokens_saida']} tokens · {r['tokens_por_s']:.0f} tokens/s")


if __name__ == "__main__":
    main()
