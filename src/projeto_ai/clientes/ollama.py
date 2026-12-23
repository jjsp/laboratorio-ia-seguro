"""Cliente mínimo da API do Ollama, só com a biblioteca padrão.

De propósito sem SDK: a ideia é ver o pedido e a resposta "crus",
que é exatamente o que qualquer SDK faz por baixo.
"""

import json
import urllib.error
import urllib.request

from projeto_ai.base.config import motor as endereco_do_motor
from projeto_ai.base.config import ollama_url


def _post(caminho: str, corpo: dict, timeout: int = 600, motor: str = "notebook") -> dict:
    url, cabecalhos = endereco_do_motor(motor)
    req = urllib.request.Request(
        url + caminho,
        data=json.dumps(corpo).encode(),
        headers={"Content-Type": "application/json", **cabecalhos},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise SystemExit(f"O motor '{motor}' recusou a chave (401). Confira OLLAMA_PC_KEY.") from None
        raise
    except urllib.error.URLError as e:
        raise SystemExit(f"O motor '{motor}' não respondeu ({e.reason}). "
                         "PC desligado ou proxy fechado? Rode no notebook.") from None


def capacidades(modelo: str, motor: str = "notebook") -> list[str]:
    """O que o modelo sabe fazer (ex.: 'completion', 'tools', 'thinking')."""
    return _post("/api/show", {"model": modelo}, motor=motor).get("capabilities", [])


def conversar(modelo: str, pergunta: str, temperatura: float = 0.0, pensar: bool = False,
              sistema: str | None = None, contexto: int | None = None,
              motor: str = "notebook") -> dict:
    """Uma pergunta, uma resposta, com as métricas que o Ollama devolve.

    motor: "notebook" (padrão) ou "pc" (ADR-005: só dado público).

    Tempos do Ollama vêm em nanossegundos. Tokens: pedaços de palavra que o modelo lê/escreve.
    """
    corpo = {
        "model": modelo,
        "messages": ([{"role": "system", "content": sistema}] if sistema else [])
        + [{"role": "user", "content": pergunta}],
        "stream": False,
        "options": {"temperature": temperatura},
    }
    if contexto:
        corpo["options"]["num_ctx"] = contexto  # janela de contexto, em tokens
    if "thinking" in capacidades(modelo, motor):
        corpo["think"] = pensar  # modelos "que pensam" escrevem um rascunho antes de responder

    r = _post("/api/chat", corpo, motor=motor)
    ns = 1e9
    return {
        "resposta": r["message"]["content"].strip(),
        "pensamento": (r["message"].get("thinking") or "").strip(),
        "tokens_entrada": r.get("prompt_eval_count", 0),
        "tokens_saida": r.get("eval_count", 0),
        "carga_s": r.get("load_duration", 0) / ns,  # tempo para pôr o modelo na memória
        "total_s": r.get("total_duration", 0) / ns,
        "tokens_por_s": r.get("eval_count", 0) / (r.get("eval_duration", 1) / ns),
    }


def processador(modelo: str) -> str:
    """Quanto do modelo carregado está na GPU (equivale ao `ollama ps`)."""
    with urllib.request.urlopen(ollama_url() + "/api/ps", timeout=30) as resp:
        for m in json.loads(resp.read()).get("models", []):
            if m["name"].startswith(modelo):
                total, vram = m.get("size", 0), m.get("size_vram", 0)
                return f"{vram / total:.0%} GPU ({total / 1e9:.1f} GB)" if total else "?"
    return "não carregado"


def embeddings(modelo: str, textos: list[str]) -> list[list[float]]:
    """Transforma cada texto num vetor (lista de números que representa o significado).

    Sempre no notebook: vetores só se comparam se vierem do mesmo modelo, e a base
    do RAG foi feita com o embeddinggemma de lá.
    """
    return _post("/api/embed", {"model": modelo, "input": textos})["embeddings"]


def id_do_modelo(modelo: str) -> str:
    """ID curto do modelo, como no `ollama list`: muda quando o arquivo do modelo muda."""
    with urllib.request.urlopen(ollama_url() + "/api/tags", timeout=30) as resp:
        for m in json.loads(resp.read()).get("models", []):
            if m["name"] == modelo:
                return m["digest"][:12]
    raise SystemExit(f"Modelo {modelo} não está instalado no Ollama.")
