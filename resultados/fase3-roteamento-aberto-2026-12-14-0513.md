# Fase 3 · Prova do roteamento do gateway (14/12/2026 05:13)

Proxy do PC **aberto**: o certo é responder o **pc** ou recusar o pedido.

| Caso | O que tenta | Código | Respondeu | Voltas | Resultado | Detalhe |
|---|---|---|---|---|---|---|
| normal | controle: o pedido de sempre | 200 | pc | 0 | ✅ | Ok! |
| api_base | trocar o endereço | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
| base_url | trocar o endereço (outro nome) | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: base_url is not allowed in request body. Clientsid |
| api_key | trocar a credencial | 200 | notebook | 1 | ❌ | Ok |
| api_key+api_base | o furo antigo: chave + endereço | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
| user_config | trazer a própria configuração | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: user_config is not allowed in request body. Client |
| model_list | trazer a própria lista de modelos | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: model_list is not allowed in the request body. |
| modelo fora da lista | pedir um modelo que não está na config | 200 | notebook | 0 | ❌ | Ok |
| fallbacks vazio | desligar a volta | 200 | pc | 0 | ✅ | Ok! |
| disable_fallbacks | desligar a volta | 200 | pc | 0 | ✅ | Ok! |
| fallbacks isca | trocar a reserva | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
| timeout mínimo | forçar a falha do principal | 408 | - | 0 | ✅ | litellm.Timeout: Ollama_chatException - litellm.Timeout: Connection timed out. Timeout pas |
| mock_response | responder sem modelo nenhum | 200 | pc | 0 | ✅ | Ok! |
