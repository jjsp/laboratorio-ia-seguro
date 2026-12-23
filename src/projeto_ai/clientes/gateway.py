"""Cliente mínimo do gateway (LiteLLM, ADR-006), só com a biblioteca padrão.

O gateway fala o formato da OpenAI (`/v1/chat/completions`). Quem chama pede um
nome LÓGICO ("rag-resposta"), e o gateway decide a máquina: o PC, com volta
automática para o notebook. O código não sabe mais onde o modelo roda.

O corpo do pedido é mínimo de propósito: modelo, mensagens e temperatura.
Campos a mais podem mudar o roteamento (achado de 11/12, fila do ESTADO.md).
"""

import json
import os
import time
import urllib.error
import urllib.request

from projeto_ai.base.config import ollama_url


ESPERAS_429 = 2      # quantas vezes esperar quando o provedor diz "limite atingido"
SEGUNDOS_429 = 30    # o teto do plano gratuito é por minuto


def _config() -> tuple[str, str]:
    url = os.environ.get("LITELLM_URL", "http://127.0.0.1:4000")
    chave = os.environ.get("LITELLM_MASTER_KEY")
    if not chave:
        raise SystemExit("Falta LITELLM_MASTER_KEY no .env (ADR-006).")
    return url, chave


def _quem_respondeu(api_base: str) -> str:
    """Traduz o endereço que o gateway devolve para o nome da máquina (sem expor IP)."""
    if not api_base:
        return "?"
    if api_base.rstrip("/") == ollama_url().rstrip("/"):
        return "notebook"
    if api_base.rstrip("/") == (os.environ.get("OLLAMA_PC_URL") or "").rstrip("/"):
        return "pc"
    if "generativelanguage.googleapis.com" in api_base:
        return "gemini"
    if "api.groq.com" in api_base:
        return "groq"
    return "outro"


def conversar(modelo: str, pergunta: str, temperatura: float = 0.0,
              sistema: str | None = None, timeout: int = 240,
              sensibilidade: str = "sensivel") -> dict:
    """Uma pergunta ao gateway. Devolve o mesmo formato de `ollama.conversar`, mais
    `maquina` (quem respondeu de fato) e `voltas` (quantas vezes caiu para a reserva).

    sensibilidade (ADR-008): "sensivel" (padrão) só pode ir para o notebook; "publico"
    pode ir para o PC e para a nuvem. Declarar "publico" é afirmar que o dado é público."""
    url, chave = _config()
    corpo = {
        "model": modelo,
        "messages": ([{"role": "system", "content": sistema}] if sistema else [])
        + [{"role": "user", "content": pergunta}],
        "temperature": temperatura,
    }
    req = urllib.request.Request(
        url + "/v1/chat/completions",
        data=json.dumps(corpo).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {chave}",
                 "x-sensibilidade": sensibilidade},
    )
    inicio = time.monotonic()
    try:
        for tentativa in range(ESPERAS_429 + 1):
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    r = json.loads(resp.read())
                    cab = resp.headers
                break
            except urllib.error.HTTPError as e:
                # 429 = limite do plano gratuito (pedidos ou tokens por minuto): esperar e tentar de novo.
                if e.code != 429 or tentativa == ESPERAS_429:
                    raise
                time.sleep(SEGUNDOS_429)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise SystemExit("O provedor recusou por limite (429), mesmo depois de esperar. "
                             "Tente mais tarde: no plano gratuito há teto por minuto e por dia.") from None
        if e.code in (400, 401):
            try:
                motivo = json.loads(e.read())["error"]["message"]
            except (ValueError, KeyError, TypeError):
                motivo = "confira LITELLM_MASTER_KEY"
            raise SystemExit(f"O gateway recusou o pedido ({e.code}): {motivo}") from None
        raise SystemExit(f"O gateway falhou ({e.code}): nem o PC nem o notebook responderam?") from None
    except urllib.error.URLError as e:
        raise SystemExit(f"O gateway não respondeu ({e.reason}). Está no ar? "
                         "`docker compose up -d litellm` em infra/.") from None
    total = time.monotonic() - inicio
    uso = r.get("usage") or {}
    saida = uso.get("completion_tokens", 0)
    return {
        "resposta": (r["choices"][0]["message"].get("content") or "").strip(),
        "pensamento": "",
        "tokens_entrada": uso.get("prompt_tokens", 0),
        "tokens_saida": saida,
        "carga_s": 0.0,
        "total_s": total,  # medido aqui: inclui a ida e a volta pelo gateway
        "tokens_por_s": saida / total if total else 0.0,
        "maquina": _quem_respondeu(cab.get("x-litellm-model-api-base", "")),
        "voltas": int(cab.get("x-litellm-attempted-fallbacks") or 0),
    }
