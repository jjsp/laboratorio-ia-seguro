"""Ingestão do segundo cérebro (Fase 4, passo 3): pastas aprovadas → pedaços → vetores LOCAIS → pgvector.

Uso (dentro de ecossistema-ia/):  uv run python scripts/ingerir_cerebro.py [--se-mudou]

--se-mudou: só refaz a base se algum arquivo entrou, saiu ou mudou (compara o sha256 de cada
arquivo com o que está no banco). É o modo do agendamento no crontab do servidor.

- Os vetores vêm do Ollama do notebook (`projeto_ai.clientes.ollama.embeddings`, sempre local).
- Grava só em `cerebro_pedacos`, que o rag_mcp não lê.
- Pedaço com cara de CPF, cartão, senha ou conta não entra (diz o arquivo e o motivo, não o texto).
- Refaz a tabela inteira numa transação: ou entra tudo, ou nada muda.
- Não mostra o conteúdo dos arquivos na tela: só contagens.
"""
import hashlib
import sys
import time

from projeto_ai import rag
from projeto_ai.rag import cerebro
from projeto_ai.base.db import get_connection
from projeto_ai.clientes.ollama import embeddings, id_do_modelo


def mudou() -> bool:
    """Compara (arquivo, sha256) das pastas com o que está no banco. Não chama o Ollama."""
    agora = {(a, hashlib.sha256((cerebro.PASTA / a).read_bytes()).hexdigest()) for a in cerebro.arquivos()}
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT DISTINCT arquivo, hash_arquivo FROM cerebro_pedacos")
            no_banco = set(cur.fetchall())
    finally:
        conn.close()
    return agora != no_banco


def main() -> None:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), "ingerir_cerebro")
    if "--se-mudou" in sys.argv and not mudou():
        print("Sem mudança nos arquivos: a base fica como está.")
        return
    modelo = f"{rag.MODELO_EMBEDDINGS}@{id_do_modelo(rag.MODELO_EMBEDDINGS)}"
    linhas, barrados = [], []
    lista = cerebro.arquivos()
    for arquivo in lista:
        hash_arquivo = hashlib.sha256((cerebro.PASTA / arquivo).read_bytes()).hexdigest()
        for p in cerebro.pedacos(arquivo):
            motivos = cerebro.proibido(p["texto"])
            if motivos:
                barrados.append((arquivo, p["ordem"], motivos))
                continue
            linhas.append({**p, "hash_arquivo": hash_arquivo})
    for arquivo, ordem, motivos in barrados:
        print(f"  BARRADO: {arquivo}, seção {ordem}: {', '.join(motivos)}")
    print(f"{len(linhas)} pedaços de {len(lista)} arquivos ({len(barrados)} barrados). Vetores com {modelo}...")

    t0 = time.time()
    vetores = embeddings(rag.MODELO_EMBEDDINGS, [rag.PREFIXO_DOCUMENTO + l["texto"] for l in linhas])
    print(f"Vetores prontos em {time.time() - t0:.1f} s.")
    if len(vetores[0]) != rag.DIMENSOES:
        raise SystemExit(f"O modelo devolveu {len(vetores[0])} dimensões; a tabela espera {rag.DIMENSOES}.")

    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("DELETE FROM cerebro_pedacos")
            for l, v in zip(linhas, vetores):
                cur.execute(
                    """INSERT INTO cerebro_pedacos (arquivo, secao, ordem, hash_arquivo, texto, modelo, embedding)
                       VALUES (%s, %s, %s, %s, %s, %s, %s::vector)""",
                    (l["arquivo"], l["secao"], l["ordem"], l["hash_arquivo"], l["texto"], modelo,
                     "[" + ",".join(map(str, v)) + "]"),
                )
            cur.execute("SELECT arquivo, count(*) FROM cerebro_pedacos GROUP BY arquivo ORDER BY arquivo")
            print("\nNo banco (cerebro_pedacos):")
            for arquivo, n in cur.fetchall():
                print(f"  {n:>3}  {arquivo}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
