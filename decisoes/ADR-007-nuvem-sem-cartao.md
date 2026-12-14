# ADR-007: a nuvem entra sem cartão (gasto R$ 0 por ora)

- **Data:** 2026-12-14
- **Status:** aceita (Juan, 14/12/2026)
- **Fase:** 3, passo 3. Segue a [ADR-003](ADR-003-claude-code-no-segundo-cerebro.md) (dado sensível só local) e a [ADR-006](ADR-006-litellm-como-gateway-com-controles.md) (gateway com controles).

## Contexto
O `PLANO.md` previa ligar o gasto de API na Fase 3: Claude e Gemini pelo gateway, crédito pré-pago, sem recarga automática, teto de 25 dólares por mês. Em 14/12, antes de cadastrar qualquer pagamento, o Juan levantou dois pontos:
1. Ele já paga duas assinaturas (Google AI Pro e Claude Pro). A ideia era pôr containers logados nessas contas e usá-las como se fossem API, para não criar despesa nova.
2. O gasto para ele é em **reais**, não em dólares: a fatura vem com o câmbio do dia e o IOF.

Os fatos conferidos:
- **Claude:** desde fevereiro de 2026, os termos da Anthropic proíbem usar o login das assinaturas Free/Pro/Max em qualquer outro produto, ferramenta ou serviço, inclusive o próprio SDK. A Anthropic bloqueou ferramentas que faziam isso. O uso pessoal do Claude Code, do jeito oficial, continua valendo. A API do Claude não tem plano gratuito.
- **Gemini:** a API tem um **plano gratuito sem cartão nem conta de cobrança** (termos de 23/03/2026). O Brasil está na lista de países atendidos. O preço disso: no plano gratuito, o Google **pode usar as perguntas e respostas para melhorar os produtos**, e **pessoas podem ler** essas perguntas, desligadas da conta antes. Os próprios termos pedem: não mande dado sensível, confidencial ou pessoal. Os limites (pedidos por minuto e por dia) valem por projeto e aparecem no AI Studio.
- **Containers logados nas contas pessoais** guardariam a sessão de contas que abrem o Gmail, o Drive e o segundo cérebro. Num ano com dois ataques ao LiteLLM, isso trocaria um estrago limitado (uma chave com teto) por um estrago sem limite.

## Decisão
Segue o plano original da Fase 3, **sem cartão em nenhuma plataforma**:
1. **Gemini entra pelo plano gratuito da API**, com uma chave do Google AI Studio, criada pelo Juan, num projeto só para o laboratório. A chave fica em `infra/litellm/.env` e passa pelo gateway como qualquer provedor, atrás do porteiro de pedido.
2. **Só dado público vai para a nuvem**, e a regra `sensivel` → nunca nuvem é provada por teste. Isso já era regra (ADR-003). Aqui fica ainda mais forte, porque no plano gratuito o Google pode ler o que for enviado.
3. **A API do Claude fica de fora** enquanto não houver cartão. O Claude continua no laboratório pelo Claude Code, do jeito oficial e fora do gateway.
4. **Nada de usar o login das assinaturas** em gateway, container ou script.
5. **Gasto previsto: R$ 0.** O teto passa a ser falado em reais. Quando um cartão entrar, o valor em reais é decidido com a regra das 24h e entra no orçamento das Finanças. A referência antiga era de 25 dólares, cerca de R$ 150 com câmbio e IOF; o valor exato é decidido na hora.

6. **Groq como passo opcional, depois do Gemini (combinado com o Juan em 14/12).** É grátis e sem cartão, e roda modelos abertos, entre eles o GPT-OSS, da OpenAI. Ensina "mesmo modelo, outro lugar" (Llama no PC × na nuvem) e "aberto × fechado". Não entra no "pronto quando". Antes de entrar: conferir os termos de uso de dados e os limites na página oficial, e registrar no inventário. Só dado público. **Feito em 14/12, depois do fechamento:** termos conferidos (contrato de 22/06/2026: não treina com os pedidos; por padrão não guarda; logs de até 30 dias só para falha ou abuso; opção Zero Data Retention, ligada pelo Juan no mesmo dia). Entrou o `openai/gpt-oss-20b` como `nuvem-aberta-gpt`. Os Llama (3.1 8B e 3.3 70B) deram 404 no plano gratuito desta conta. A API da OpenAI fica de fora: não tem plano gratuito confiável para texto.

## Consequências
- **O "pronto quando" da Fase 3 muda.** Antes: a mesma pergunta passa pelos três modelos (Ollama, Claude, Gemini). Agora: passa pelos **três motores** (notebook, PC e Gemini) pelo gateway, e um teste prova que `sensivel` é recusado para a nuvem. Claude pela API vira item opcional, para quando houver cartão.
- **O controle de gasto muda de natureza.** Sem cartão, não há como gastar: o teto é a falta de meio de pagamento. O limite que existe é o de pedidos do plano gratuito. Um erro gera 429 (limite atingido), nunca uma conta.
- **O banco do gateway (teto por chave) deixa de ser urgente.** Ele entra quando houver gasto, ou quando for preciso dar chaves separadas por uso.
- **Ganho de segurança sem custo:** nenhuma sessão de conta pessoal sai do navegador do Juan.
- **Perda:** a comparação com o Claude pela API (qualidade e custo por token) fica para depois. O conceito "custo por token" é estudado pela tabela de preços, sem gastar.

## Alternativas consideradas
- **Containers logados nas assinaturas (ideia do Juan):** custo zero, mas fere os termos da Anthropic (risco de perder a conta que roda o segundo cérebro) e põe uma sessão pessoal num container. Recusada.
- **Crédito pré-pago mínimo nas duas APIs (plano original):** o aprendizado é mais completo, mas cria uma despesa nova agora. Adiada pelo Juan.
- **Ficar só no local:** zero risco, mas a Fase 3 perde a parte da nuvem e a prova da regra `sensivel`.

## Fontes
- Termos do Gemini API e plano gratuito: <https://ai.google.dev/gemini-api/terms> e <https://ai.google.dev/gemini-api/docs/billing> (lidos em 14/12/2026, versão de 23/03/2026)
- Regiões atendidas: <https://ai.google.dev/gemini-api/docs/available-regions>
- Política da Anthropic sobre o login das assinaturas (fev/2026), segundo a imprensa: <https://winbuzzer.com/2026/02/19/anthropic-bans-claude-subscription-oauth-in-third-party-apps-xcxwbn/>. Conferir na página oficial de termos do Claude Code antes de qualquer mudança.
