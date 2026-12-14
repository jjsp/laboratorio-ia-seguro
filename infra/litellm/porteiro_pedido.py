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

Carregado pela config (`litellm_settings.callbacks`), montado só para leitura.
Não registra o conteúdo do pedido: só o nome do campo recusado.
"""

from fastapi import HTTPException
from litellm.integrations.custom_logger import CustomLogger

CAMPOS_PERMITIDOS = frozenset({
    "model", "messages", "temperature", "top_p", "max_tokens", "max_completion_tokens",
    "stop", "seed", "stream", "stream_options", "n", "response_format",
})
# O LiteLLM põe a própria `metadata` no corpo antes de o porteiro ver. A do cliente
# chega separada em `requester_metadata`, onde o LiteLLM só acrescenta estes dois:
METADATA_DO_LITELLM = frozenset({"headers", "used_client_oauth_token"})

ROTULOS = frozenset({"publico", "sensivel"})
ROTULO_PADRAO = "sensivel"  # sem rótulo, trata como sensível
# Onde dado sensível pode ser processado: só o Ollama do próprio notebook (ADR-003).
DESTINOS_PARA_SENSIVEL = frozenset({"http://127.0.0.1:11434", "http://localhost:11434"})


def _recusar(motivo: str) -> None:
    raise HTTPException(status_code=400, detail={"error": f"Porteiro do pedido: {motivo}"})


class PorteiroPedido(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data: dict, call_type):
        if call_type not in ("completion", "acompletion"):
            _recusar(f"rota não permitida ({call_type}).")
        pedido = data.get("proxy_server_request") or {}
        # Credenciais (api_key e afins) saem da cópia do corpo, mas o LiteLLM anota o nome aqui.
        if pedido.get("credential_fields"):
            _recusar(f"credencial no pedido não é permitida: {', '.join(pedido['credential_fields'])}.")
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
        rotulo = _rotulo(pedido)
        if rotulo == "sensivel":
            fora = _destinos_fora_do_notebook(llm_router, corpo["model"])
            if fora:
                _recusar(f"dado sensível só vai para o notebook; '{corpo['model']}' pode ir para "
                         f"{', '.join(fora)}. Use um nome que só roda no notebook, ou, se o dado "
                         "for público, mande o cabeçalho x-sensibilidade: publico.")
        return data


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


porteiro = PorteiroPedido()
