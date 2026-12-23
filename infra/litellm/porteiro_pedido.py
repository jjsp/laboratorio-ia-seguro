"""Porteiro de pedido do gateway (Fase 3, passo 2, bloco 4).

Lista do que é PERMITIDO, não do que é proibido. O LiteLLM já recusa os campos
perigosos que conhece (api_base, base_url, user_config, model_list), mas a prova de
14/12 achou dois furos que a lista dele não pega:
  - `api_key` no pedido troca a chave que o gateway manda para a máquina;
  - pedir pelo nome real de uma máquina (`ollama_chat/llama3.1:8b`) pula o nome lógico
    e a volta automática.
Aqui, só entram os nomes lógicos da config e os campos que o nosso código usa. O resto
vira 400 antes do roteamento. Um campo novo legítimo entra nesta lista, com revisão.

Regra de sensibilidade (Fase 3, passo 3; ADR-008): o pedido diz o que carrega no
cabeçalho `x-sensibilidade` (`publico` ou `sensivel`). SEM o cabeçalho, conta como
sensível (falha fechada). Pedido sensível só pode ir para o Ollama do notebook: o
porteiro olha o DESTINO DE FATO, todas as máquinas do nome pedido e das voltas dele,
e não o nome. O PC também fica de fora (ADR-005: lá só entra dado público).

Teto de saída (Fase 5, ficha de parâmetros; SAIF *Denial of ML Service*): um pedido pode
pedir no máximo TETO_SAIDA tokens de resposta. Acima disso, 400. Sem pedir, recebe o teto,
para nenhum motor escrever sem limite.

Rotas (Fase 5, 16/12/2026): o gateway do LiteLLM tem mais de 600 rotas. A prova de 16/12 achou
três que mandam o texto ao Google SEM passar por este porteiro (a contagem de tokens no
provedor: `/utils/token_counter?call_endpoint=true` e as duas `:countTokens`). Por isso,
também aqui vale a lista do que é PERMITIDO: ao carregar, o porteiro põe na frente do
servidor inteiro uma guarda que só deixa passar as rotas de ROTAS_PERMITIDAS. A contagem fica, mas só a estimativa local (sem `call_endpoint`).

Carregado pela config (`litellm_settings.callbacks`), montado só para leitura.
Não registra o conteúdo do pedido: só o nome do campo recusado.
"""

import json

from fastapi import HTTPException
from litellm.integrations.custom_logger import CustomLogger

CAMPOS_PERMITIDOS = frozenset({
    "model", "messages", "temperature", "top_p", "max_tokens", "max_completion_tokens",
    "stop", "seed", "stream", "stream_options", "n", "response_format",
})
# O LiteLLM põe a própria `metadata` no corpo antes de o porteiro ver. A do cliente
# chega separada em `requester_metadata`, onde o LiteLLM só acrescenta estes dois:
METADATA_DO_LITELLM = frozenset({"headers", "used_client_oauth_token"})

TETO_SAIDA = 1024  # tokens de resposta por pedido (medido: o RAG usa bem menos; ver aula 03, seção 11)
MAX_CORPO = 1_048_576  # 1 MiB: limite de leitura no guarda ASGI antes da autenticação (SAIF DoS)

# As únicas rotas HTTP que ficam no ar. Rota nova legítima entra aqui, com revisão e prova.
ROTAS_PERMITIDAS = frozenset({
    "/v1/chat/completions", "/chat/completions",     # o que o nosso código usa
    "/health/liveliness", "/health/readiness",       # saúde, sem chamar modelo
    "/utils/token_counter",                          # só a estimativa local (ver _GuardaContagem)
})

ROTAS_DE_CHAT = frozenset({"/v1/chat/completions", "/chat/completions"})

# Cabeçalhos com que o cliente mexe no registro e no roteamento do LiteLLM (Fase 5, painel):
# `litellm-disable-message-redaction` religa o corpo no registro; `x-litellm-disable-callbacks`
# some com a chamada do painel; `x-litellm-tags` e afins põem texto livre do cliente no painel.
# Nada disso o nosso código usa: qualquer cabeçalho com estes prefixos vira 400.
PREFIXOS_DE_CONTROLE = ("litellm-", "x-litellm-", "langfuse")

ROTULOS = frozenset({"publico", "sensivel"})
ROTULO_PADRAO = "sensivel"  # sem rótulo, trata como sensível
# Onde dado sensível pode ser processado: só o Ollama do próprio notebook (ADR-003).
DESTINOS_PARA_SENSIVEL = frozenset({"http://127.0.0.1:11434", "http://localhost:11434"})


def _recusar(motivo: str) -> None:
    raise HTTPException(status_code=400, detail={"error": f"Porteiro do pedido: {motivo}"})


