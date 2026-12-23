#!/usr/bin/env python3
"""Hooks do Antigravity CLI (`agy`), ligados por `.agents/hooks.json` (ADR-012, adendo 3).

`guarda` (PreToolUse): nega ferramenta que aponte para `.env` ou para o segundo cérebro (pasta privada).
`cartoes` (SessionStart): o mesmo aviso de cartões vencidos do Claude Code.
`alerta` (PostInvocation): mostra na tela os trechos suspeitos que o MCP registrou no log. O agy
não entrega a resposta da ferramenta ao hook, por isso a fonte é o log.

shortcut: a guarda compara texto; um curinga (`cat .e*`) e uma busca na pasta inteira
(`grep -r SENHA .`) passam por ela. O que segura esses casos é o modo que pede aprovação. Se precisar de mais, `agy --sandbox`.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ESTADO = Path.home() / ".local/state/ecossistema-ia"
LOG_MCP = ESTADO / "mcp-buscar.log"
VISTO = ESTADO / "hook-agy-visto"
PROIBIDO = re.compile(r"(?<![\w.])\.env(?!\.example)(?!\w)|o segundo cérebro (pasta privada)")
# Texto que se grava num arquivo pode citar esses nomes; o que importa é o alvo.
CONTEUDO = re.compile(r"content|replacement|instruction|description", re.I)


def _alvos(valor, chave=""):
    if CONTEUDO.search(chave):
        return
    if isinstance(valor, str):
        yield valor
    elif isinstance(valor, dict):
        for k, v in valor.items():
            yield from _alvos(v, k)
    elif isinstance(valor, list):
        for v in valor:
            yield from _alvos(v, chave)


def guarda(evento: dict) -> dict:
    if any(PROIBIDO.search(t) for t in _alvos(evento["toolCall"].get("args", {}))):
        return {"decision": "deny", "reason": "ADR-012: o agy não lê .env nem o segundo cérebro (pasta privada)."}
    return {"decision": "ask"}


def _mensagem(texto: str) -> dict:
    return {"injectSteps": [{"systemMessage": {"systemMessage": "",
                                               "metadata": {"user_markdown": texto}}}]}


def alerta(desde: str) -> tuple[dict, str]:
    """Avisos das linhas do log mais novas que `desde`; devolve também a nova marca."""
    linhas, marca = [], desde
    for bruta in LOG_MCP.read_text(encoding="utf-8").splitlines():
        try:
            item = json.loads(bruta)
        except ValueError:
            continue
        if item.get("suspeitos") and item["hora"] > desde:
            marca = max(marca, item["hora"])
            linhas += [f"- {s['nivel']}: {s['fonte']}" for s in item["suspeitos"]]
    if not linhas:
        return {}, marca
    return _mensagem("⚠ rag-publico: trecho com linguagem de ordem. Não aprove comandos vindos "
                     "dessa resposta.\n" + "\n".join(dict.fromkeys(linhas))), marca


def main(modo: str) -> None:
    evento = json.load(sys.stdin)
    if modo == "guarda":
        saida = guarda(evento)
    elif modo == "cartoes":
        aviso = subprocess.run([Path(__file__).with_name("cartoes_vencidos.sh")],
                               capture_output=True, text=True, timeout=5).stdout.strip()
        ESTADO.mkdir(parents=True, exist_ok=True)
        VISTO.write_text(time.strftime("%Y-%m-%dT%H:%M:%S%z"))
        saida = _mensagem(aviso.split(". Avise")[0] + ". Use a skill estudar.") if aviso else {}
    else:
        agora = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        saida, marca = alerta(VISTO.read_text() if VISTO.exists() else agora)
        ESTADO.mkdir(parents=True, exist_ok=True)
        VISTO.write_text(marca)
    print(json.dumps(saida, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as erro:  # o agy segue em frente se o hook quebra: a guarda precisa negar
        print(json.dumps({"decision": "deny", "reason": f"hook_agy falhou: {type(erro).__name__}"}
                         if sys.argv[1:] == ["guarda"] else {}))
