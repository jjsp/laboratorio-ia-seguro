"""O segundo cérebro no RAG (Fase 4, passo 3): só local, tabela separada.

Regras (CLAUDE.md da raiz e ADR-003): os dados do segundo cérebro (pasta privada) só vão para modelo
local. Aqui, os vetores vêm sempre do Ollama do notebook, e a tabela `cerebro_pedacos` só é lida
pelo usuário `rag_cerebro`; o `rag_mcp` (agentes na nuvem) não tem permissão nela.
Este módulo só LÊ o segundo cérebro (pasta privada): não grava nada lá.
"""
import re
from pathlib import Path

from projeto_ai import rag

PASTA = rag.RAIZ.parent / "o segundo cérebro (pasta privada)"

# Decisão do Juan (15/12/2026): planejamento + saúde e treino. Mudar a lista é decisão dele.
# Fora, por ora: perfil, diário, tratamento, finanças, carreira e marca.
FONTES = ["PAINEL.md", "01-metas", "02-rotina", "04-decisoes", "09-saude"]
FORA = ("_template",)  # modelos vazios não são conteúdo

# Porteiro de dado proibido: nada de CPF, cartão, senha ou conta, nem no banco local.
# Um pedaço que casar não entra; a ingestão diz o arquivo e o motivo, nunca o conteúdo.
PROIBIDOS = {
    "cpf": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
    "cartão": r"\b(?:\d[ -]?){13,19}\b",
    "senha ou chave": r"(?i)\b(senha|password|token|api[_ -]?key)\s*[:=]\s*\S+",
    "conta ou agência": r"(?i)\b(conta|ag[eê]ncia)\s*(corrente)?\s*[:nº]*\s*\d{3,}",
}


def arquivos() -> list[str]:
    """Os .md da lista, como caminhos relativos a o segundo cérebro (pasta privada)."""
    saida = []
    for fonte in FONTES:
        caminho = PASTA / fonte
        achados = [caminho] if caminho.is_file() else sorted(caminho.rglob("*.md"))
        for a in achados:
            if a.suffix == ".md" and not a.name.startswith(FORA):
                saida.append(str(a.relative_to(PASTA)))
    return saida


def proibido(texto: str) -> list[str]:
    return [nome for nome, padrao in PROIBIDOS.items() if re.search(padrao, texto)]


def pedacos(arquivo: str) -> list[dict]:
    if arquivo not in arquivos():
        raise ValueError(f"{arquivo} não está nas pastas aprovadas do segundo cérebro")
    return rag.fatiar(arquivo, (PASTA / arquivo).read_text(encoding="utf-8"))
