"""Carrega os prompts de `prompts/` (arquivos revisáveis, fora do código).

Não importa `config`: o servidor MCP usa a busca pública, que carrega um prompt, e não pode
carregar o .env da raiz (caso 12 da prova do MCP).
"""
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parents[3] / "prompts"  # ecossistema-ia/prompts


def carregar(nome: str, **valores: str) -> str:
    """Lê `prompts/<nome>.md`, troca os marcadores `{CHAVE}` e recusa marcador sem valor."""
    texto = (PASTA / f"{nome}.md").read_text(encoding="utf-8").removesuffix("\n")
    for chave, valor in valores.items():
        marcador = "{" + chave + "}"
        if marcador not in texto:
            raise ValueError(f"prompts/{nome}.md não tem o marcador {marcador}")
        texto = texto.replace(marcador, valor)
    sobra = re.findall(r"\{[A-Z_]+\}", texto)
    if sobra:
        raise ValueError(f"prompts/{nome}.md tem marcador sem valor: {sobra}")
    return texto
