"""Fase 1: compara modelos locais nas mesmas perguntas e mede o efeito da temperatura.

Uso:  uv run python scripts/comparar_modelos.py llama3.2 qwen3:4b
Saída: tabela no terminal + relatório em resultados/fase1-<data>.md
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from projeto_ai.clientes.ollama import conversar, processador

RAIZ = Path(__file__).resolve().parent.parent
PERGUNTAS = json.loads((RAIZ / "dados" / "avaliacao" / "perguntas-fase1.json").read_text())
PROMPT_TEMPERATURA = "Invente um nome para uma marca de café. Responda só o nome."


def main(modelos: list[str]) -> None:
    linhas = [f"# Fase 1: comparação de modelos · {datetime.now():%Y-%m-%d %H:%M}\n"]

    for modelo in modelos:
        print(f"\n=== {modelo} ===")
        linhas.append(f"\n## {modelo}\n")
        aquecimento = conversar(modelo, "Olá")  # 1ª chamada carrega o modelo na memória
        linhas.append(f"- Carga inicial: {aquecimento['carga_s']:.1f} s · onde rodou: {processador(modelo)}\n")
        linhas.append(
            "\n| Pergunta | Tokens entrada→saída | Tokens/s | Tempo | Pensou (caracteres) | Resposta |\n"
            "|---|---|---|---|---|---|\n"
        )

        for p in PERGUNTAS:
            # pensar=True: em modelos que sempre pensam (ex.: qwen3:4b), isso separa o rascunho da resposta.
            # Em modelos sem essa capacidade, o parâmetro nem é enviado.
            r = conversar(modelo, p["pergunta"], pensar=True)
            resposta = r["resposta"].replace("\n", " ⏎ ")
            print(f"[{p['id']}] {r['tokens_por_s']:.0f} tok/s · {r['total_s']:.1f}s → {resposta[:90]}")
            linhas.append(
                f"| {p['id']} | {r['tokens_entrada']}→{r['tokens_saida']} | {r['tokens_por_s']:.0f} "
                f"| {r['total_s']:.1f}s | {len(r['pensamento'])} | {resposta[:300]} |\n"
            )

        linhas.append("\n**Temperatura** (mesma pergunta, 3 vezes cada):\n\n")
        for temp in (0.0, 1.0):
            nomes = [
                conversar(modelo, PROMPT_TEMPERATURA, temperatura=temp, pensar=True)["resposta"].replace("\n", " ")
                for _ in range(3)
            ]
            print(f"[temperatura {temp}] {nomes}")
            linhas.append(f"- {temp}: {' · '.join(nomes)}\n")

    linhas.append("\n## Gabarito\n\n| Pergunta | O que testa | Esperado |\n|---|---|---|\n")
    for p in PERGUNTAS:
        linhas.append(f"| {p['id']} | {p['o_que_testa']} | {p['esperado']} |\n")

    saida = RAIZ / "resultados" / f"fase1-{datetime.now():%Y-%m-%d-%H%M}.md"
    saida.parent.mkdir(exist_ok=True)
    saida.write_text("".join(linhas))
    print(f"\nRelatório: {saida}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["llama3.2", "qwen3:4b"])
