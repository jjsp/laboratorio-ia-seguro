"""Testes unitários do porteiro do gateway (sem subir o container do LiteLLM)."""
import asyncio
import importlib.util
import sys
import types
from pathlib import Path

import pytest

CAMINHO = Path(__file__).resolve().parents[1] / "infra/litellm/porteiro_pedido.py"


@pytest.fixture
def mod(monkeypatch):
    class FakeHTTPException(Exception):
        def __init__(self, status_code: int, detail=None):
            self.status_code = status_code
            self.detail = detail

    fastapi_mod = types.ModuleType("fastapi")
    fastapi_mod.HTTPException = FakeHTTPException

    litellm_mod = types.ModuleType("litellm")
    integ_mod = types.ModuleType("litellm.integrations")
    cl_mod = types.ModuleType("litellm.integrations.custom_logger")
    cl_mod.CustomLogger = type("CustomLogger", (), {})

    proxy_mod = types.ModuleType("litellm.proxy")
    ps_mod = types.ModuleType("litellm.proxy.proxy_server")
    ps_mod.app = types.SimpleNamespace(middleware_stack=object(), build_middleware_stack=lambda: object())
    ps_mod.llm_router = types.SimpleNamespace(model_names=["rag-resposta-notebook"], fallbacks=[], get_model_list=lambda **_: [])

    for nome, m in [
        ("fastapi", fastapi_mod),
        ("litellm", litellm_mod),
        ("litellm.integrations", integ_mod),
        ("litellm.integrations.custom_logger", cl_mod),
        ("litellm.proxy", proxy_mod),
        ("litellm.proxy.proxy_server", ps_mod),
    ]:
        monkeypatch.setitem(sys.modules, nome, m)

    spec = importlib.util.spec_from_file_location("porteiro_pedido_test", CAMINHO)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_limpar_metadados_remove_spend_logs_sem_requester_metadata(mod):
    data = {
        "metadata": {"spend_logs_metadata": {"segredo": "nao-vazar"}, "tags": ["rotulo:sensivel"]},
        "proxy_server_request": {"headers": {"x-livre": "vaza", "x-sensibilidade": "sensivel"}},
    }
    mod._limpar_metadados(data)
    assert "spend_logs_metadata" not in data["metadata"]
    assert data["proxy_server_request"]["headers"] == {"x-sensibilidade": "sensivel"}


def test_recusa_limpa_body_original_e_spend_logs(mod):
    data = {
        "messages": [{"role": "user", "content": "segredo-123"}],
        "metadata": {"spend_logs_metadata": {"x": "segredo-123"}},
        "proxy_server_request": {
            "headers": {"x-sensibilidade": "sensivel"},
            "body": {"model": "rag-resposta-notebook", "messages": [{"role": "user", "content": "segredo-123"}], "campo_proibido": 1},
        },
    }
    with pytest.raises(Exception):
        asyncio.run(mod.porteiro.async_pre_call_hook(None, None, data, "completion"))
    assert "segredo-123" not in str(data)


def test_guarda_rotas_recusa_corpo_acima_do_limite(mod):
    chamado = False

    async def seguinte(scope, receive, send):
        nonlocal chamado
        chamado = True

    guarda = mod._GuardaRotas(seguinte)
    respostas = []

    async def receive():
        return {"type": "http.request", "body": b"x" * (mod.MAX_CORPO + 1), "more_body": False}

    async def send(msg):
        respostas.append(msg)

    scope = {"type": "http", "path": "/v1/chat/completions", "method": "POST"}
    asyncio.run(guarda(scope, receive, send))
    assert not chamado
    assert respostas[0]["status"] == 413


def test_guarda_rotas_query_string_nao_utf8(mod):
    chamado = False

    async def seguinte(scope, receive, send):
        nonlocal chamado
        chamado = True

    guarda = mod._GuardaRotas(seguinte)
    respostas = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(msg):
        respostas.append(msg)

    asyncio.run(guarda({"type": "http", "path": "/utils/token_counter", "query_string": b"\xff=1&call_endpoint=true"}, receive, send))
    assert not chamado
    assert respostas[0]["status"] == 400

    asyncio.run(guarda({"type": "http", "path": "/utils/token_counter", "query_string": b"\xff=1"}, receive, send))
    assert chamado


def test_guarda_rotas_repassa_post_valido_intacto(mod):
    recebido = b""

    async def seguinte(scope, receive, send):
        nonlocal recebido
        m = await receive()
        recebido = m["body"]

    guarda = mod._GuardaRotas(seguinte)
    payload = b'{"model":"rag-resposta-notebook","messages":[{"role":"user","content":"oi"}]}'

    async def receive():
        return {"type": "http.request", "body": payload, "more_body": False}

    async def send(msg):
        raise AssertionError(f"não devia responder antes do seguinte: {msg}")

    asyncio.run(guarda({"type": "http", "path": "/v1/chat/completions", "method": "POST"}, receive, send))
    assert recebido == payload
