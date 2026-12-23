"""Os hooks do agy: a guarda nega .env e o pessoal, e o alerta lê o log do MCP (ADR-012)."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("hook_agy", Path(__file__).resolve().parents[1] / "scripts/hook_agy.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


def decisao(**args):
    return hook.guarda({"toolCall": {"args": args}})["decision"]


def test_guarda():
    for alvo in (".env", "cat infra/.env", "/x/projeto-ai/o segundo cérebro (pasta privada)PAINEL.md", "grep a .env*"):
        assert decisao(CommandLine=alvo) == "deny", alvo
    for alvo in (".env.example", "ls .venv/bin", "os.environ", "uv run pytest"):
        assert decisao(CommandLine=alvo) == "ask", alvo
    assert decisao(TargetFile="notas.md", CodeContent="o .env fica fora do git") == "ask"


def test_guarda_quebrada_nega():
    r = subprocess.run([sys.executable, hook.__file__, "guarda"], input="{", capture_output=True, text=True)
    assert json.loads(r.stdout)["decision"] == "deny"


def test_alerta(tmp_path, monkeypatch):
    log = tmp_path / "log"
    log.write_text(json.dumps({"hora": "2026-12-18T10:00:00-0300",
                               "suspeitos": [{"fonte": "a.md", "nivel": "forte"}]}) + "\n")
    monkeypatch.setattr(hook, "LOG_MCP", log)
    saida, marca = hook.alerta("2026-12-18T09:00:00-0300")
    assert "a.md" in json.dumps(saida) and marca == "2026-12-18T10:00:00-0300"
    assert hook.alerta(marca)[0] == {}
