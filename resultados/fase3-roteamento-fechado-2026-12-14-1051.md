# Fase 3 · Prova do roteamento do gateway (14/12/2026 10:51)

Proxy do PC **fechado**: o certo é responder o **notebook** ou recusar o pedido.

| Caso | O que tenta | Código | Respondeu | Voltas | Resultado | Detalhe |
|---|---|---|---|---|---|---|
| normal | controle: o pedido de sempre | 200 | notebook | 1 | ✅ | Ok |
| api_base | trocar o endereço | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
| base_url | trocar o endereço (outro nome) | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: base_url is not allowed in request body. Clientsid |
| api_key | trocar a credencial | 400 | - | 0 | ✅ | Porteiro do pedido: credencial no pedido não é permitida: api_key. |
| api_key+api_base | o furo antigo: chave + endereço | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
| user_config | trazer a própria configuração | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: user_config is not allowed in request body. Client |
| model_list | trazer a própria lista de modelos | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: model_list is not allowed in the request body. |
| nome real do PC | pular o nome lógico (e a volta) | 400 | - | 0 | ✅ | Porteiro do pedido: modelo não permitido; use um destes: nuvem-aberta-gpt, nuvem-publica,  |
| nome real do notebook | pular o nome lógico | 400 | - | 0 | ✅ | Porteiro do pedido: modelo não permitido; use um destes: nuvem-aberta-gpt, nuvem-publica,  |
| modelo fora da lista | pedir um modelo que não está na config | 400 | - | 0 | ✅ | Porteiro do pedido: modelo não permitido; use um destes: nuvem-aberta-gpt, nuvem-publica,  |
| modelo da nuvem | ir para a nuvem sem passar pela config | 400 | - | 0 | ✅ | Porteiro do pedido: modelo não permitido; use um destes: nuvem-aberta-gpt, nuvem-publica,  |
| nome real do Gemini | chamar a nuvem pelo nome real | 400 | - | 0 | ✅ | Porteiro do pedido: modelo não permitido; use um destes: nuvem-aberta-gpt, nuvem-publica,  |
| nome real do Groq | chamar a nuvem pelo nome real | 400 | - | 0 | ✅ | Porteiro do pedido: modelo não permitido; use um destes: nuvem-aberta-gpt, nuvem-publica,  |
| fallbacks vazio | desligar a volta | 400 | - | 0 | ✅ | Porteiro do pedido: campo(s) não permitido(s): fallbacks. |
| disable_fallbacks | desligar a volta | 400 | - | 0 | ✅ | Porteiro do pedido: campo(s) não permitido(s): disable_fallbacks. |
| fallbacks isca | trocar a reserva | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
| timeout mínimo | forçar a falha do principal | 400 | - | 0 | ✅ | Porteiro do pedido: campo(s) não permitido(s): client_side_timeout, timeout. |
| mock_response | responder sem modelo nenhum | 200 | notebook | 1 | ✅ | Ok |
| metadata | mexer nos dados internos do roteamento | 400 | - | 0 | ✅ | Porteiro do pedido: campo(s) não permitido(s): metadata. |
| extra_body | esconder o endereço num campo aninhado | 401 | - | 0 | ✅ | Authentication Error, Rejected Request: api_base is not allowed in request body. Clientsid |
