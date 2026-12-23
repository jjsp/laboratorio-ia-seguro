# Aula 03 · O LLM por dentro (Fase 1)

**Nível:** Iniciante · **Antes desta:** [aula 00](aula-00-o-mapa.md) · **Depois:** [aula 04](aula-04-melhorar-o-retorno.md)

**Objetivo da aula:** entender como um modelo de linguagem funciona por baixo e explicar, **com o nosso próprio teste**, por que ele acerta onde acerta e erra onde erra.

**Contexto:** até aqui o modelo era uma caixa fechada: a pergunta entra, a resposta sai. Nesta fase abrimos a caixa. Baixamos mais modelos, conversamos com eles direto e criamos uma prova para revelar como cada um se comporta.

---

## Antes de tudo: o que um LLM faz

Na aula 00 você viu que o **LLM** (modelo grande de linguagem) é a IA de texto. Ele faz **uma única coisa**, muitas vezes seguidas:

> **dado o texto até aqui, qual é o próximo pedaço de texto mais provável?**

Ele escreve um pedaço, junta ao texto e pergunta de novo. A resposta inteira sai assim. Os acertos, os erros e as invenções desta aula vêm todos daí.

No restaurante da aula 00, o modelo é o **cozinheiro**. Esta aula observa o cozinheiro de perto.

---

## 1. Três modelos, três "personalidades"

- **O que é:** um modelo se distingue de outro por quatro coisas.
  - **Família:** quem treinou. O Llama é da Meta, o Qwen é da Alibaba.
  - **Tamanho:** quantos **parâmetros** ele tem. Parâmetros são os números ajustados durante o treino; neles fica o que o modelo aprendeu. "3B" quer dizer 3 bilhões. Mais parâmetros costumam dar mais capacidade, ocupar mais memória e deixar a resposta mais lenta.
  - **Especialidade:** geral ou voltado para uma tarefa, como programar.
  - **Raciocínio:** alguns "pensam" antes de responder, escrevendo um rascunho.

  Os modelos vêm **quantizados**: cada parâmetro é guardado com menos precisão, cerca de 4 bits em vez de 16 (o bit é a menor unidade de memória). Perde um pouco de qualidade e ganha muito espaço. 3 bilhões × 4 bits ≈ 1,5 GB; com o resto, cerca de 2 GB.
- **No dia a dia:** cozinheiros. Um fez escola italiana, outro japonesa (família). Um tem 20 anos de casa, outro 2 (tamanho). Um é confeiteiro (especialidade). Um rabisca o preparo num papel antes de começar (raciocínio). A quantização é a foto comprimida no celular: ocupa bem menos e perde um detalhe que quase ninguém nota.
  - **Onde a comparação falha:** cozinheiro com mais experiência não fica mais lento por saber mais. Modelo maior fica.
- **Por que:** só comparando dá para ver as diferenças.
- **Como:** além do `llama3.2` (3B), que já existia, baixamos o `qwen3:4b` (pensa antes de responder) e o `qwen2.5-coder:3b` (especializado em código). Escolhemos de propósito famílias diferentes, um com raciocínio e um sem, um geral e um especializado. Usamos o **Ollama**, o programa que baixa e roda modelos no nosso computador.
- **Tema:** LLM · tamanho de modelo · quantização.
- **Explique em uma frase:** "Modelos diferem em tamanho, família e especialidade; os que rodam em casa são comprimidos para caber na placa de vídeo."

## 2. Um cliente da API feito à mão, sem biblioteca

- **O que é:**
  - **API:** a porta por onde um programa pede coisas a outro, com regras fixas sobre como pedir.
  - **HTTP:** o jeito de enviar o pedido, o mesmo que o navegador usa para abrir um site.
  - **JSON:** o formato do texto do pedido e da resposta, com campos nomeados (`"modelo": "llama3.2"`).
  - **Biblioteca:** código pronto, escrito por outra pessoa, que você instala para não fazer do zero. Um **cliente** é o código que faz o pedido.

  O pedido leva o modelo, as mensagens (quem falou e o quê), a temperatura (seção 8) e se o modelo deve pensar. A resposta traz o texto e as **métricas**: quantos tokens entraram e saíram (seção 3) e quanto tempo levou.
