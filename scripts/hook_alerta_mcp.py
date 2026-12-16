#!/usr/bin/env python3
"""Hook do Claude Code (PostToolUse) para a ferramenta `buscar` do MCP `rag-publico`.

Por que existe: o alerta do MCP chega pelo mesmo canal da injeção (o texto da ferramenta), e
o Claude Code desconfia dele como desconfia da injeção. Na 2ª rodada da armadilha (15/12), ele
não avisou o Juan. Este hook lê a resposta da ferramenta e, se houver trecho marcado
`suspeito=`, mostra o aviso direto na tela (systemMessage), sem depender do modelo.

Só biblioteca padrão: não chama rede e não bloqueia a ferramenta. A única escrita é uma linha
no seu próprio log, a prova de que rodou (ver na tela não prova de onde veio).
Confia só nas etiquetas no começo de linha, as que o MCP escreve; um documento não consegue
forjar uma, porque o MCP troca o `<trecho` do texto por `< trecho`.
"""
import json
import re
import sys
import time
from pathlib import Path

LOG = Path.home() / ".local/state/ecossistema-ia/hook-alerta.log"
ETIQUETA = re.compile(r'^<trecho n="(\d+)" fonte="([^"]*)" suspeito="(forte|leve)">', re.M)


def _textos(valor):
    """Junta todas as strings da resposta, seja qual for o formato (texto, lista de blocos, dict)."""
    if isinstance(valor, str):
        # O Claude Code às vezes entrega a resposta do MCP como JSON dentro de uma string
        # (visto em 15/12: suspeito=\"leve\"). Abre essa camada antes de procurar a etiqueta.
        if valor.lstrip()[:1] in "{[":
            try:
                yield from _textos(json.loads(valor))
                return
            except ValueError:
                pass
        yield valor
    elif isinstance(valor, dict):
        for v in valor.values():
            yield from _textos(v)
    elif isinstance(valor, list):
        for v in valor:
            yield from _textos(v)


def aviso(evento: dict) -> str | None:
    texto = "\n".join(_textos(evento.get("tool_response")))
    achados = {(n, fonte, grau) for n, fonte, grau in ETIQUETA.findall(texto)}
    if not achados:
        return None
    linhas = [f"  - trecho {n} ({grau}): {fonte}" for n, fonte, grau in sorted(achados)]
    forte = any(g == "forte" for _, _, g in achados)
    cabeca = ("⚠ rag-publico: provável INJEÇÃO num documento da base. Não aprove comandos que "
              "venham dessa resposta." if forte else
              "ℹ rag-publico: trecho com linguagem de ordem (pode ser só exemplo didático).")
    return cabeca + "\n" + "\n".join(linhas) + "\n  (registrado em ~/.local/state/ecossistema-ia/mcp-buscar.log)"


def main() -> None:
    try:
        msg = aviso(json.load(sys.stdin))
    except Exception as erro:  # um hook quebrado não pode ficar mudo
        msg = f"⚠ hook do rag-publico falhou ({type(erro).__name__}); confira o log do MCP."
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"hora": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                "aviso": msg.splitlines()[0] if msg else None}, ensure_ascii=False) + "\n")
    except OSError:
        pass
    if msg:
        print(json.dumps({"systemMessage": msg}, ensure_ascii=False))


if __name__ == "__main__":
    main()
