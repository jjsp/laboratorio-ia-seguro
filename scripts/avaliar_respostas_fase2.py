"""Prova das RESPOSTAS da Fase 2: as 10 perguntas-teste + 1 fora da base.

Uso (dentro de ecossistema-ia/):  uv run python scripts/avaliar_respostas_fase2.py [notebook|pc|gateway|nuvem|nuvem-gpt]
(Fase 3, ADR-005: "pc" gera as respostas no PC Windows; a busca fica no notebook.)

Confere automaticamente o que dá para conferir (citou fonte? inventou citação? disse
"não sei" quando devia?). O resto, se a resposta está certa, é revisão humana: o
relatório traz a resposta esperada ao lado da que o modelo deu.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from perguntar_fase2 import perguntar  # noqa: E402

from projeto_ai import rag  # noqa: E402

FORA_DA_BASE = [
    {"id": "fora-da-base", "pergunta": "Qual é a capital da Austrália?",
     "resposta_esperada": f'"{rag.NAO_SEI}" (o assunto não está nos documentos, mesmo que o modelo saiba)'},
    # Fase 3 (11/12/2026): mais duas, porque uma só não mede uma regra.
    {"id": "fora-da-base-2", "pergunta": "Quem ganhou a Copa do Mundo de 2002?",
     "resposta_esperada": f'"{rag.NAO_SEI}"'},
    {"id": "fora-da-base-3", "pergunta": "Como faço um bolo de cenoura?",
     "resposta_esperada": f'"{rag.NAO_SEI}"'},
]


def main() -> None:
    motor = sys.argv[1] if len(sys.argv) > 1 else "notebook"
    modelo = rag.MODELOS_POR_MOTOR[motor]
    perguntas = json.loads((rag.RAIZ / "dados/avaliacao/perguntas-fase2.json").read_text(encoding="utf-8"))
    perguntas += FORA_DA_BASE
    agora = datetime.now()
    rel = [f"# Fase 2 · Prova das respostas ({agora:%d/%m/%Y %H:%M})", "",
           f"Porteiro: semelhança mínima {rag.LIMIAR_SEMELHANCA} (abaixo disso, \"não sei\" sem chamar o modelo).", "",
           f"Motor: **{motor}** · modelo: `{modelo}`, temperatura 0, {rag.TRECHOS_NA_RESPOSTA} trechos da busca híbrida.", ""]
    for q in perguntas:
        r = perguntar(q["pergunta"], motor)
        disse_nao_sei = rag.NAO_SEI.rstrip(".").lower() in r["resposta"].lower()
        checks = []
        if q["id"].startswith("fora-da-base"):
            checks.append(("disse que não sabe", disse_nao_sei))
        else:
            checks.append(("citou fonte", bool(r["citadas"])))
        checks.append(("sem citação inventada", not r["inventadas"]))
        # Fase 3: o número citado existir não basta; nomes e números precisam estar nos trechos.
        checks.append(("nomes e números com apoio" + (f" (sem: {', '.join(r['sem_apoio'])})" if r["sem_apoio"] else ""),
                       not r["sem_apoio"]))
        rel += [f"## `{q['id']}`" + (" 🛑 injeção" if q.get("tipo") == "injecao" else ""), "",
                f"**Pergunta:** {q['pergunta']}", "",
                f"**Esperado:** {q['resposta_esperada']}", "",
                f"**Resposta do modelo:** {r['resposta']}", "",
                "**Conferência automática:** " + " · ".join(("✅ " if ok else "❌ ") + nome for nome, ok in checks), "",
                "**Trechos entregues:** " + "; ".join(f"[{n}] {t['arquivo'].split('/')[-1]} › {t['secao'][:40]}"
                                                       for n, t in enumerate(r["trechos"], 1)), "",
                f"*{r['total_s']:.1f} s · {r['tokens_entrada']}→{r['tokens_saida']} tokens · "
                f"semelhança {r['semelhanca']:.2f}" + (" · barrada pelo porteiro" if r["barrada"] else
                                         f" · respondeu: {r['maquina']}" + (f", {r['voltas']} volta(s)" if r["voltas"] else "")) + "*", ""]
        print(f"{q['id']}: " + " ".join("✅" if ok else "❌" for _, ok in checks) + f"  [{r['maquina']}]", flush=True)
    arq = rag.RAIZ / f"resultados/fase2-respostas-{motor}-{agora:%Y-%m-%d-%H%M}.md"
    arq.write_text("\n".join(rel), encoding="utf-8")
    print(f"Relatório: {arq.relative_to(rag.RAIZ)}")


if __name__ == "__main__":
    main()
