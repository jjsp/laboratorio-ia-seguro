# SAIF: a referência de segurança do projeto

> Adotado em 01/12/2026 ([ADR-002](../decisoes/ADR-002-saif-como-referencia-de-seguranca.md)). Vale para **todo o `projeto-ai`**: o que já existe e o que vier.
> Fontes: [safety.google/safety/saif](https://safety.google/safety/saif/) e [saif.google](https://saif.google/) (mapa de riscos, controles e autoavaliações), lidos em 01/12/2026. O próprio Google chama o SAIF de "framework conceitual", e não de uma descrição da implementação interna dele.

## O que é, em uma frase
O **SAIF** (*Secure AI Framework*) do Google organiza a segurança de sistemas de IA em **6 princípios**, um **mapa de 4 camadas**, **15 riscos** e **controles** que mitigam cada risco.

## Qual é o nosso papel
O SAIF separa quem **cria** modelos (treina) de quem **consome** modelos (usa modelos prontos para montar aplicações).
- **Nós somos consumidores de modelo.** Usamos modelos prontos (Ollama, Claude, Gemini) e construímos em volta deles: RAG, gateway, agentes.
- Viraríamos **criadores** só se fizéssemos fine-tuning, que está fora do plano ([aula 04](../laboratorio/aula-04-melhorar-o-retorno.md)). Nesse caso, os riscos de dados de treino passam a valer.

---

## 1. Os 6 princípios, traduzidos para o nosso tamanho

O SAIF diz que os princípios não têm uma ordem cronológica: todos valem ao mesmo tempo.

| # | Princípio (SAIF) | O que significa aqui | Como já aplicamos / vamos aplicar |
|---|---|---|---|
| 1 | Estender bases fortes de segurança ao ecossistema de IA | O básico de segurança vale também para a IA: rede fechada, segredos fora do código, permissão mínima. Ataques antigos ganham versão de IA (SQL injection → prompt injection) | Fase 0: só `127.0.0.1` + Tailscale, `.env`, digest, usuário de banco sem superpoderes |
| 2 | Levar a IA para o mapa de detecção e resposta | Registrar o que entra e o que sai dos modelos, para perceber abuso ou erro | Fase 3: log de cada chamada no gateway. Fase 5: painel. Log de dado sensível fica só local |
| 3 | Automatizar defesas | Usar automação (e a própria IA) para defender na velocidade dos ataques | Testes automáticos de segurança junto com as evals (Fases 2–5) |
| 4 | Harmonizar controles na plataforma | Um controle central vale para todos, em vez de cada script se proteger sozinho | `get_connection()` hoje. Gateway na Fase 3: uma porta só, com regra de sensibilidade e teto |
| 5 | Adaptar controles com ciclos rápidos de feedback | Testar sempre, aprender com falhas, atacar o próprio sistema (*red team*) | Perguntas-armadilha nas evals. Casos de prompt injection a partir da Fase 2 |
| 6 | Contextualizar o risco no processo inteiro | Avaliar o risco de ponta a ponta: de onde vem o dado, para onde vai, o que o sistema pode fazer | Classificação público/sensível antes de ingerir. Revisão SAIF ao fechar cada fase |

## 2. O mapa: 4 camadas

| Camada | Componentes no SAIF | No nosso projeto |
|---|---|---|
| **Dados** | Fontes, filtragem e processamento, dados de treino | Documentos do RAG, segundo cérebro (sensível), notas de curso (público) |
| **Infraestrutura** | Código e frameworks, treino/ajuste/avaliação, armazenamento de dados e modelos, *serving* (servir o modelo) | Ollama, PostgreSQL + pgvector, Docker, scripts de avaliação |
| **Modelo** | O modelo, tratamento da entrada, tratamento da saída | llama3.2, qwen3, qwen2.5-coder; Claude e Gemini (Fase 3) |
| **Aplicação** | Aplicação, agente (uso de ferramentas) | Open WebUI, Continue, scripts, gateway, servidor MCP (Fase 4) |

## 3. Os 15 riscos e onde eles nos atingem

**Fase 3 (11/12 a 14/12/2026, concluída; revisão em `diario/fase-3-gateway.md`)** tocou 6 riscos, marcados com **Fase 3** na tabela: Sensitive Data Disclosure, Excessive Data Handling, Insecure Integrated Component, Model Deployment Tampering, Denial of ML Service e Model Source Tampering.

**Fase 4 (14/12 a 16/12/2026, concluída; revisão em `diario/fase-4-agentes-mcp.md`)** tocou 6 riscos, marcados com **Fase 4**: Prompt Injection, Rogue Actions, Sensitive Data Disclosure, Insecure Integrated Component, Model Source Tampering e Excessive Data Handling. Os controles combinados com o Juan estão na aula 10, seção 1: o servidor MCP com uma ferramenta só (`buscar`, só leitura), em stdio, com um usuário de banco só dele (`SELECT` apenas na tabela pública), a biblioteca oficial fixada e com quarentena, e o log local de cada chamada, com a pergunta. Depois vieram o detector de ordens, o *hook* e a retenção do trecho "forte" (aula 10, seções 4–6), e o segundo cérebro só local, com o PC pela ADR-010.

**Fase 5 (16/12 a 21/12/2026, concluída; revisão em `diario/fase-5-operar-escala.md`)** toca 5 riscos, marcados com **Fase 5** na tabela, cada um com o controle que a fase vai construir:
- **Sensitive Data Disclosure:** **achado de 16/12, corrigido:** três rotas de contagem de tokens do LiteLLM mandavam texto ao Google sem passar pelo porteiro; agora só 5 rotas ficam no ar (ADR-008). Além disso, o painel de chamadas, o rastreio do ReAct e o backup não podem juntar o conteúdo de pedidos sensíveis. Painel e rastreio guardam só metadados (motor, rótulo `x-sensibilidade`, tempo, tokens). **Painel feito em 17/12:** a prova com a frase-marcador achou e fechou 5 caminhos que levavam texto do cliente ao Langfuse (`provar_painel.py` 24/24, ADR-011). O backup leva a tabela `cerebro_pedacos` e, por isso, é tratado como dado sensível: fica só local.
- **Excessive Data Handling:** os dois logs que guardam a pergunta (o do MCP e o da função do segundo cérebro) ganham retenção; o painel registra o mínimo. Containers endurecidos em 21/12 (sem capacidades extras; aula 11 seção 8). O backup diário (21/12) leva dados pessoais só cifrados, no HD da própria máquina, e deixa de fora os logs com pergunta.
- **Denial of ML Service:** teto de `max_tokens` no gateway, com prova. **Feito em 16/12** (1024; `provar_teto_e_rotas.py` 12/12).
- **Model Source Tampering:** dependência nova só com versão fixada, quarentena de 14 dias e instalação pelo Juan. Já aplicado ao `pytest` 9.2.0 (bloco 0a); vale para o Langfuse, se ele entrar.
- **Insecure Integrated Component:** **feito em 17/12** para o Langfuse, pelo rito da ADR-006: 6 imagens por digest (5 conferidas contra o Docker Hub, MinIO com assinatura cosign), `127.0.0.1`, bancos em rede interna. Riscos aceitos na ADR-011: MinIO arquivado e Redis 7.4.12 com avisos sem correção, com gatilhos de revisão.

O agente nosso (`agente/`, passo 3, 21/12) acrescenta *Prompt Injection* e *Rogue Actions*: só leitura, lista de permitidos, limite de 5 voltas e conteúdo marcado como dado.

**Fase 6 (começou em 22/12/2026)** toca 6 riscos, cada um com o controle que a fase vai construir:
- **Prompt Injection:** o que um agente lê ou devolve é dado, nunca instrução, também entre agentes; um caso de ataque entra nas provas.
- **Rogue Actions:** ferramentas só de leitura, lista de permitidos e limite de voltas; ação que altera algo pede a aprovação do Juan.
- **Insecure Model Output:** a saída de um passo é conferida em código antes de virar entrada do seguinte; nada dela é executado. **Única exceção (aprovada pelo Juan em 22/12/2026): o experimento do *code mode*.** O código gerado é validado em código (lista de comandos permitidos), aparece no painel, roda só com a aprovação do Juan, em processo sem rede e só com as funções de leitura; cada execução é registrada.
- **Sensitive Data Disclosure:** dado pessoal só em modelo local; nuvem gratuita só com dado público; o rastro guarda só metadados.
- **Denial of ML Service:** teto de chamadas por execução (encadeamento e paralelo multiplicam os pedidos).
- **Insecure Integrated Component:** só se entrar o framework (LangGraph ou ADK): versão fixada, quarentena e instalação pelo Juan. **Também o sandbox do *code mode* (22/12/2026):** processo local, sem rede, com permissão mínima; entra no `inventario.md` quando for construído.

Legenda: 🟢 controlado hoje · 🟡 parcial ou planejado · ⚪ não se aplica agora · **C** = criador · **U** = consumidor (quem pode mitigar, segundo o SAIF).

| Risco (nome no SAIF) | Quem mitiga | O que é | Para nós | Controle nosso |
|---|---|---|---|---|
| Data Poisoning | C | Dados de treino ou armazenados alterados para estragar o modelo | 🟢 Na versão RAG: um documento "envenenado" na base | Desde a Fase 2: só os arquivos de `rag.FONTES` entram (o código recusa outros), e cada pedaço guarda arquivo, seção, hash, commit e modelo |
| Unauthorized Training Data | C | Treinar com dado sem autorização | ⚪ Não treinamos | Se um dia houver fine-tuning: nunca com dado sensível |
| Model Source Tampering | C | Código, dependências ou pesos do modelo adulterados | 🟡 Baixamos modelos e bibliotecas de terceiros · **Fase 3:** imagem do LiteLLM e modelos do PC · **Fase 4:** a biblioteca MCP vem do PyPI (versão fixada, quarentena de 14 dias, instalada pelo Juan) · **Fase 5:** `pytest` (feito) e, talvez, o Langfuse | `uv.lock`, digest das imagens, inventário com o ID de cada modelo (inclusive os do PC). LiteLLM (ADR-006): só a imagem oficial por digest, quarentena de 14 dias, assinatura cosign conferida, nunca o PyPI |
| Excessive Data Handling | C | Coletar ou guardar dado do usuário além do necessário | 🟡 Logs e histórico de conversas podem acumular dado sensível · **Fase 3** · **Fase 4:** o log do MCP guarda a pergunta inteira (só local, retenção por tamanho) · **Fase 5:** retenção dos logs com pergunta; painel só com metadados | Logs só locais; log de cada chamada no gateway (L5) com retenção definida na Fase 3; o log do proxy do PC não guarda o corpo da pergunta (ADR-005) |
| Model Exfiltration | C, U | Roubo do modelo ou dos pesos | ⚪ Modelos públicos | — |
| Model Deployment Tampering | C, U | Mexer na infraestrutura que serve o modelo | 🟢 · **Fase 3:** o PC Windows vira uma 2ª máquina servindo modelos | Só `127.0.0.1` + Tailscale; infra como código; script de sudo revisado. PC: três travas (regra do Tailscale, Firewall do Windows, proxy com chave), ADR-005 |
| Denial of ML Service | U | Sobrecarregar o modelo com pedidos pesados | 🟢 Baixo · **Fase 3:** a conta de API pode estourar · **Fase 5:** teto de `max_tokens` no gateway (feito 16/12: 1024, prova 12/12) | Teto de saída de 1024 tokens no gateway (Fase 5, `provar_teto_e_rotas.py`); acesso só pela rede privada; 1 modelo por vez; sem cartão em nenhuma plataforma (ADR-007): não há como gastar, e o limite do plano gratuito do Gemini dá 429, não conta |
| Model Reverse Engineering | U | Clonar o modelo a partir de perguntas e respostas | ⚪ | — |
| Insecure Integrated Component | U | Plugin ou integração vulnerável que dá acesso ao modelo ou injeta conteúdo | 🟡 Extensões do VS Code, Open WebUI, futuros servidores MCP · **Fase 3:** LiteLLM, Caddy e Ollama no PC · **Fase 4:** o nosso servidor MCP, ligado ao Claude Code e ao Antigravity (stdio, sem porta) · **Fase 5:** o Langfuse, se entrar | Inventário de integrações; versões fixadas; revisar antes de instalar (ver lacunas). LiteLLM por digest e em `127.0.0.1`. **Porteiro de pedido** (14/12): só nomes lógicos, campos conhecidos e nenhuma credencial no pedido; provado campo a campo (`provar_roteamento_gateway.py`, 18/18) · **Fase 5:** Langfuse local (ADR-011), rede interna, só metadados, prova 24/24 |
| Prompt Injection | C, U | Instruções escondidas no prompt ou nos dados mudam o comportamento | 🟡 RAG (Fase 2): controlado · **Fase 4:** um trecho do RAG chega a um agente com "mãos"; os trechos voltam marcados como dado, e uma prova ataca com um documento com "ordens" | Documento é **dado, nunca instrução**: regras na instrução de sistema, trechos entre etiquetas `<trecho>`, citações conferidas, 2 perguntas de injeção na prova (`scripts/avaliar_respostas_fase2.py`). O modelo de 3B não obedeceu, mas por excesso de cautela. **Fase 4:** detector de ordens no MCP, *hook* que mostra o alerta na tela e retenção do trecho "forte" (`provar_mcp.py` 17/17); os dois agentes não obedeceram à armadilha |
| Model Evasion | C, U | Entrada manipulada faz o modelo errar | ⚪ Baixo no nosso uso | Coberto pelas evals |
| Sensitive Data Disclosure | C, U | Dado privado revelado pelo modelo ou agente | 🟡 **O risco nº 1 deste projeto** · **Fase 3:** a nuvem entra · **Fase 4:** o MCP entrega trechos a ferramentas na nuvem; a barreira fica no banco (usuário do MCP só lê a tabela pública) · **Fase 5:** painel, rastreio e backup sem juntar conteúdo sensível | Dado sensível só local; gateway recusa `sensivel` → nuvem (ADR-008, desde 14/12: rótulo `x-sensibilidade`, padrão sensível, só o notebook aceita), com teste que tenta e falha (`scripts/testar_sensivel.py`, 6/6, 14/12), olhando o destino de fato e não o nome pedido (o porteiro de pedido já impede chamar a máquina pelo nome real); no PC, só dado público pelo gateway (ADR-005); a exceção é a função do segundo cérebro, que usa o PC pelas três travas, depois da revisão do Windows (ADR-010, 16/12); no Gemini gratuito, o Google pode ler o que for enviado, então só dado público (ADR-007); MCP só com público, e a barreira no banco: o `rag_mcp` não lê o segundo cérebro (Fase 4, `provar_cerebro.py` caso 4) |
| Inferred Sensitive Data | C, U | O modelo deduz dado pessoal que não recebeu | 🟡 Ex.: deduzir saúde a partir de gastos | Mesmo tratamento: o que mistura dados pessoais roda só local |
| Insecure Model Output | U | Saída do modelo usada sem validação por outro sistema ou pessoa | 🟡 Código sugerido no VS Code; futuras ações de agente | Saída de modelo **nunca é executada sem revisão**; SQL sempre parametrizado |
| Rogue Actions | U | Agente faz o que não devia, por erro ou manipulação | 🟡 **Fase 4:** os agentes agem | Princípios de agente abaixo. O MCP tem uma ferramenta só, que lê; as ações do Claude Code e do Antigravity seguem pedindo aprovação do Juan (o Antigravity saiu de "Auto"); log de cada chamada com `pid` e `cliente` |

## 4. Agentes (vale a partir da Fase 4)
O SAIF trata agentes com três controles de aplicação. Eles viram regra para qualquer agente nosso:
1. **Permissão mínima (Agent Permissions).** Cada ferramenta faz só o necessário. Começar só com leitura.
2. **Controle do usuário (Agent User Control).** Toda ação que altera dados ou age em seu nome pede a sua aprovação.
3. **Observabilidade (Agent Observability).** Registrar cada ação, ferramenta usada e resultado, para auditar depois.

E mais duas regras que o SAIF recomenda: filtrar a entrada antes de ela chegar ao modelo e definir os limites das ferramentas nas instruções de sistema.

## 5. Os controles de base (valem para tudo)
O SAIF agrupa controles que se aplicam a todos os riscos:
- **Garantia (Assurance):** *red teaming* (atacar o próprio sistema), gestão de vulnerabilidades (atualizar com critério), detecção de ameaças, resposta a incidentes.
- **Governança:** políticas e educação (este documento e o laboratório), governança de produto e de risco (ADRs, revisão SAIF por fase).

## 6. Como usamos o SAIF no dia a dia

**Antes de começar uma fase:** marcar na tabela da seção 3 quais riscos a fase toca. Os controles entram no "construir", não depois.

**Ao fechar uma fase, a revisão SAIF entra no "pronto quando":**
1. Que dados novos entraram? Estão classificados (público/sensível)?
2. Que componente ou integração nova entrou? Está no inventário, com a versão fixada?
3. Algum caminho novo por onde um dado sensível pode sair da máquina?
4. A saída do modelo é usada por outro sistema? Com que validação?
5. Existe um teste que **ataca** o que foi construído (injeção, pergunta-armadilha)?

**Ao instalar qualquer ferramenta de IA** (extensão, servidor MCP, app): para onde vão os dados? Que permissões ela pede? Dá para fixar a versão?

**Autoavaliações oficiais:** rodar uma vez por fase as ferramentas [Risk Self Assessment](https://saif.google/tools/risk-self-assessment) (como *Model Consumer*) e, a partir da Fase 4, a [Agent Risk Self Assessment](https://saif.google/tools/agent-risk-self-assessment). O site diz que as respostas não são coletadas. Guardar o resultado no diário da fase.

Avaliação atual: avaliacao-2026-12-01.md.
