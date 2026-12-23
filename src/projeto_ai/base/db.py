"""Acesso ao PostgreSQL."""

import psycopg2
from psycopg2.extensions import connection

from projeto_ai.base.config import db_config, db_config_leitor


def get_connection(leitor: bool = False) -> connection:
    """Abre uma ligação nova ao PostgreSQL com a configuração do .env.

    leitor=True usa o usuário só de leitura (rag_leitor): é o que a busca do RAG usa.
    """
    return psycopg2.connect(**(db_config_leitor() if leitor else db_config()))
