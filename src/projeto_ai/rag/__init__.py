"""RAG: a busca pública (`busca`) e o segundo cérebro (`cerebro`).

`from projeto_ai import rag` continua dando acesso aos nomes da busca pública (rag.buscar,
rag.FONTES, rag.SISTEMA...). O `cerebro` NÃO é carregado aqui de propósito: quem precisa
dele importa `from projeto_ai.rag import cerebro`. Assim, o servidor MCP, que usa só a busca
pública, nem carrega o módulo que sabe onde fica o segundo cérebro.
"""
from projeto_ai.rag.busca import *  # noqa: F401,F403
