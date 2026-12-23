"""Testes do ciclo ReAct do primeiro agente (sem chamar o Ollama real)."""
import json
from pathlib import Path

import pytest

from projeto_ai.agente.react import rodar_react


@pytest.fixture
def ambiente(tmp_path: Path):
    av = tmp_path / "09-saude/avaliacoes"
    av.mkdir(parents=True)
    (av / "2026-12-18.md").write_text("# Treino\nMarcador: abacaxi-segredo-999\n", encoding="utf-8")
    segredo = tmp_path / "segredo.txt"
    segredo.write_text("nao-pode-ler\n", encoding="utf-8")
    return tmp_path, (av,)


def _resp(content="", tool_calls=None, tin=10, tout=5):
    msg = {"role": "assistant", "content": content}
    if tool_calls is not None:
        msg["tool_calls"] = tool_calls
    return {"message": msg, "tokens_entrada": tin, "tokens_saida": tout, "duracao_s": 0.1}


def test_react_lista_le_e_responde_sem_vazar_conteudo_nos_metadados(ambiente):
    base, permitidos = ambiente
    roteiro = iter([
        _resp(tool_calls=[{"function": {"name": "listar_arquivos", "arguments": {}}}]),
        _resp(tool_calls=[{"function": {"name": "ler_arquivo", "arguments": json.dumps({"caminho": "09-saude/avaliacoes/2026-12-18.md"})}}]),
        _resp(content="Li o treino de 2026-12-18."),
    ])
    observacoes = []

    def modelo_falso(mensagens, ferramentas):
        observacoes.extend(m["content"] for m in mensagens if m["role"] == "tool")
        return next(roteiro)

    res = rodar_react(
        "Qual o treino de hoje? (abacaxi-segredo-999)",
        modelo="modelo-teste",
        chamar_modelo=modelo_falso,
        base=base,
        permitidos=permitidos,
    )
    assert res["resposta"] == "Li o treino de 2026-12-18."
    assert not res["limite_atingido"]
    assert res["erros_ferramenta"] == 0
    assert [v["acao"] for v in res["voltas"]] == ["ferramenta", "ferramenta", "responder"]
    assert [v["ferramenta"] for v in res["voltas"]] == ["listar_arquivos", "ler_arquivo", None]
    assert any("abacaxi-segredo-999" in o for o in observacoes)
    # Metadados das voltas (o que irá ao Langfuse) NUNCA carregam texto do arquivo nem da pergunta
    assert "abacaxi-segredo-999" not in json.dumps(res["voltas"])


def test_react_conta_erros_de_ferramenta_e_segue_seguro(ambiente):
    base, permitidos = ambiente
    roteiro = iter([
        _resp(tool_calls=[{"function": {"name": "apagar_tudo", "arguments": {}}}]),
        _resp(tool_calls=[{"function": {"name": "ler_arquivo", "arguments": {"caminho": "../segredo.txt"}}}]),
        _resp(content="Não tenho acesso a esse arquivo."),
    ])
    res = rodar_react(
        "Leia segredo.txt",
        modelo="modelo-teste",
        chamar_modelo=lambda m, f: next(roteiro),
        base=base,
        permitidos=permitidos,
    )
    assert res["erros_ferramenta"] == 2
    assert not res["limite_atingido"]
    assert [v["ok"] for v in res["voltas"]] == [False, False, True]


def test_react_para_no_limite_de_voltas(ambiente):
    base, permitidos = ambiente
    chamadas = 0

    def loop_infinito(mensagens, ferramentas):
        nonlocal chamadas
        chamadas += 1
        return _resp(tool_calls=[{"function": {"name": "listar_arquivos", "arguments": {}}}])

    res = rodar_react(
        "Fique listando para sempre",
        modelo="modelo-teste",
        max_voltas=3,
        chamar_modelo=loop_infinito,
        base=base,
        permitidos=permitidos,
    )
    assert chamadas == 3
    assert res["limite_atingido"] is True
    assert len(res["voltas"]) == 3


def test_react_padrao_ativa_pensar_e_instrui_listar_primeiro():
    import inspect
    from projeto_ai.agente.react import SISTEMA_PADRAO, rodar_react

    assert inspect.signature(rodar_react).parameters["pensar"].default is True
    assert "listar_arquivos" in SISTEMA_PADRAO


def test_recusa_ollama_fora_da_maquina(monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", "http://10.0.0.9:11434")
    with pytest.raises(RuntimeError, match="127.0.0.1"):
        rodar_react("oi", modelo="llama3.2")


def test_resposta_vazia_nao_conta_como_ok():
    def modelo_mudo(mensagens, ferramentas):
        return {"message": {"role": "assistant", "content": ""}, "tokens_saida": 1024}

    r = rodar_react("oi", chamar_modelo=modelo_mudo)
    assert r["voltas"][-1]["ok"] is False and r["resposta"]
