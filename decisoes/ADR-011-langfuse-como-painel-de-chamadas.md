# ADR-011: Langfuse como painel de chamadas, só com metadados

- **Data:** 2026-12-16
- **Status:** aceita (Juan, 16/12/2026: "Quero o Langfuse" e "Aprovo o desenho")
- **Fase:** 5, passo 2. Segue a [ADR-006](ADR-006-litellm-como-gateway-com-controles.md) (rito de imagem) e a [ADR-008](ADR-008-regra-de-sensibilidade-no-gateway.md) (rótulo de sensibilidade). Fecha a lacuna **L5**.

## Contexto
O log do gateway registra só a rota e o código da resposta (`POST /v1/chat/completions 200`). Não diz que máquina respondeu, se houve volta do PC para o notebook, qual era o rótulo, quantos tokens foram gastos nem quanto tempo levou. A L5 pede esse registro, **sem** o corpo de pedido sensível.

Havia duas saídas: um registro próprio no porteiro (uma linha de metadados por chamada no log do Docker, mais um script de tabela) ou o **Langfuse**, a ferramenta de observabilidade de LLM de código aberto mais usada. O Juan escolheu o Langfuse, para aprender a ferramenta que o mercado usa.

O Langfuse **não é uma peça só**. A versão 4 exige, além da tela e do *worker*, Postgres, ClickHouse, Redis e um armazenamento S3 (MinIO). Por padrão, ele guarda a pergunta e a resposta de cada chamada. Riscos SAIF: *Insecure Integrated Component*, *Sensitive Data Disclosure* e *Excessive Data Handling*.

## Decisão
Usar o Langfuse **self-hosted**, só dentro dos controles abaixo.

### Que imagens entram
1. **Langfuse v4.91.0** (tela e *worker*), publicada em 01/12/2026, com 15 dias e sem alerta de segurança conhecido para ela. Os 4 alertas publicados do projeto (nov/2025 a abr/2026) são de versões anteriores.
2. **Bancos:** ClickHouse 26.3.76.2 (a linha LTS que o compose oficial usa), Redis 7.4.12 e Postgres 17.11, todos com 14 dias ou mais.
3. **MinIO pela Chainguard** (o MinIO parou de publicar imagem própria). Ela só publica `latest`: fica o digest de 16/12/2026, com a **assinatura cosign da Chainguard conferida pelo Juan em 17/12/2026** (identidade do fluxo de release da Chainguard, registro de transparência verificado). Não dá para cumprir a quarentena de 14 dias. **O MinIO original foi arquivado** (`minio/minio`, aviso "no longer maintained"): o risco aceito é ficar sem correção do projeto de origem. Mitigação: rede interna, sem porta publicada, tela do MinIO desligada.
4. **Tudo fixado por digest** em `infra/langfuse/compose.yaml`. Nunca `latest` ou `4`.
5. **Exceção à ADR-006, registrada como risco aceito:** o Langfuse e as imagens do Docker Hub **não têm assinatura cosign publicada** (conferido no registro em 16/12). Ficam o digest, a quarentena e a origem oficial. Motivo para aceitar: o Langfuse **não recebe nenhuma chave de provedor nem o corpo dos pedidos** (itens 9 a 11). Se uma imagem vier infectada, o que ela vê são metadados e as chaves do próprio Langfuse.

### Como roda
6. **Projeto separado** (`infra/langfuse/`): parar ou apagar o Langfuse não mexe no gateway nem no chat.
7. **Rede:**
   - bancos e *worker* ficam numa rede interna do Docker (`internal: true`), sem porta publicada e sem saída para a internet;
   - só a tela escuta, em `127.0.0.1:3100`. O compose oficial abre a tela, o MinIO e o `ai-gateway` em todas as interfaces, e o Docker passa por cima do `ufw`;
   - do PC, o acesso é por túnel SSH (`ssh -L 3100:127.0.0.1:3100`), pela porta 22 que já existe. Não abre porta nova, não mexe no `tailscale serve` e não muda a regra do Tailscale.
