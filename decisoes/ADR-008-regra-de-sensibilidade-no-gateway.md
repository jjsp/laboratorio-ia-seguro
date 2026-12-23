# ADR-008: a regra de sensibilidade fica no gateway e olha o destino de fato

- **Data:** 2026-12-14
- **Status:** aceita (Juan, 14/12/2026). Provada por `scripts/testar_sensivel.py` (6/6), escrito pelo Claude por decisão do Juan
- **Fase:** 3, passo 3. Segue a [ADR-003](ADR-003-claude-code-no-segundo-cerebro.md) (dado sensível só local), a [ADR-005](ADR-005-pc-windows-como-motor-de-modelos.md) (no PC, só dado público) e a [ADR-007](ADR-007-nuvem-sem-cartao.md) (Gemini gratuito, que pode ser lido pelo Google).

## Contexto
Com o Gemini no gateway, um programa pode mandar texto para a nuvem só trocando o nome do modelo. A regra "dado sensível nunca vai para a nuvem" existia em texto desde a Fase 0. Faltava ser um **controle**: algo que recusa, e não algo que pede. O bloco 4 já tinha mostrado que regra presa ao nome é frágil: um pedido pode chamar a máquina pelo nome real.

## Decisão
1. **O pedido declara o que carrega** no cabeçalho `x-sensibilidade`: `publico` ou `sensivel`. Qualquer outro valor é recusado.
2. **Sem o cabeçalho, conta como sensível.** É falha fechada: para ir à nuvem ou ao PC, quem chama precisa *afirmar* que o dado é público. Esquecer o rótulo trava, em vez de vazar.
3. **Pedido sensível só vai para o Ollama do notebook.** O porteiro de pedido (`infra/litellm/porteiro_pedido.py`) olha o **destino de fato**: todas as máquinas do nome pedido **e das voltas dele**. Se alguma não for o Ollama em `127.0.0.1:11434`, recusa com 400 antes do roteamento. O PC também fica de fora, porque pela ADR-005 só recebe dado público.
4. **Quem declara `publico` responde por isso.** O RAG declara, porque a base dele (`rag.FONTES`) é só de documentos públicos. O gateway não lê o conteúdo para adivinhar a sensibilidade.

## Consequências
- O `rag-resposta` (PC com volta para o notebook) **não serve** para dado sensível: a regra recusa porque o primeiro destino é o PC. Para sensível, o nome é `rag-resposta-notebook`.
- Os clientes do gateway mudam: `gateway.conversar(..., sensibilidade=)`, com `"sensivel"` como padrão. O RAG e a prova de roteamento mandam `publico`.
- **O que a regra não pega:** alguém que declara `publico` para um dado sensível. Isso é uma decisão humana, e a defesa é outra camada: o segundo cérebro não entra em nenhum fluxo que chame o gateway com `publico`. Um detector de conteúdo (CPF, caminhos do segundo cérebro (pasta privada)) fica na fila como camada extra, não como substituto do rótulo.
- **Quando houver chaves por uso** (banco do gateway), a chave usada para dado pessoal pode ser presa a nomes que só rodam no notebook. É a mesma regra, presa a quem chama e não só ao pedido.

## Prova (14/12/2026)
`scripts/testar_sensivel.py`: 6/6. Recusa pelo motivo certo (a mensagem da regra) o texto sensível inventado sem rótulo para a nuvem, rotulado para a nuvem e para `rag-resposta` (PC primeiro), e o rótulo inventado. Os dois controles passam: sensível só no notebook (respondido pelo notebook) e público na nuvem (respondido pelo Gemini). **Teste do teste:** com a regra desligada por um minuto, os 3 casos de recusa deram ❌ e o script terminou com erro; religada, 6/6.

## Achado e correção (16/12/2026, Fase 5)
Estudando a contagem de tokens, a Fase 5 achou **três rotas do LiteLLM que mandavam o texto ao Google sem passar pelo porteiro**: `/utils/token_counter?call_endpoint=true`, `/v1beta/models/{nome}:countTokens` e `/models/{nome}:countTokens`. Elas não são chamadas de modelo, então o gancho do porteiro não rodava, e a regra `sensivel` não via esse caminho. No teste, saiu só uma frase pública inventada.

**Correção:** o porteiro passou a fechar também as **rotas**, por lista do que é permitido. Uma guarda fica na frente do servidor inteiro e só deixa passar `/v1/chat/completions`, `/chat/completions`, os dois caminhos de saúde e `/utils/token_counter` sem `call_endpoint`, que dá só a estimativa local. O resto dá 404. Filtrar só o roteador não bastou, porque o LiteLLM monta algumas rotas sob demanda. Prova: `scripts/provar_teto_e_rotas.py`, 12/12; com a guarda e o teto desligados, 4/12. **Ao atualizar a imagem do LiteLLM, rodar a prova de novo:** a guarda depende de detalhes internos (`app.middleware_stack`).

**Lição:** a regra "olha o destino de fato" precisa valer para **todo caminho** que leva texto para fora, não só para a chamada de modelo. Num produto com 600 rotas, isso só se garante com uma lista curta do que fica aberto.

## Alternativas consideradas
- **Rótulo com padrão "público":** mais cômodo, mas esquecer o rótulo mandaria dado para fora. Recusada.
- **Regra pelo nome lógico** ("nuvem-publica não aceita sensível"): quebra quando aparece um nome novo ou uma volta para a nuvem. Recusada: a regra olha a máquina.
- **Detectar sensibilidade pelo conteúdo:** heurística que erra para os dois lados. Fica como camada extra, na fila.