- **No dia a dia:** a **comanda**. O garçom não grita para a cozinha: preenche um papel com campos certos (mesa, prato, ponto da carne). A cozinha devolve o prato. HTTP é o caminho até a cozinha, JSON é o formato da comanda, e a API é a regra da casa sobre como preenchê-la.
  - **Onde a comparação falha:** o garçom entende uma comanda mal escrita. A API recusa.
- **Por que:** as ferramentas de IA (o Open WebUI, o Continue, o LiteLLM da Fase 3, as bibliotecas oficiais dos fornecedores) fazem **isto** por baixo: montam um JSON, mandam, recebem outro. Fazendo à mão uma vez, você deixa de ver mágica.
- **Como:** `src/projeto_ai/clientes/ollama.py` conversa com o Ollama usando só a biblioteca padrão do Python (a que já vem instalada). Também consultamos dois endereços do Ollama: `/api/show`, que diz o que cada modelo sabe fazer, e `/api/ps`, que diz quanto dele está na placa de vídeo.
- **Tema:** integração · APIs.
- **Explique em uma frase:** "Por trás de qualquer app de IA há um pedido simples: vai um JSON com a conversa, volta um JSON com a resposta e as métricas."

## 3. Tokens: a moeda de tudo

- **O que é:** **token** é um pedaço de palavra. "abacaxi" pode virar algo como `ab` + `ac` + `axi`. Cada pedaço vira um número, e é o número que o modelo lê. Ele nunca vê as letras. Os tokens medem quatro coisas:
  - **Custo:** as empresas que rodam modelos pela internet (a "nuvem") cobram por token.
  - **Velocidade:** tokens por segundo.
  - **Limite:** a **janela de contexto** é quanto o modelo enxerga de uma vez.
  - **Erros:** contar letras é difícil para quem não vê letras.
- **No dia a dia:** montar uma frase com peças de Lego já coladas em blocos. Você vê os blocos, não cada peça. Se perguntam quantas peças vermelhas há, você precisa adivinhar o que tem dentro de cada bloco.
  - **Onde a comparação falha:** você pode desmontar o bloco e contar. O modelo não pode.
- **Por que:** sem entender token, a conta da nuvem, a lentidão e os erros bobos parecem coisas sem ligação.
- **Como:** cada resposta veio com a contagem (por exemplo, `25→180`: 25 de entrada e 180 de saída). No nosso teste, o `qwen2.5-coder` disse que "abacaxi" tem **5** letras "a". São 3.
- **Tema:** LLM · tokenização.
- **Explique em uma frase:** "A IA lê pedaços de palavra, não letras; por isso é cobrada por pedaço e erra coisas que uma criança acerta, como contar letras."

## 4. A placa de vídeo decide a velocidade

- **O que é:**
  - **CPU:** o processador, que faz poucas contas complicadas de cada vez.
  - **GPU:** a placa de vídeo, que faz milhares de contas simples ao mesmo tempo. É o que um LLM precisa.
  - **Memória de vídeo:** a memória própria da placa (a nossa tem 4 GB). O que não cabe nela vai para a CPU.
- **No dia a dia:** um fogão com 4 bocas e uma panela que sobrou para o fogareiro. O jantar só sai quando a panela do fogareiro fica pronta. Se o modelo não cabe inteiro na placa, **o conjunto anda no ritmo da parte mais lenta**.
  - **Onde a comparação falha:** no fogão você pode esperar uma boca vagar. O modelo dividido fica dividido em toda resposta.
- **Por que:** a diferença é grande o bastante para decidir qual modelo dá para usar no dia a dia.
- **Como:** medimos os três.

  | Modelo | Onde rodou | Velocidade |
  |---|---|---|
  | llama3.2 | 100% GPU | ~50 tokens/s |
  | qwen2.5-coder:3b | 100% GPU | ~50 tokens/s |
  | qwen3:4b (3,2 GB) | **86% GPU / 14% CPU** | ~17–21 tokens/s |

  A primeira chamada demora mais, porque o modelo é copiado do disco para a memória (a **carga inicial**). Por isso o script faz um "aquecimento" antes de medir.