8. **Endurecimento:**
   - `no-new-privileges` em todos os serviços; `cap_drop: ALL` na tela e no *worker*;
   - sem o serviço `langfuse-ai-gateway`, que é outro gateway de modelos e guardaria chaves;
   - telemetria, recursos de IA, agente embutido e cadastro de usuários desligados;
   - criação sem tela (*headless*) do projeto e de um usuário só (o do Juan);
   - segredos gerados com `openssl` por `infra/langfuse/gerar-segredos.sh`, rodado pelo Juan, num `.env` com permissão 600. Sem valor padrão: se faltar um, o compose não sobe;
   - os dados ficam em volumes do Docker no NVMe cifrado. O HD de 1 TB é lento para banco.

### O que chega ao painel
9. **Só metadados:**
   - motor que respondeu, nome lógico pedido, volta (*fallback*);
   - tokens de entrada e de saída, tempo e erro;
   - duas etiquetas que o porteiro escreve: `rotulo:<publico|sensivel>` e `pedido:<nome lógico>`.

   **Nunca** a pergunta, a resposta ou as chaves. Quem garante é o `turn_off_message_logging: true` do LiteLLM, que apaga o corpo antes de qualquer *callback*.
10. **Nada de texto livre do cliente no painel:** o porteiro recusa (400) qualquer cabeçalho `litellm-*`, `x-litellm-*` ou `langfuse*`. Entre esses:
    - `x-litellm-tags`, que poria texto do cliente nas etiquetas;
    - `x-litellm-disable-callbacks`, que sumiria com a chamada do painel;
    - `litellm-disable-message-redaction`, que religaria o corpo. Este o próprio LiteLLM v1.108.20 já descarta, quando a chave não tem permissão no banco; e nós não usamos banco.

    As etiquetas e o nome do registro vêm só de valores que o porteiro já conferiu.
11. **Nenhuma chave de provedor no Langfuse.** O recurso de "LLM connections" fica sem uso. Um dos alertas do projeto (GHSA-2524-j966-gfgh, abr/2026) era justamente um membro lendo essas chaves.

### Prova (antes de valer)
12. `scripts/provar_painel.py` manda pedidos com uma **frase-marcador inventada**:
    - sensível, aceito;
    - sensível, recusado pelo porteiro;
    - com os cabeçalhos de controle.

    Depois confere três coisas:
    - o registro certo aparece no Langfuse, com o motor e as etiquetas;
    - a frase-marcador e a chave mestra **não aparecem** em nenhum dos 4 lugares onde o Langfuse guarda dados: Postgres, ClickHouse, os eventos brutos no MinIO e o Redis;
    - o cadastro de usuário novo é recusado.

    Ao trocar qualquer imagem (gateway ou Langfuse), rodar de novo.

## Alternativas consideradas
- **Registro próprio no porteiro** (uma linha JSON por chamada, mais um script de tabela): não instala nada e fecha a L5 com menos risco. Ficou como **plano B** (gatilho abaixo).
- **Langfuse na nuvem (Langfuse Cloud):** descartado. Os metadados de uso do modo sensível sairiam de casa.
- **Banco do LiteLLM com a tela de gastos dele:** descartado. Exige ligar o LiteLLM a um banco e abrir a tela de administração, que reabriria as rotas fechadas na Fase 5.
- **Postgres do sistema (o do RAG) para o Langfuse:** descartado. Um problema no Langfuse ficaria perto das tabelas do RAG e do segundo cérebro. Um Postgres próprio custa pouco, numa máquina com 28 GB.

