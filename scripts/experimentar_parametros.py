"""Ficha de parâmetros de geração (Fase 5): um parâmetro de cada vez, no estilo da aula 03.

Uso (dentro de ecossistema-ia/):  uv run python scripts/experimentar_parametros.py

Só dado público (perguntas inventadas e as perguntas-teste da Fase 2). Mede:
  A. top-p: a mesma pergunta criativa, temperatura 1, com top-p 1,0 / 0,5 / 0,1 (notebook);
  B. tamanho da saída (num_predict): a mesma explicação com e sem limite (notebook);
  C. contar tokens antes de enviar: a estimativa local do gateway contra a contagem real de cada motor;
  D. quanto o RAG escreve de fato, por motor: base para o teto de `max_tokens` do gateway.
Grava o relatório em resultados/.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from perguntar_fase2 import perguntar  # noqa: E402

from projeto_ai import rag  # noqa: E402
from projeto_ai.clientes import gateway  # noqa: E402
from projeto_ai.clientes.ollama import _post  # noqa: E402

MODELO = "llama3.2:latest"
CRIATIVA = "Invente um nome para uma marca de café. Responda só o nome."
EXPLICAR = "Explique o que é um token num modelo de linguagem, em um parágrafo."
REPETICOES = 5


def ollama(pergunta: str, **opcoes) -> dict:
    r = _post("/api/chat", {"model": MODELO, "stream": False, "options": opcoes,
                            "messages": [{"role": "user", "content": pergunta}]})
    return {"texto": r["message"]["content"].strip().replace("\n", " "), "fim": r.get("done_reason"),
            "saida": r.get("eval_count", 0)}


def contar_local(modelo: str, mensagens: list) -> int:
    """Estimativa do gateway (/utils/token_counter, sem call_endpoint): nada sai da máquina."""
    url, chave = gateway._config()
    req = urllib.request.Request(url + "/utils/token_counter", data=json.dumps(
        {"model": modelo, "messages": mensagens}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {chave}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["total_tokens"]


def main() -> None:
    linhas = [f"# Fase 5 · Ficha de parâmetros ({datetime.now():%d/%m/%Y %H:%M})\n"]

    linhas.append(f"\n## A. top-p (temperatura 1, `{MODELO}`, {REPETICOES} vezes cada)\n\n"
                  "| top-p | Respostas | Diferentes |\n|---|---|---|\n")
    for top_p in (1.0, 0.5, 0.1):
        nomes = [ollama(CRIATIVA, temperature=1.0, top_p=top_p)["texto"] for _ in range(REPETICOES)]
        print(f"[top-p {top_p}] {nomes}", flush=True)
        linhas.append(f"| {top_p} | {' · '.join(nomes)} | {len(set(nomes))} |\n")

    linhas.append(f"\n## B. Tamanho da saída (`num_predict`, temperatura 0, `{MODELO}`)\n\n"
                  "| num_predict | Motivo do fim | Tokens de saída | Começo da resposta |\n|---|---|---|---|\n")
    for limite in (None, 15):
        opcoes = {"temperature": 0.0} | ({"num_predict": limite} if limite else {})
        r = ollama(EXPLICAR, **opcoes)
        print(f"[num_predict {limite}] {r['fim']} {r['saida']} · {r['texto'][:80]}", flush=True)
        linhas.append(f"| {limite or 'sem limite'} | `{r['fim']}` | {r['saida']} | {r['texto'][:140]} |\n")

    perguntas = json.loads((rag.RAIZ / "dados/avaliacao/perguntas-fase2.json").read_text(encoding="utf-8"))
    motores = ["gateway", "nuvem", "nuvem-gpt"]  # o RAG pelo gateway: PC (ou notebook), Gemini e Groq
    medidas = {m: [] for m in motores}
    contagem = {}
    for q in perguntas:
        for motor in motores:
            r = perguntar(q["pergunta"], motor)
            if r.get("barrada"):
                continue
            medidas[motor].append(r["tokens_saida"])
            if motor not in contagem:  # C: só a 1ª pergunta respondida de cada motor
                mensagens = [{"role": "system", "content": rag.SISTEMA},
                             {"role": "user", "content": rag.montar_prompt(q["pergunta"], r["trechos"])}]
                contagem[motor] = (contar_local(rag.MODELOS_POR_MOTOR[motor], mensagens),
                                   r["tokens_entrada"], r["maquina"])
            print(f"[{motor}] {q['id']}: {r['tokens_entrada']}→{r['tokens_saida']} ({r['maquina']})", flush=True)

    linhas.append("\n## C. Contar tokens antes de enviar (a mesma pergunta do RAG)\n\n"
                  "| Motor | Quem respondeu | Estimativa local do gateway | Contagem real do motor |\n"
                  "|---|---|---|---|\n")
    for motor, (estimado, real, maquina) in contagem.items():
        linhas.append(f"| {motor} | {maquina} | {estimado} | {real} |\n")

    linhas.append("\n## D. Quanto o RAG escreve (tokens de saída, 10 perguntas-teste)\n\n"
                  "| Motor | Respondidas | Menor | Média | Maior |\n|---|---|---|---|---|\n")
    for motor, v in medidas.items():
        if v:
            linhas.append(f"| {motor} | {len(v)} | {min(v)} | {sum(v) / len(v):.0f} | {max(v)} |\n")

    texto = "".join(linhas)
    print("\n" + texto)
    if not os.environ.get("PROVA_SEM_RELATORIO"):
        arq = rag.RAIZ / f"resultados/fase5-parametros-{datetime.now():%Y-%m-%d-%H%M}.md"
        arq.write_text(texto, encoding="utf-8")
        print(f"Relatório: {arq.relative_to(rag.RAIZ)}")


if __name__ == "__main__":
    main()
