"""Apaga dos logs com pergunta as linhas com mais de 90 dias (decisão do Juan, 21/12/2026).

Sem argumentos: poda o log do MCP (no servidor) e o do segundo cérebro (dentro do Open WebUI,
rodando este mesmo arquivo lá). Com argumentos: poda os caminhos dados. Só biblioteca padrão.
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

DIAS = 90
ESTADO = Path.home() / ".local/state/ecossistema-ia"
NO_CONTAINER = "/app/backend/data/cerebro-consultas.log"


def _velha(linha: str, corte: datetime) -> bool:
    try:
        return datetime.strptime(json.loads(linha)["hora"], "%Y-%m-%dT%H:%M:%S%z") < corte
    except (ValueError, KeyError, TypeError):
        return False  # sem data legível, não apaga


def podar(caminho: Path, agora: datetime | None = None) -> int:
    """Reescreve o mesmo arquivo sem as linhas vencidas; devolve quantas saíram."""
    if not caminho.is_file():
        return 0
    corte = (agora or datetime.now(timezone.utc)) - timedelta(days=DIAS)
    linhas = caminho.read_text(encoding="utf-8", errors="surrogateescape").splitlines(keepends=True)
    ficam = [linha for linha in linhas if not _velha(linha, corte)]
    if len(ficam) < len(linhas):
        # shortcut: uma linha gravada entre a leitura e a escrita se perde; aceitável a 1x por dia, de madrugada
        caminho.write_text("".join(ficam), encoding="utf-8", errors="surrogateescape")
    return len(linhas) - len(ficam)


if __name__ == "__main__":
    if sys.argv[1:]:
        for c in sys.argv[1:]:
            print(f"{c}: {podar(Path(c))} linha(s) apagada(s)")
    else:
        for c in sorted(ESTADO.glob("mcp-buscar.log*")):
            print(f"{c.name}: {podar(c)} linha(s) apagada(s)")
        with open(__file__, "rb") as eu:
            sys.stdout.flush()
            subprocess.run(["docker", "exec", "-i", "open-webui", "python3", "-", NO_CONTAINER], stdin=eu, check=True)
