"""Configuração do projeto, lida de variáveis de ambiente (ficheiro .env na raiz)."""

import os

from dotenv import load_dotenv

load_dotenv()  # carrega o .env da raiz do projeto, se existir


def ollama_url() -> str:
    """Endereço da API do Ollama (só local, ver ADR-001)."""
    return os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")


def motor(nome: str = "notebook") -> tuple[str, dict]:
    """Endereço e cabeçalhos de uma máquina de modelos ("notebook" ou "pc").

    O PC (ADR-005) só é alcançado pelo proxy com chave. A chave vai no cabeçalho e
    nunca é impressa. Até o gateway, a escolha é manual; ele fará a volta automática.
    """
    if nome == "notebook":
        return ollama_url(), {}
    if nome == "pc":
        chave = os.environ.get("OLLAMA_PC_KEY")
        url = os.environ.get("OLLAMA_PC_URL")
        if not chave or not url:
            raise SystemExit("Faltam OLLAMA_PC_KEY e OLLAMA_PC_URL no .env (ADR-005).")
        return url, {"Authorization": f"Bearer {chave}"}
    raise SystemExit(f"Motor desconhecido: {nome} (use notebook ou pc).")


def db_config() -> dict:
    """Parâmetros de ligação ao PostgreSQL. A senha é obrigatória."""
    senha = os.environ.get("DB_PASSWORD")
    if not senha:
        raise SystemExit("Falta a variável DB_PASSWORD (define-a no ficheiro .env).")
    return {
        "host": os.environ.get("DB_HOST", "localhost"),
        "port": int(os.environ.get("DB_PORT", "5432")),
        "dbname": os.environ.get("DB_NAME", "projeto_ai"),
        "user": os.environ.get("DB_USER", "juan"),
        "password": senha,
    }


def db_config_leitor() -> dict:
    """Ligação com o usuário SÓ DE LEITURA do RAG (lacuna L7). Usado pela busca."""
    senha = os.environ.get("RAG_DB_PASSWORD")
    if not senha:
        raise SystemExit("Falta a variável RAG_DB_PASSWORD (define-a no ficheiro .env).")
    return {**db_config(), "user": os.environ.get("RAG_DB_USER", "rag_leitor"), "password": senha}