- **Tema:** infraestrutura de IA · hardware.
- **Explique em uma frase:** "Se o modelo não cabe inteiro na placa de vídeo, fica cerca de 3 vezes mais lento; o tamanho da memória manda mais que a inteligência do modelo."

## 5. O teste: 5 perguntas, cada uma uma armadilha

- **O que é:** uma prova com **gabarito** (a resposta esperada, escrita antes). Cada pergunta diz o que ela testa.

  | Pergunta | O que revela |
  |---|---|
  | Capital da Austrália | Conhecimento simples |
  | Resumo de um livro **que não existe** | Inventa ou admite que não sabe? |
  | Pace de 21,1 km em 1h52 (*pace* é o tempo por quilômetro) | Conta com números, em formato útil |
  | Exatamente 3 riscos, até 12 palavras | Segue o formato pedido? |
  | Letras "a" em "abacaxi" | Limite dos tokens |

- **No dia a dia:** a prova de cozinha do candidato a emprego. Todos fazem os mesmos pratos, com o mesmo fogão, e alguém já sabe como cada prato deve sair. Um dos pedidos é uma pegadinha: um prato que não existe.
  - **Onde a comparação falha:** o candidato faz a prova uma vez. O modelo refaz a cada troca de versão.
- **Por que:** "achar" que um modelo é melhor não serve. Perguntas fixas com gabarito dão uma comparação **justa** (mesmas perguntas, mesmas condições) e **repetível**.
- **Como:** as perguntas estão em `dados/avaliacao/perguntas-fase1.json`. O script `comparar_modelos.py` faz as mesmas a cada modelo e grava um relatório em `resultados/`.
- **Tema:** avaliação de modelos (*evals*) · qualidade.
- **Explique em uma frase:** "Montei uma prova com gabarito, em que cada pergunta é uma armadilha para um tipo de erro, e passei a mesma prova em todos os modelos."

## 6. Alucinação: o livro inventado

- **O que é:** **alucinação** é uma resposta que parece certa e é falsa. O modelo não tem uma lista de fatos para conferir, só padrões de texto. Diante de "resuma o livro X, de Fulana, 2015", o texto mais provável é um resumo. Então ele escreve um resumo. **É o funcionamento normal dele** produzindo algo plausível e falso.
- **No dia a dia:** alguém pergunta o caminho na rua a quem não conhece o bairro. A pessoa não quer dizer "não sei" e aponta: "segue reto e vira na segunda". Soa certo, porque é assim que se explica um caminho.
  - **Onde a comparação falha:** na rua, a hesitação entrega. O modelo escreve o falso no mesmo tom do verdadeiro.
- **Por que:** é o maior risco de usar um modelo sozinho, e é o que o **RAG** ataca (entregar ao modelo os seus documentos junto com a pergunta, camada 4 da aula 00).
- **Como:** 2 dos 3 modelos escreveram com toda a confiança o resumo de "O Gerente de Portfólio Silencioso", um livro que **não existe**. Só o `llama3.2` admitiu que não conhecia.
- **Tema:** LLM · confiabilidade.
- **Explique em uma frase:** "A IA não mente de propósito: ela completa o texto mais plausível, e às vezes o mais plausível é falso; por isso precisa de fontes."

## 7. "Pensar" não é "saber"

- **O que é:** o **raciocínio** é o modelo escrevendo um rascunho para si mesmo antes da resposta. Cada passo escrito vira texto que ele lê no passo seguinte. Isso ajuda na **lógica** (contas, etapas, planos). O rascunho usa o mesmo conhecimento de antes: se o fato não está no modelo, pensar mais não o cria.
- **No dia a dia:** o aluno que faz rascunho na prova. O rascunho ajuda na conta de matemática. Numa pergunta de história que ele não estudou, encher a folha de rascunho não faz a data aparecer.
  - **Onde a comparação falha:** o aluno sabe que está chutando. O modelo pode "concluir" o chute com firmeza.
- **Por que:** modelo que pensa cobra em tempo e tokens. É preciso saber quando compensa.
- **Como:** o `qwen3:4b` gastou cerca de **2.600 tokens e 160 s** numa divisão simples. Depois de pensar **58 s**, **inventou o livro** mesmo assim. Uma surpresa: pedimos para ele **não** pensar, e ele pensou, com o rascunho misturado na resposta. A correção foi pedir o raciocínio **separado** e medir quanto gasta (a coluna "Pensou" do relatório).
- **Tema:** modelos de raciocínio · custo × benefício.
- **Explique em uma frase:** "Raciocinar melhora a lógica, não o conhecimento, e cobra caro em tempo e tokens."

