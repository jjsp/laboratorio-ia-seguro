"""Teste de ligação ao PostgreSQL: cria a tabela 'referencias', insere uma frase e lista o conteúdo."""

from projeto_ai.base.db import get_connection


def main() -> None:
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS referencias (
                    id SERIAL PRIMARY KEY,
                    frase TEXT NOT NULL,
                    criado_em TIMESTAMP DEFAULT NOW()
                )
                """
            )
            cur.execute(
                "INSERT INTO referencias (frase) VALUES (%s) RETURNING id",
                ("Olá, PostgreSQL! Ligação a funcionar.",),
            )
            print(f"Frase inserida com id {cur.fetchone()[0]}.\n")

            cur.execute("SELECT id, frase, criado_em FROM referencias ORDER BY id")
            print("Conteúdo da tabela 'referencias':")
            for id_, frase, criado_em in cur.fetchall():
                print(f"  [{id_}] {frase}  ({criado_em:%Y-%m-%d %H:%M:%S})")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
