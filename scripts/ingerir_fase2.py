"""Ingestão do RAG (Fase 2): documentos aprovados → pedaços → vetores locais → pgvector.

Uso (dentro de ecossistema-ia/):  uv run python scripts/ingerir_fase2.py

Tudo roda na máquina: os vetores vêm do Ollama local. A base é refeita inteira a cada
execução, numa transação só: ou entra tudo, ou nada muda.
"""

import hashlib
import subprocess
import time

from projeto_ai import rag
from projeto_ai.base.db import get_connection
from projeto_ai.clientes.ollama import embeddings, id_do_modelo


def commit_atual() -> str | None:
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=rag.RAIZ, capture_output=True, text=True)
    return r.stdout.strip() or None


def main() -> None:
    modelo = f"{rag.MODELO_EMBEDDINGS}@{id_do_modelo(rag.MODELO_EMBEDDINGS)}"
    commit = commit_atual()

    linhas = []
    for arquivo in rag.FONTES:
        hash_arquivo = hashlib.sha256((rag.RAIZ / arquivo).read_bytes()).hexdigest()
        for p in rag.pedacos(arquivo):
            linhas.append({**p, "hash_arquivo": hash_arquivo})
    print(f"{len(linhas)} pedaços de {len(rag.FONTES)} arquivos. Gerando vetores com {modelo}...")

    t0 = time.time()
    vetores = embeddings(rag.MODELO_EMBEDDINGS, [rag.PREFIXO_DOCUMENTO + l["texto"] for l in linhas])
    print(f"Vetores prontos em {time.time() - t0:.1f} s ({len(vetores[0])} dimensões).")
    if len(vetores[0]) != rag.DIMENSOES:
        raise SystemExit(f"O modelo devolveu {len(vetores[0])} dimensões; a tabela espera {rag.DIMENSOES}.")

    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:  # uma transação: se algo falhar, nada muda
            cur.execute("DELETE FROM rag_pedacos")
            for l, v in zip(linhas, vetores):
                cur.execute(
                    """INSERT INTO rag_pedacos
                         (arquivo, secao, ordem, hash_arquivo, commit_git, texto, modelo, embedding)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s::vector)""",
                    (l["arquivo"], l["secao"], l["ordem"], l["hash_arquivo"], commit, l["texto"], modelo,
                     "[" + ",".join(map(str, v)) + "]"),
                )
            cur.execute("SELECT arquivo, count(*) FROM rag_pedacos GROUP BY arquivo ORDER BY arquivo")
            print("\nNo banco:")
            for arquivo, n in cur.fetchall():
                print(f"  {n:>3}  {arquivo}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