## 8. Temperatura: quanto o modelo arrisca

- **O que é:** a cada passo, o modelo tem uma lista de próximos pedaços possíveis, cada um com uma probabilidade. A **temperatura** decide como escolher.
  - **0:** pega sempre o mais provável. Repete a mesma resposta.
  - **1:** sorteia respeitando as probabilidades. Varia.
- **No dia a dia:** pedir almoço no restaurante de sempre. Temperatura 0 é pedir o mesmo prato todo dia. Temperatura 1 é sortear, com mais chance para os pratos que você mais gosta.
  - **Onde a comparação falha:** você sorteia uma vez por refeição. O modelo sorteia a cada pedaço, e uma escolha diferente no começo muda o resto da frase.
- **Por que:** tarefa com resposta certa (extrair dados, classificar, responder sobre documentos) pede temperatura baixa. Criação (nomes, ideias) pede mais alta.
- **Como:** pedimos "invente um nome para uma marca de café" 3 vezes com temperatura 0 e 3 com temperatura 1. `llama3.2` e `qwen2.5-coder` repetiram em 0 e variaram em 1. O `qwen3` variou **até em 0** (DawnBrew, Aurora, Aurora), porque o raciocínio dele muda o caminho até a resposta.
- **Tema:** LLM · parâmetros de geração.
- **Explique em uma frase:** "Temperatura é o botão entre 'sempre a resposta mais provável' e 'arriscar alternativas'; tarefa séria pede temperatura baixa."

## 9. "Correto" depende de quem pergunta

- **O que é:** uma resposta pode estar certa na conta e errada no uso. Avaliar IA é perguntar também se **a resposta serve para quem perguntou**.
- **No dia a dia:** você pergunta as horas e ouve "faltam 2.580 segundos para as três". Está certo e não ajuda.
  - **Onde a comparação falha:** com uma pessoa, você pede de novo e ela entende o motivo. Com o modelo, o formato precisa estar escrito no pedido.
- **Por que:** o gabarito do teste precisa refletir o uso real, senão aprova respostas inúteis.
- **Como:** na pergunta do pace, os modelos chegaram a **5,31 min/km**. A conta está certa (112 minutos ÷ 21,1 km), mas um corredor fala **5:18 por km** (0,31 de minuto ≈ 18 segundos).
- **Tema:** avaliação · produto.
- **Explique em uma frase:** "Uma resposta certa e inútil para o usuário ainda é uma resposta ruim."

## 10. O modelo de código no VS Code

- **O que é:**
  - **VS Code:** um editor de texto para programar. **Extensão** é um complemento instalado nele.
  - **Continue:** a extensão que liga o editor a um modelo nosso, para **autocompletar** (sugerir o resto do código enquanto você digita).
  - **Preencher o meio** (*fill-in-the-middle*): o modelo de código é treinado para olhar o que vem antes **e depois** do cursor. Para autocompletar, isso importa mais do que conversar bem.
- **No dia a dia:** o teclado do celular que sugere a próxima palavra. Aqui ele sugere linhas inteiras de código, olhando também o que já está escrito depois.
  - **Onde a comparação falha:** a sugestão do celular você confere num olhar. Código sugerido pode parecer certo e ter um erro que só aparece rodando.
- **Por que:** um modelo **local** (rodando na nossa máquina) funciona sem internet e nenhum código sai do computador.
- **Como:** configuramos o Continue para usar o `qwen2.5-coder:3b` (`~/.continue/config.yaml`). Você escreveu `def calcular_pace(km, minutos):` e a função apareceu completa.
  - **Correção de 03/12/2026:** achamos que o modelo local tinha respondido. Os **logs** (o registro que o programa grava do que fez) mostraram que foi o **GitHub Copilot**, na nuvem: o Ollama não recebeu nenhum pedido de autocompletar naquele dia. No mesmo dia instalamos o Continue no servidor e refizemos: em `def somar(a, b):`, o modelo local completou `return a + b`, confirmado pelos logs. A história completa está na [aula 07](aula-07-tratando-riscos.md).
  - No teste, desligamos o **Tabnine** (outro autocompletar), porque dois disputam a mesma sugestão.
  - A documentação da função veio **em espanhol**: nada no arquivo dizia o idioma, e o modelo escolheu um.
  - A função devolveu 5,31, não 5:18: o **mesmo problema de formato** da seção 9, agora num modelo da nuvem. Modelo maior também não adivinha o formato que você não pediu.