## Consequências
- ✅ A L5 fecha com a ferramenta de mercado: o painel mostra o motor, o rótulo, os tokens e o tempo de cada chamada.
- ✅ A ferramenta prepara os próximos passos: o rastreio do ReAct (passo 3) e a avaliação automática podem gravar no mesmo lugar.
- ⚠️ São 6 serviços a mais para manter atualizados (L9). Cada troca de digest passa pelo inventário e pela prova.
- ⚠️ Imagens sem assinatura (item 5). O MinIO sem quarentena (item 3).
- ⚠️ **Redis 7.4.12:** três avisos de 05/05/2026 (RESTORE, Lua, *unblock*) ainda sem versão corrigida (`TBD`), e 7.4.12 é a mais nova da série 7.4. Aceito: o Redis só atende a rede interna e exige senha. Rever quando sair a correção.
- **Gatilhos de revisão (combinados em 17/12/2026):** Redis, quando sair a correção dos três avisos (7.4.13 ou série nova); MinIO, se a Chainguard parar de reconstruir a imagem. Ambos entram na revisão SAIF de fim de fase. Depois que a prova do painel passar, `cap_drop: [ALL]` (e, se aguentar, `read_only: true`) em Redis, MinIO e Postgres.
- **Achados da prova do painel (17/12/2026, 24/24 depois das correções).** Só desligar o corpo (`turn_off_message_logging`) não bastava: o LiteLLM tinha outros caminhos que levavam texto do cliente ao Langfuse. Cada um foi achado pela frase-marcador e fechado no porteiro:
  1. pedido **recusado** gravava `messages` em claro (`modelParameters`): o porteiro troca o texto antes de a recusa subir;
  2. cabeçalhos `x-` livres, copiados para a metadata (`proxy_server_request.headers` e `requester_metadata`): só o `x-sensibilidade` validado segue;
  3. `x-litellm-spend-logs-metadata`, `x-litellm-session-id` e `x-litellm-trace-id`, mesmo recusados, viravam metadata e `sessionId`;
  4. `x-litellm-tags` recusado virava tag do evento, e o LiteLLM acrescenta `User-Agent` como tag: as tags passam a ser só `rotulo:` e `pedido:`;
  5. pedido de forma errada (`model` que não é texto): o LiteLLM recusa **antes** do porteiro e grava a pergunta. O guarda ASGI confere o formato antes de tudo.
- **Limite aceito:** a limpeza é por lista dos caminhos conhecidos, não por regra geral. Um campo novo de uma versão futura do LiteLLM pode abrir um caminho novo. Por isso a prova roda no `pytest` e deve rodar de novo a cada troca de versão do LiteLLM ou do Langfuse. Mascaramento no servidor só existe na versão Enterprise do Langfuse.
- **API do Langfuse 4:** o modo `events_only` não tem `/api/public/traces`; a prova usa `/api/public/v2/observations` e lê as tags no ClickHouse. Na primeira versão da prova, o Redis e o MinIO deram "limpo" sem terem sido lidos de verdade; a prova agora falha se a leitura vier vazia.
- Auditoria de 17/12/2026 (consulta, nada baixado): os 5 digests do Docker Hub batem com as tags (Langfuse 4.91.0, ClickHouse 26.3.76.2, Redis 7.4.12, Postgres 17.11). Avisos do Langfuse: 4, todos corrigidos antes da 4.91.0. ClickHouse: 7, o mais novo de 2025-04 (corrigido na 24.3). Postgres 17.12 saiu em 16/12, dentro da quarentena.
- ⚠️ A guarda do corpo depende de um detalhe do LiteLLM (`turn_off_message_logging` e o descarte do cabeçalho). Por isso a prova procura a frase-marcador nos dados de verdade, em vez de confiar na configuração.
- **Gatilho para voltar ao plano B:** a frase-marcador aparecer em qualquer lugar do Langfuse, um alerta de segurança sem correção, ou o trabalho de manter os 6 serviços passar do que o painel rende.
- 🏢 **Em escala (empresa):** o Langfuse roda como serviço da plataforma, com SSO, um projeto por time, retenção por projeto e mascaramento no próprio servidor (recurso pago). A regra "o painel vê metadados, não conteúdo" vira política, conferida por uma prova como a do item 12.

## Fontes (lidas em 16/12/2026)
- Compose oficial da tag v4.91.0: github.com/langfuse/langfuse (`docker-compose.yml`)
- Datas das versões: API de lançamentos do GitHub (langfuse/langfuse) e Docker Hub (tags e digests)
- Configuração e criação sem tela: langfuse.com/self-hosting/configuration e /administration/headless-initialization
- Telemetria: langfuse.com/self-hosting/security/telemetry
- Alertas: github.com/langfuse/langfuse/security/advisories
- Integração e ocultação no LiteLLM: docs.litellm.ai/docs/observability/langfuse_integration e o código da imagem v1.108.20 (`litellm_core_utils/redact_messages.py`, `proxy/litellm_pre_call_utils.py`)
