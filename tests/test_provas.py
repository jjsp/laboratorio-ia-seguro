"""As provas do laboratório, num comando só: `uv run pytest`. As 5 herdadas da Fase 4
(linha de base da aula 11, seção 0a) e as da Fase 5.

Cada prova continua sendo o script de `scripts/` (que segue rodando sozinho). Aqui, o pytest
roda o script e exige duas coisas: que ele termine sem erro e que o placar seja EXATAMENTE o
da linha de base (aula 11, seção 0a). Um placar diferente, mesmo maior, é falha: quer dizer que
a prova mudou, e isso tem de ser uma decisão registrada, não um acaso.

Precisam do gateway, do banco e do Ollama no ar. As marcadas com `pc` precisam do PC ligado:
sem ele, `uv run pytest -m "not pc"`.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]


def rodar(*args: str) -> subprocess.CompletedProcess:
    """Roda o script sem gravar relatório em resultados/: o relatório fica para quando o script
    roda sozinho (decisão do Juan, 16/12/2026), para a pasta não acumular um par por rodada."""
    ambiente = {**os.environ, "PROVA_SEM_RELATORIO": "1"}
    return subprocess.run([sys.executable, *args], cwd=RAIZ, capture_output=True, text=True, timeout=900,
                          env=ambiente)


@pytest.mark.parametrize("script, placar", [
    pytest.param(["scripts/testar_sensivel.py"], r"^7/7 ok", id="sensivel-7"),
    pytest.param(["scripts/provar_roteamento_gateway.py", "aberto"], r"^20/20 ok", id="roteamento-20",
                 marks=pytest.mark.pc),
    pytest.param(["scripts/provar_mcp.py"], r"^17/17$", id="mcp-17"),
    pytest.param(["scripts/provar_cerebro.py"], r"^11/11$", id="cerebro-11", marks=pytest.mark.pc),
    pytest.param(["scripts/provar_teto_e_rotas.py"], r"^12/12$", id="teto-rotas-12"),  # Fase 5
    pytest.param(["scripts/provar_painel.py"], r"^26/26$", id="painel-26"),  # Fase 5, precisa do Langfuse no ar
])
def test_prova(script, placar):
    r = rodar(*script)
    saida = r.stdout + r.stderr
    assert r.returncode == 0, f"{script[0]} terminou com erro {r.returncode}:\n{saida[-3000:]}"
    assert re.search(placar, saida, re.MULTILINE), f"placar diferente do esperado ({placar}):\n{saida[-3000:]}"


def test_busca_hibrida_10_de_10():
    """A prova da Fase 2 não sai com erro ao falhar: o placar é lido da tabela que ela imprime."""
    r = rodar("scripts/avaliar_fase2.py")
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    m = re.search(r"^\| hibrida \| (\d+)/10 \|", r.stdout, re.MULTILINE)
    assert m, "a tabela de placar não apareceu:\n" + r.stdout[-3000:]
    assert m.group(1) == "10", f"busca híbrida deu {m.group(1)}/10"