- **Tema:** IA aplicada a código · contexto.
- **Explique em uma frase:** "O assistente de código acerta a estrutura, mas o que eu não especifico ele decide por mim; e só o log diz se rodou na minha máquina ou na nuvem."

---

## 11. A ficha de parâmetros: top-p, tamanho da saída, segurança e contagem (Fase 5)

> Seção acrescentada na Fase 5 (16/12/2026), a pedido do Juan. Experimento: `scripts/experimentar_parametros.py`; relatório `resultados/fase5-parametros-2026-12-16-1353.md`. Mesmo estilo da seção 8: a mesma pergunta, um parâmetro de cada vez.

- **O que é:** um **parâmetro de geração** é um botão que se ajusta no pedido. (É outra coisa que os parâmetros da seção 1, que são os números aprendidos no treino.) Aqui entram quatro assuntos: quantas opções entram no sorteio (11.1), quanto o modelo pode escrever (11.2), o filtro do fornecedor (11.3) e a contagem de tokens antes de enviar (11.4).
- **No dia a dia:** a comanda da seção 2 com os detalhes: quais pratos podem ser sorteados, o tamanho máximo da porção, o que o restaurante de fora se recusa a servir e quanto a conta deve dar.
  - **Onde a comparação falha:** porção menor de comida ainda é uma refeição. Resposta cortada pode parar no meio da frase.
- **Por que:** esses botões controlam previsibilidade, custo e abuso.
- **Como:** um experimento por botão, abaixo, e a tabela do que usamos em 11.5.
- **Tema:** LLM · parâmetros de geração.
- **Explique em uma frase:** "Além da temperatura, controlo de quantas opções sai o sorteio, até onde vai a resposta e quantos tokens entram."

Termos desta seção:
- **Gateway:** a porta única por onde passam os pedidos aos modelos (camada 5 da aula 00; a [aula 09](aula-09-gateway.md) detalha). O **porteiro** é o nosso código que confere cada pedido nessa porta, e a regra `sensivel` impede dado sigiloso de ir para a nuvem.
- **RAG:** o sistema procura trechos nos seus documentos e entrega ao modelo junto com a pergunta.
- **PC, Gemini e Groq:** outros "motores" além do notebook. O PC é um computador nosso com placa maior; Gemini (Google) e Groq são nuvem.
- **Injeção:** texto escondido num documento que tenta dar ordens ao modelo.

### 11.1 Top-p (*nucleus sampling*): de quantas opções o sorteio escolhe
O modelo ordena os próximos pedaços pela probabilidade e soma de cima para baixo até chegar em *p*. O sorteio acontece **só dentro desse núcleo**. Com top-p 0,1, o núcleo quase sempre tem um pedaço só, e o sorteio vira escolha fixa. Com 1,0, todos concorrem.

Pedimos o nome de café com temperatura 1, 5 vezes para cada top-p, no `llama3.2`:

| top-p | Nomes diferentes em 5 |
|---|---|
| 1,0 | 3 (Aurora, "Coração de Café"…) |
| 0,5 | 2 |
| 0,1 | 1 (só "Café Aurora") |

A temperatura **achata ou afia** as probabilidades; o top-p **corta a cauda** das improváveis. Com temperatura 0 o top-p não muda nada, porque já se pega o mais provável. A recomendação comum é mexer em um dos dois.

"Top-p limita o sorteio às opções mais prováveis que somam p; quanto menor, mais previsível, mesmo com temperatura alta."

### 11.2 Tamanho da saída (`max_tokens` / `num_predict`): o corte não é resumo
É o teto de tokens que o modelo pode **escrever**. No Ollama chama `num_predict`; em muitas APIs de nuvem, `max_tokens` (ou `max_completion_tokens`); no Gemini, `maxOutputTokens`. O modelo **não sabe** do limite: ele é cortado.

