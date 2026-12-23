"""Prova oficial da Fase 2: as 10 perguntas-teste contra a base do RAG.

Uso (dentro de ecossistema-ia/):  uv run python scripts/avaliar_fase2.py

Pronto quando: o trecho esperado aparece entre os 3 primeiros em pelo menos 7 das 10.
Roda as três buscas (vetorial, por palavra e híbrida), com o usuário só de leitura,
e grava um relatório em resultados/ (não grava com PROVA_SEM_RELATORIO=1, que o pytest usa).
"""

import json
import os
from datetime import datetime

from projeto_ai import rag
from projeto_ai.base.db import get_connection
from projeto_ai.clientes.ollama import embeddings

TOP = 3
META = 7


def posicao(resultado: list[tuple], esperados: set) -> int | None:
    return next((n for n, (_, arq, sec) in enumerate(resultado, 1) if (arq, sec) in esperados), None)


def main() -> None:
    perguntas = json.loads((rag.RAIZ / "dados/avaliacao/perguntas-fase2.json").read_text(encoding="utf-8"))
    vetores = embeddings(rag.MODELO_EMBEDDINGS, [rag.PREFIXO_PERGUNTA + q["pergunta"] for q in perguntas])

    modos = {"vetorial": [], "palavra": [], "hibrida": []}
    conn = get_connection(leitor=True)
    try:
        with conn.cursor() as cur:
            for q, v in zip(perguntas, vetores):
                esperados = {(e["arquivo"], e["secao"]) for e in q["trechos_esperados"]}
                vet, pal = rag.buscar_vetorial(cur, v), rag.buscar_palavra(cur, q["pergunta"])
                for modo, res in (("vetorial", vet), ("palavra", pal), ("hibrida", rag.fundir([vet, pal]))):
                    modos[modo].append((q, posicao(res, esperados), res[0] if res else None))
            cur.execute("SELECT min(modelo), min(commit_git), count(*) FROM rag_pedacos")
            modelo, commit, n = cur.fetchone()
    finally:
        conn.close()

    agora = datetime.now()
    rel = [f"# Fase 2 · Prova oficial da busca ({agora:%d/%m/%Y %H:%M})", "",
           f"Base: {n} pedaços, commit `{commit}`, modelo `{modelo}`. Critério: trecho certo no top-{TOP} em ≥ {META}/10.", "",
           "| Busca | Acertos no top-3 | Pronto? |", "|---|---|---|"]
    for modo, linhas in modos.items():
        ac = sum(1 for _, p, _ in linhas if p and p <= TOP)
        rel.append(f"| {modo} | {ac}/10 | {'✅' if ac >= META else '❌'} |")
    rel += ["", "## Posição do trecho certo, por pergunta", "",
            "| Pergunta | Vetorial | Palavra | Híbrida | 1º lugar na híbrida |", "|---|---|---|---|---|"]
    for i, q in enumerate(perguntas):
        ps = [modos[m][i][1] for m in modos]
        top1 = modos["hibrida"][i][2]
        cel = [("✅ " if p and p <= TOP else "❌ ") + (str(p) if p else "—") for p in ps]
        rel.append(f"| `{q['id']}` | {' | '.join(cel)} | {top1[1].split('/')[-1]} › {top1[2][:40]} |")
    texto = "\n".join(rel) + "\n"
    print(texto)
    if os.environ.get("PROVA_SEM_RELATORIO"):  # rodada do pytest: placar só na tela, sem arquivo
        print("Sem relatório (PROVA_SEM_RELATORIO).")
    else:
        arq = rag.RAIZ / f"resultados/fase2-busca-{agora:%Y-%m-%d-%H%M}.md"
        arq.write_text(texto, encoding="utf-8")
        print(f"Relatório: {arq.relative_to(rag.RAIZ)}")


if __name__ == "__main__":
    main()
