"""Envio de metadados do agente ReAct para o Langfuse local (Fase 5, passo 3; ADR-011).

Lista estrita do que sai: só modelo, tags validadas, contagem de voltas, nome da ferramenta,
ok/erro, tempo e tokens. Pergunta, resposta, argumentos e conteúdo de arquivo NUNCA entram.
"""
import base64
from collections.abc import Callable
import json
import os
import secrets
import time
import urllib.error
import urllib.request

ROTULOS = frozenset({"publico", "sensivel"})
FERRAMENTAS_CONHECIDAS = frozenset({"listar_arquivos", "ler_arquivo"})
# Listas fechadas: só estes valores chegam ao painel, nunca texto livre.
NOMES = frozenset({"agente-react", "relatorio-manha"})
ETAPAS = frozenset({"explicar", "priorizar"})
ROTINAS = frozenset({"provas", "podar-logs", "backup"})
DESFECHOS = frozenset({"tudo-certo", "so-placar", "so-explicado", "explicado-e-priorizado"})


def _atributos(pares: dict) -> list[dict]:
    """Dicionário simples -> atributos OTLP/JSON."""
    def valor(v):
        if isinstance(v, bool):
            return {"boolValue": v}
        if isinstance(v, int):
            return {"intValue": str(v)}
        if isinstance(v, float):
            return {"doubleValue": v}
        if isinstance(v, list):
            return {"arrayValue": {"values": [valor(x) for x in v]}}
        return {"stringValue": str(v)}

    return [{"key": k, "value": valor(v)} for k, v in pares.items() if v is not None]


def _rotinas(lista) -> list[str]:
    return [r for r in (lista or []) if r in ROTINAS]


def montar_lote_langfuse(
    resultado: dict,
    *,
    rotulo: str = "sensivel",
    trace_id: str | None = None,
    nome: str = "agente-react",
) -> dict:
    """Monta o payload OTLP/JSON do rastro só com metadados (sem texto do cliente).

    O Langfuse 4 (modo `events_only`) recusa rastros em `/api/public/ingestion`.
    """
    rot = rotulo if rotulo in ROTULOS else "sensivel"
    nome = nome if nome in NOMES else "desconhecido"
    modelo = str(resultado.get("modelo") or "desconhecido")
    voltas = resultado.get("voltas") or []
    tid = trace_id or secrets.token_hex(16)
    raiz = secrets.token_hex(8)
    do_rastro = {
        "langfuse.trace.name": nome,
        "langfuse.trace.tags": [f"agente:{nome.removeprefix('agente-')}", f"rotulo:{rot}", f"modelo:{modelo}"],
    }

    def span(nome, ini, fim, atributos, pai=None, sid=None, ok=True):
        s = {
            "traceId": tid,
            "spanId": sid or secrets.token_hex(8),
            "name": nome,
            "kind": 1,
            "startTimeUnixNano": str(ini),
            "endTimeUnixNano": str(fim),
            "attributes": _atributos({**do_rastro, **atributos}),
            "status": {"code": 1 if ok else 2},
        }
        return {**s, "parentSpanId": pai} if pai else s

    inicio = cursor = time.time_ns()
    spans = []
    for v in voltas:
        dur = max(0.0, float(v.get("duracao_s", 0.0)))
        if isinstance(v.get("inicio_ns"), int):  # horário real da etapa, quando quem chamou o mediu
            cursor = v["inicio_ns"]
            inicio = cursor if not spans else min(inicio, cursor)
        fim = cursor + int(dur * 1e9)
        acao = "ferramenta" if v.get("acao") == "ferramenta" else "responder"
        bruta = v.get("ferramenta")
        ferr = bruta if bruta in FERRAMENTAS_CONHECIDAS else ("desconhecida" if bruta else None)
        ok = bool(v.get("ok", False))
        num = int(v.get("volta", 0))
        uso = {"input": int(v.get("tokens_entrada", 0)), "output": int(v.get("tokens_saida", 0))}
        etapa = v.get("etapa") if v.get("etapa") in ETAPAS else None
        spans.append(span(f"volta-{num}-{ferr or etapa or acao}", cursor, fim, {
            "langfuse.observation.type": "generation",
            "langfuse.observation.model.name": modelo,
            "langfuse.observation.level": "DEFAULT" if ok else "ERROR",
            "langfuse.observation.usage_details": json.dumps(uso),
            "langfuse.observation.metadata.volta": num,
            "langfuse.observation.metadata.acao": acao,
            "langfuse.observation.metadata.ferramenta": ferr,
            "langfuse.observation.metadata.ok": ok,
            "langfuse.observation.metadata.etapa": etapa,
            "langfuse.observation.metadata.faltaram": int(v["faltaram"]) if "faltaram" in v else None,
            "langfuse.observation.metadata.rotinas_com_falha": _rotinas(v.get("rotinas_com_falha")) or None,
            "langfuse.observation.metadata.carga_s": round(float(v["carga_s"]), 2) if "carga_s" in v else None,
            "langfuse.observation.metadata.tokens_por_s": round(float(v["tokens_por_s"]), 1) if "tokens_por_s" in v else None,
        }, pai=raiz, ok=ok))
        cursor = fim

    spans.insert(0, span(nome, inicio, cursor, {
        "langfuse.observation.metadata.total_voltas": len({v.get("volta") for v in voltas}),
        "langfuse.observation.metadata.erros_ferramenta": int(resultado["erros_ferramenta"]) if "erros_ferramenta" in resultado else None,
        "langfuse.observation.metadata.limite_atingido": bool(resultado["limite_atingido"]) if "limite_atingido" in resultado else None,
        "langfuse.observation.metadata.desfecho": (
            resultado["desfecho"] if resultado["desfecho"] in DESFECHOS else "desconhecido") if "desfecho" in resultado else None,
        "langfuse.observation.metadata.rotinas_total": int(resultado["rotinas_total"]) if "rotinas_total" in resultado else None,
        "langfuse.observation.metadata.rotinas_com_falha": _rotinas(resultado.get("rotinas_com_falha")) or None,
    }, sid=raiz))
    return {"resourceSpans": [{"resource": {"attributes": _atributos({"service.name": nome})},
                               "scopeSpans": [{"scope": {"name": "projeto_ai.agente"}, "spans": spans}]}]}