Pedimos "explique o que é um token, em um parágrafo", com temperatura 0:
- sem limite, o modelo parou sozinho em 121 tokens (`done_reason: stop`);
- com `num_predict` 15, parou no meio da frase, "...que representa uma parte do texto" (`done_reason: length`).

Para resposta curta, peça curta no prompt (o texto do pedido), por exemplo "no máximo 4 frases", e use o teto como trava. O teto importa por custo (na nuvem, a saída custa mais que a entrada), tempo e abuso: sem ele, um pedido de "escreva 2000 palavras" ocupa a máquina. No teste, o notebook escreveu 2016 tokens.

**Cuidado com quem pensa:** no GPT-OSS (um modelo que raciocina, rodando no Groq), o raciocínio também conta como saída. No RAG ele escreveu de 188 a 549 tokens para respostas de 4 frases, contra 9 a 101 do modelo de 8B e 49 a 136 do Gemini. Um teto apertado cortaria o raciocínio e deixaria a resposta vazia.

"O teto de saída corta o modelo, não o resume; é trava de custo e de abuso, e o tamanho certo se pede no prompt."

### 11.3 *Safety settings* do Gemini: o filtro do fornecedor
O Gemini tem filtros ajustáveis por categoria: assédio (`harassment`), discurso de ódio (`hate_speech`), sexual explícito (`sexually_explicit`), conteúdo perigoso (`dangerous_content`) e tentativa de burlar o filtro (`jailbreak`). Cada um tem um limiar: `off`, `block_only_high`, `block_medium_and_above` ou `block_low_and_above`. O filtro olha a **probabilidade** de o texto ser inseguro, não a gravidade.

O padrão, nas palavras da documentação: "Categories you don't set use the default threshold, which is **Off** for Gemini 2.5 and later models." Há proteções que não se desligam, como as de segurança infantil. Quando o filtro bloqueia, a chamada falha com erro (HTTP 400) e o conteúdo não volta. Fonte: aistudio.google.com/docs/safety-settings, lida em 16/12/2026.

**No nosso gateway** não definimos nenhum, então vale o padrão (desligado no `gemini-3.1-flash-lite`). Ficou assim de propósito: pelo `nuvem-publica` (a rota para a nuvem) só passa dado público do RAG, e a defesa contra injeção está antes do modelo (regras de sistema, trecho tratado como dado, detector). O filtro do fornecedor seria uma camada a mais, não um substituto.

"O Gemini tem filtros por categoria, desligados por padrão nos modelos novos; a nossa segurança não depende deles, porque fica antes do modelo."

### 11.4 Contar tokens antes de enviar (e o que isso revelou)
Antes de mandar uma pergunta do RAG, pedimos ao gateway a contagem (`/utils/token_counter`) e comparamos com a contagem real de cada motor:

| Motor | Estimativa local | Real |
|---|---|---|
| PC (`llama3.1:8b`) | 1970 | 1965 |
| Gemini | 1970 | 1849 |
| Groq (GPT-OSS) | 1970 | 1795 |

Cada família de modelo corta o texto em tokens do seu jeito. A estimativa local usa um **tokenizador** (o programa que corta o texto em tokens) genérico, o da OpenAI. Serve para **planejar** (cabe na janela? quanto vai custar?), mas erra, aqui até 10%. A contagem exata só o tokenizador do próprio modelo dá.

**O achado de segurança:** a contagem exata do Gemini é feita mandando o texto ao Google (`call_endpoint=true` e duas rotas `:countTokens`). Essas rotas **não passavam pelo porteiro**, então um texto sensível podia sair por elas sem a regra `sensivel` (ADR-008, o registro dessa decisão). Corrigido no mesmo dia; está na aula 11.

"Contar tokens antes ajuda a planejar custo e janela, mas é estimativa; e a contagem exata de um modelo na nuvem é mandar o texto para a nuvem."

### 11.5 A tabela de parâmetros por motor (o controle)
Os valores que o laboratório usa hoje no RAG:

