"""Testes do rastreio de voltas do agente no Langfuse (só metadados, nunca conteúdo)."""
import json

from projeto_ai.agente.rastreio import enviar_rastreio_langfuse, montar_lote_langfuse


def _spans(lote):
    return lote["resourceSpans"][0]["scopeSpans"][0]["spans"]


def _attr(span):
    """Atributos OTLP como dicionário (valor sem o nome do tipo)."""
    return {a["key"]: next(iter(a["value"].values())) for a in span["attributes"]}


def _resultado_exemplo():
    return {
        "resposta": "Treino com marcador abacaxi-segredo-999.",
        "modelo": "qwen3:4b",
        "erros_ferramenta": 1,
        "limite_atingido": False,
        "voltas": [
            {
                "volta": 1,
                "acao": "ferramenta",
                "ferramenta": "ler_arquivo",
                "ok": False,
                "duracao_s": 0.4,
                "tokens_entrada": 120,
                "tokens_saida": 18,
                "campo_extra_indevido": "abacaxi-segredo-999",
            },
            {
                "volta": 2,
                "acao": "responder",
                "ferramenta": None,
                "ok": True,
                "duracao_s": 0.6,
                "tokens_entrada": 180,
                "tokens_saida": 25,
            },
        ],
    }


def test_lote_langfuse_nao_vaza_resposta_nem_campo_extra():
    lote = montar_lote_langfuse(_resultado_exemplo(), rotulo="sensivel")
    texto = json.dumps(lote, ensure_ascii=False)
    assert "abacaxi-segredo-999" not in texto
    raiz, v1, v2 = _spans(lote)  # 1 raiz + 2 voltas
    assert raiz["name"] == "agente-react"
    tags = {x["stringValue"] for x in _attr(raiz)["langfuse.trace.tags"]["values"]}
    assert tags == {"agente:react", "rotulo:sensivel", "modelo:qwen3:4b"}
    assert not any("input" == k.split(".")[-1] or "output" == k.split(".")[-1] for s in (raiz, v1, v2) for k in _attr(s))
    assert _attr(v1)["langfuse.observation.level"] == "ERROR"
    assert json.loads(_attr(v1)["langfuse.observation.usage_details"]) == {"input": 120, "output": 18}
    assert _attr(v2)["langfuse.observation.level"] == "DEFAULT"
    assert _attr(v2)["langfuse.observation.model.name"] == "qwen3:4b"
    assert v1["parentSpanId"] == raiz["spanId"] and len(raiz["traceId"]) == 32


def test_enviar_rastreio_sem_chaves_nao_quebra(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
    ok, msg = enviar_rastreio_langfuse(_resultado_exemplo())
    assert not ok
    assert "chaves" in msg.lower()


def test_enviar_rastreio_sucesso_e_painel_desligado():
    enviados = []

    def fake_ok(url, corpo, cabecalhos):
        enviados.append((url, corpo, cabecalhos))
        return 200

    ok, _ = enviar_rastreio_langfuse(
        _resultado_exemplo(),
        host="http://127.0.0.1:3100",
        public_key="pk-test",
        secret_key="sk-test",
        enviar=fake_ok,
    )
    assert ok
    assert enviados[0][0] == "http://127.0.0.1:3100/api/public/otel/v1/traces"
    assert enviados[0][2]["Authorization"].startswith("Basic ")

    def fake_offline(url, corpo, cabecalhos):
        raise OSError("connection refused")

    ok2, msg2 = enviar_rastreio_langfuse(
        _resultado_exemplo(),
        public_key="pk-test",
        secret_key="sk-test",
        enviar=fake_offline,
    )
    assert not ok2
    assert "connection refused" in msg2


def test_total_voltas_conta_voltas_e_nao_chamadas():
    volta = {"volta": 1, "acao": "ferramenta", "ferramenta": "ler_arquivo", "ok": True}
    lote = montar_lote_langfuse({"modelo": "m", "voltas": [volta, volta]})
    assert _attr(_spans(lote)[0])["langfuse.observation.metadata.total_voltas"] == "1"


def test_rastro_com_nome_proprio_e_nome_desconhecido_nao_passa():
    res = {"modelo": "llama3.1:8b", "voltas": [{"volta": 1, "acao": "responder", "ok": True,
                                                 "tokens_entrada": 50, "tokens_saida": 9}]}
    raiz = _spans(montar_lote_langfuse(res, nome="relatorio-manha"))[0]
    assert raiz["name"] == "relatorio-manha"
    tags = {x["stringValue"] for x in _attr(raiz)["langfuse.trace.tags"]["values"]}
    assert "agente:relatorio-manha" in tags
    assert _spans(montar_lote_langfuse(res, nome="texto-livre-do-cliente"))[0]["name"] == "desconhecido"


def test_detalhes_do_relatorio_entram_so_se_estiverem_nas_listas_fechadas():
    res = {"modelo": "llama3.1:8b", "desfecho": "explicado-e-priorizado", "rotinas_total": 3,
           "rotinas_com_falha": ["backup", "/srv/dados/segredo.txt"],
           "voltas": [{"volta": 1, "acao": "responder", "ok": False, "etapa": "explicar", "faltaram": 1,
                       "rotinas_com_falha": ["backup", "/srv/dados/segredo.txt"], "duracao_s": 2.0,
                       "carga_s": 0.5, "tokens_por_s": 31.234, "inicio_ns": 1_000_000_000,
                       "tokens_entrada": 10, "tokens_saida": 3, "resposta": "abacaxi-segredo-999"}]}
    lote = montar_lote_langfuse(res, nome="relatorio-manha")
    texto = json.dumps(lote, ensure_ascii=False)
    assert "abacaxi-segredo-999" not in texto and "segredo.txt" not in texto
    raiz, v1 = _spans(lote)
    assert v1["name"] == "volta-1-explicar"
    a = _attr(v1)
    assert (a["langfuse.observation.metadata.etapa"], a["langfuse.observation.metadata.faltaram"]) == ("explicar", "1")
    assert a["langfuse.observation.metadata.carga_s"] == 0.5 and a["langfuse.observation.metadata.tokens_por_s"] == 31.2
    assert v1["startTimeUnixNano"] == "1000000000" and v1["endTimeUnixNano"] == "3000000000"
    assert raiz["startTimeUnixNano"] == "1000000000"
    ra = _attr(raiz)
    assert ra["langfuse.observation.metadata.desfecho"] == "explicado-e-priorizado"
    assert ra["langfuse.observation.metadata.rotinas_total"] == "3"
    outra = montar_lote_langfuse({**res, "desfecho": "texto livre"}, nome="relatorio-manha")
    assert _attr(_spans(outra)[0])["langfuse.observation.metadata.desfecho"] == "desconhecido"


def test_relatorio_nao_leva_campos_que_so_o_agente_react_tem():
    relatorio = {"modelo": "llama3.1:8b", "desfecho": "tudo-certo", "rotinas_total": 3, "voltas": []}
    ra = _attr(_spans(montar_lote_langfuse(relatorio, nome="relatorio-manha"))[0])
    assert "langfuse.observation.metadata.erros_ferramenta" not in ra
    assert "langfuse.observation.metadata.limite_atingido" not in ra
    agente = {"modelo": "m", "voltas": [], "erros_ferramenta": 0, "limite_atingido": False}
    aa = _attr(_spans(montar_lote_langfuse(agente))[0])
    assert aa["langfuse.observation.metadata.erros_ferramenta"] == "0"  # no agente, zero continua aparecendo