class PorteiroPedido(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data: dict, call_type):
        try:
            data = await self._conferir(data, call_type)
            _limpar_metadados(data)
            return data
        except Exception:  # qualquer falha limpa antes de subir (HTTPException é só o caso comum)
            _limpar_metadados(data)
            # O callback de falha do Langfuse grava o pedido recusado em `modelParameters`, em claro
            # (achado da prova do painel, 17/12/2026). Troca o conteúdo antes de a falha subir.
            data["messages"] = [{"role": "user", "content": "redacted-by-porteiro"}]
            if isinstance(data.get("proxy_server_request"), dict):
                data["proxy_server_request"].pop("body", None)
            # Cabeçalhos x-litellm-session-id e -trace-id, recusados, ainda viram sessionId no registro.
            for campo in ("stop", "response_format", "litellm_session_id", "litellm_trace_id"):
                data.pop(campo, None)
            for campo in ("session_id", "trace_id"):
                (data.get("metadata") or {}).pop(campo, None)
            if isinstance(data.get("metadata"), dict):
                data["metadata"]["tags"] = []  # o x-litellm-tags recusado ainda vira tag do evento
            raise

    async def _conferir(self, data: dict, call_type):
        if call_type not in ("completion", "acompletion"):
            _recusar(f"rota não permitida ({call_type}).")
        pedido = data.get("proxy_server_request") or {}
        # Credenciais (api_key e afins) saem da cópia do corpo, mas o LiteLLM anota o nome aqui.
        if pedido.get("credential_fields"):
            _recusar(f"credencial no pedido não é permitida: {', '.join(pedido['credential_fields'])}.")
        _barrar_cabecalhos_de_controle(pedido)
        corpo = pedido.get("body")
        if not isinstance(corpo, dict):
            _recusar("não deu para ler o pedido original.")  # falha fechada
        extras = sorted(set(corpo) - CAMPOS_PERMITIDOS - {"metadata"})
        do_cliente = ((corpo.get("metadata") or {}).get("requester_metadata") or {})
        if set(do_cliente) - METADATA_DO_LITELLM:
            extras.append("metadata")
        if extras:
            _recusar(f"campo(s) não permitido(s): {', '.join(extras)}.")
        from litellm.proxy.proxy_server import llm_router
        nomes_logicos = set(llm_router.model_names) if llm_router else set()
        if corpo.get("model") not in nomes_logicos:
            _recusar(f"modelo não permitido; use um destes: {', '.join(sorted(nomes_logicos))}.")
        for campo in ("max_tokens", "max_completion_tokens"):
            valor = corpo.get(campo)
            if valor is not None and (not isinstance(valor, int) or isinstance(valor, bool)
                                      or valor < 1 or valor > TETO_SAIDA):
                _recusar(f"{campo} acima do teto ({TETO_SAIDA}) ou inválido.")
        if corpo.get("max_tokens") is None and corpo.get("max_completion_tokens") is None:
            data["max_tokens"] = TETO_SAIDA  # sem pedir, recebe o teto
        rotulo = _rotulo(pedido)
        if rotulo == "sensivel":
            fora = _destinos_fora_do_notebook(llm_router, corpo["model"])
            if fora:
                _recusar(f"dado sensível só vai para o notebook; '{corpo['model']}' pode ir para "
                         f"{', '.join(fora)}. Use um nome que só roda no notebook, ou, se o dado "
                         "for público, mande o cabeçalho x-sensibilidade: publico.")
        # Etiquetas do painel (Langfuse, ADR-011): só o rótulo validado e o nome lógico já conferido; o
        # que o cliente mandar (cabeçalho, User-Agent) é descartado. Elas ficam nas `tags` do evento
        # (a API v2 de observações não as devolve; a prova lê no ClickHouse). O rótulo vai também nos
        # cabeçalhos gravados, porque a metadata de cada registro mostra esse campo.
        data.setdefault("metadata", {})["tags"] = [f"rotulo:{rotulo}", f"pedido:{corpo['model']}"]
        data.setdefault("proxy_server_request", {}).setdefault("headers", {})["x-sensibilidade"] = rotulo
        return data


def _limpar_metadados(data: dict) -> None:
    """O LiteLLM copia os cabeçalhos x- de `proxy_server_request` para o log, e o Langfuse os grava em
    claro (achado da prova do painel, 17/12/2026). Só o rótulo já validado segue; texto livre não."""
    meta = data.get("metadata")
    if isinstance(meta, dict):
        if "requester_metadata" in meta:
            meta["requester_metadata"] = {}  # cabeçalhos e metadata do cliente, copiados pelo LiteLLM
        meta.pop("spend_logs_metadata", None)  # o cabeçalho x-litellm-spend-logs-metadata, já interpretado
    cab = (data.get("proxy_server_request") or {}).get("headers")
    if isinstance(cab, dict):
        data["proxy_server_request"]["headers"] = {k: v for k, v in cab.items()
                                                   if str(k).lower() == "x-sensibilidade" and v in ROTULOS}


def _barrar_cabecalhos_de_controle(pedido: dict) -> None:
    nomes = sorted({str(k).lower() for k in (pedido.get("headers") or {})
                    if str(k).lower().startswith(PREFIXOS_DE_CONTROLE)})
    if nomes:
        _recusar(f"cabeçalho de controle não permitido: {', '.join(nomes)}.")