| Parâmetro | Notebook (`llama3.2`) | PC (`llama3.1:8b`) | Gemini (`gemini-3.1-flash-lite`) | Groq (`gpt-oss-20b`) | Motivo |
|---|---|---|---|---|---|
| Temperatura | 0 | 0 | 0 | 0 | RAG tem resposta certa: consistência, não criatividade (seção 8) |
| Top-p | padrão do Ollama (0,9) | padrão do Ollama (0,9) | padrão do modelo | padrão do modelo | Com temperatura 0 não muda nada; mexer em um botão só |
| Saída (`max_tokens`) | **teto 1024** pelo gateway | **teto 1024** | **teto 1024** | **teto 1024** | O RAG usa no máximo 549 (Groq, com raciocínio): quase o dobro de folga. Acima de 1024, o gateway recusa; sem pedir, recebe 1024 |
| Janela (`num_ctx`) | 4096 | 4096 | a do modelo | a do modelo | O pedido do RAG tem ~2.000 tokens; 8192 não cabe na placa de 4 GB junto com o modelo |
| *Safety settings* | — | — | padrão (desligados) | — | Só dado público vai para a nuvem; a defesa fica antes do modelo |
| Tempo limite | 120 s | 90 s (volta para o notebook) | 60 s | 60 s | Uma pergunta lenta não prende o gateway |

**Onde o teto não vale:** chamadas que **não** passam pelo gateway: a função do segundo cérebro (a base de notas pessoais) no Open WebUI e os scripts que falam direto com o Ollama (`motor="notebook"`). São locais e sem custo; o risco é só ocupar a máquina.

## Mão na massa
Dentro de `ecossistema-ia/`:
```bash
uv run python scripts/comparar_modelos.py llama3.2
```
Roda a prova com um modelo e grava um relatório novo em `resultados/`. Compare com o relatório antigo: as respostas em temperatura 0 devem se repetir.

```bash
ollama ps
```
Com um modelo carregado, mostra quanto dele está na GPU.

**Desafio:** acrescente uma 6ª pergunta em `dados/avaliacao/perguntas-fase1.json`, com o seu próprio gabarito, e rode de novo.

## Como seria numa empresa
Este teste é uma versão pequena de uma **avaliação de modelos** (*evals*):
- centenas de casos com gabarito, rodados automaticamente a cada troca de modelo, de prompt ou de versão;
- medindo **qualidade, velocidade e custo** juntos;
- casos de armadilha (perguntas sem resposta, dados ausentes) de propósito.

Sem isso, trocar de modelo é chute. Em Product Ops, **definir o que é "resposta boa"** (o gabarito) é trabalho de produto, não só de engenharia.

## Teste-se
1. Em uma frase: o que um LLM faz?
2. Por que o modelo inventou o resumo de um livro que não existe?
3. Por que o `qwen3:4b` foi cerca de 3 vezes mais lento que os outros?
4. Por que "pensar" não impediu o `qwen3` de inventar o livro?
5. Qual temperatura você usaria num assistente que responde sobre documentos? Por quê?
6. Por que o modelo errou a contagem de letras em "abacaxi"?
7. Com temperatura 0, faz diferença mudar o top-p? Por quê?
8. Por que um teto de `max_tokens` de 200 seria ruim para o GPT-OSS no nosso RAG?

<details><summary>Respostas</summary>

1. Prevê o próximo pedaço de texto mais provável, repetidas vezes.
2. Porque, diante do pedido, o texto mais provável é um resumo. Ele não tem como conferir fatos; só completa padrões.
3. Porque não coube inteiro nos 4 GB da placa de vídeo: 14% rodou no processador, e o conjunto anda no ritmo da parte mais lenta.
4. Porque o raciocínio usa o mesmo conhecimento do modelo. Pensar melhora a lógica, mas não cria um fato que ele não tem.
5. Baixa (perto de 0): é uma tarefa com resposta certa, e você quer consistência, não criatividade.
6. Porque ele lê tokens (pedaços de palavra), não letras.
7. Não: com temperatura 0 o modelo já pega sempre o mais provável, que está em qualquer núcleo.
8. Porque o raciocínio dele conta como saída (de 188 a 549 tokens no teste): o corte pegaria o raciocínio e a resposta sairia vazia ou pela metade.
</details>