def _post_padrao(url: str, corpo: bytes, cabecalhos: dict) -> int:
    req = urllib.request.Request(url, data=corpo, headers=cabecalhos)
    with urllib.request.urlopen(req, timeout=15) as r:
        # 200 ainda pode recusar spans (`partialSuccess`): conta como falha.
        parcial = json.loads(r.read() or b"{}").get("partialSuccess") or {}
        return 422 if int(parcial.get("rejectedSpans") or 0) else r.status


def enviar_rastreio_langfuse(
    resultado: dict,
    *,
    rotulo: str = "sensivel",
    nome: str = "agente-react",
    host: str | None = None,
    public_key: str | None = None,
    secret_key: str | None = None,
    enviar: Callable[[str, bytes, dict], int] | None = None,
) -> tuple[bool, str]:
    """Envia o lote só-metadados ao Langfuse; nunca derruba o agente se o painel falhar."""
    pk = public_key or os.environ.get("LANGFUSE_PUBLIC_KEY")
    sk = secret_key or os.environ.get("LANGFUSE_SECRET_KEY")
    if not pk or not sk:
        return False, "chaves do Langfuse ausentes no ambiente"
    destino = (host or os.environ.get("LANGFUSE_HOST", "http://127.0.0.1:3100")).rstrip("/")
    cred = base64.b64encode(f"{pk}:{sk}".encode()).decode()
    cabecalhos = {"Content-Type": "application/json", "Authorization": f"Basic {cred}",
                  "x-langfuse-ingestion-version": "4"}
    corpo = json.dumps(montar_lote_langfuse(resultado, rotulo=rotulo, nome=nome), ensure_ascii=False).encode()
    try:
        codigo = (enviar or _post_padrao)(destino + "/api/public/otel/v1/traces", corpo, cabecalhos)
        return codigo == 200, f"HTTP {codigo}"
    except (urllib.error.URLError, OSError, ValueError) as e:
        return False, str(e)