def _rotulo(pedido: dict) -> str:
    cabecalhos = {str(k).lower(): v for k, v in (pedido.get("headers") or {}).items()}
    rotulo = str(cabecalhos.get("x-sensibilidade", ROTULO_PADRAO)).strip().lower()
    if rotulo not in ROTULOS:
        _recusar(f"x-sensibilidade inválido; use {' ou '.join(sorted(ROTULOS))}.")
    return rotulo


def _cadeia(router, nome: str) -> list[str]:
    """O nome pedido e todos os nomes para onde ele pode voltar (as voltas das voltas também)."""
    voltas = {}
    for regra in router.fallbacks or []:
        for origem, destinos in regra.items():
            voltas.setdefault(origem, []).extend(destinos)
    vistos, fila = [], [nome]
    while fila:
        atual = fila.pop(0)
        if atual not in vistos:
            vistos.append(atual)
            fila.extend(voltas.get(atual, []))
    return vistos


def _destinos_fora_do_notebook(router, nome: str) -> list[str]:
    fora = []
    for grupo in _cadeia(router, nome):
        for maquina in router.get_model_list(model_name=grupo) or []:
            params = maquina.get("litellm_params") or {}
            modelo = str(params.get("model", ""))
            base = str(params.get("api_base") or "").rstrip("/")
            no_notebook = modelo.startswith(("ollama/", "ollama_chat/")) and base in DESTINOS_PARA_SENSIVEL
            if not no_notebook:
                fora.append(f"{grupo} ({modelo.split('/')[0]})")  # nome e provedor, sem endereço
    return fora


class _GuardaRotas:
    """Fica na frente de TODO o servidor (fora de qualquer middleware do LiteLLM), porque parte
    das rotas não está no roteador: algumas são montadas sob demanda. Só passa caminho de
    ROTAS_PERMITIDAS; o resto é 404 antes de chegar ao LiteLLM. Na contagem de tokens, recusa
    `call_endpoint`, que mandaria o texto ao provedor sem passar pela regra `sensivel`."""

    def __init__(self, seguinte):
        self.seguinte = seguinte

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http":
            caminho = scope.get("path", "")
            if caminho not in ROTAS_PERMITIDAS:
                return await _responder(send, 404, "rota fechada no gateway.")
            if caminho == "/utils/token_counter":
                from urllib.parse import parse_qs
                qs = (scope.get("query_string") or b"").decode("utf-8", errors="replace")
                consulta = parse_qs(qs, keep_blank_values=True)
                if "call_endpoint" in {k.lower() for k in consulta}:
                    return await _responder(send, 400, "contar tokens no provedor não é permitido "
                                                        "(manda o texto para fora); use a estimativa local.")
            if caminho in ROTAS_DE_CHAT and scope.get("method") == "POST":
                # O LiteLLM recusa por conta própria um pedido de forma errada (ex.: `model` que não é
                # texto) antes do porteiro rodar, e o callback de falha põe a pergunta no painel.
                # Aqui o formato é conferido antes, e o corpo é entregue de novo ao LiteLLM.
                mensagens, corpo = [], bytearray()
                while True:
                    m = await receive()
                    pedaco = m.get("body", b"")
                    if len(corpo) + len(pedaco) > MAX_CORPO:
                        return await _responder(send, 413, f"corpo acima do limite ({MAX_CORPO} bytes).")
                    mensagens.append(m)
                    corpo.extend(pedaco)
                    if m.get("type") != "http.request" or not m.get("more_body"):
                        break
                try:
                    pedido = json.loads(corpo)
                    forma_ok = isinstance(pedido, dict) and isinstance(pedido.get("model"), str) \
                        and isinstance(pedido.get("messages"), list)
                except ValueError:
                    forma_ok = False
                if not forma_ok:
                    return await _responder(send, 400, "o corpo precisa ser um JSON com `model` (texto) "
                                                        "e `messages` (lista).")
                fila = iter(mensagens)

                async def receive(fila=fila, original=receive):  # noqa: F811 - entrega o corpo já lido
                    return next(fila, None) or await original()
        elif scope.get("type") == "websocket":
            return  # nenhuma rota de websocket é usada: a conexão não é aceita
        await self.seguinte(scope, receive, send)


async def _responder(send, status: int, motivo: str) -> None:
    corpo = json.dumps({"error": f"Porteiro do pedido: {motivo}"}).encode()
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json")]})
    await send({"type": "http.response.body", "body": corpo})


def _fechar_rotas() -> None:
    """Põe o _GuardaRotas na frente da pilha inteira do servidor."""
    from litellm.proxy.proxy_server import app
    pilha = app.middleware_stack or app.build_middleware_stack()
    if not isinstance(pilha, _GuardaRotas):
        app.middleware_stack = _GuardaRotas(pilha)


porteiro = PorteiroPedido()
_fechar_rotas()
print("Porteiro do pedido: só estas rotas ficam no ar:", ", ".join(sorted(ROTAS_PERMITIDAS)), flush=True)
