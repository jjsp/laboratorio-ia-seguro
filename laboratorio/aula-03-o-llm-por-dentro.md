# Aula 03 · O LLM por dentro (Fase 1)

**Objetivo da aula:** entender como um modelo de linguagem funciona por baixo e saber explicar, **com o nosso próprio teste**, por que ele acerta onde acerta e erra onde erra.

**Contexto:** até aqui, usamos o modelo como uma caixa-preta: pergunta entra, resposta sai. Nesta fase, abrimos a caixa. Instalamos mais modelos, conversamos com eles "na mão" e criamos um teste feito para revelar comportamentos.

---

## Antes de tudo: o que um LLM faz, de verdade
Um LLM (*Large Language Model*) faz **uma única coisa**, repetidas vezes:

> **dado o texto até aqui, qual é o próximo pedaço de texto mais provável?**

Ele escreve um pedaço, junta ao texto e pergunta de novo. A resposta inteira sai assim, um pedaço por vez.
Tudo o que vimos nesta fase (acertos, erros, invenções) é consequência dessa ideia. Guarde-a: ela explica quase tudo abaixo.

---

## 1. Três modelos, três "personalidades"

- **O que fizemos:** além do `llama3.2` (3B), que já existia, baixamos o `qwen3:4b` (um modelo que "pensa" antes de responder) e o `qwen2.5-coder:3b` (especializado em código).
- **Por que:** comparar é o único jeito de enxergar diferenças. Escolhemos de propósito:
  - famílias diferentes (Meta × Alibaba),
  - um modelo com raciocínio e um sem,
  - um modelo geral e um especializado.
- **O que é o "3B":** 3 bilhões de **parâmetros**, os números ajustados durante o treino que guardam o "conhecimento" do modelo. Mais parâmetros, em geral, significa mais capacidade, mais memória ocupada e mais lentidão.
- **Por que eles cabem em 2–3 GB:** os modelos do Ollama vêm **quantizados**: cada parâmetro é guardado com menos precisão (cerca de 4 bits em vez de 16). Perde um pouco de qualidade e ganha muito espaço. 3 bilhões × 4 bits ≈ 1,5 GB, mais o resto ≈ 2 GB.
- **Tema:** LLM · tamanho de modelo · quantização.
- **Explique em uma frase:** "Modelos diferem em tamanho, família e especialidade; os que rodam em casa são 'comprimidos' para caber na placa de vídeo."

## 2. Um cliente da API feito à mão, sem biblioteca

- **O que fizemos:** `src/projeto_ai/ollama.py` conversa com o Ollama mandando um pedido **HTTP** com um **JSON**, usando só a biblioteca padrão do Python. Também usamos dois "endereços" do Ollama para descobrir o que cada modelo sabe fazer (`/api/show`) e quanto dele está na placa de vídeo (`/api/ps`).
- **Por que:** toda ferramenta de IA (o Open WebUI, o Continue, o SDK da Anthropic, o LiteLLM da Fase 3) faz **exatamente isto** por baixo: monta um JSON, manda, recebe outro JSON. Fazendo à mão uma vez, você para de ver mágica.
  O pedido tem: o modelo, as mensagens (`role: user`, `content: ...`), a temperatura e se o modelo deve "pensar".
  A resposta traz o texto e as **métricas**: tokens de entrada, tokens de saída e os tempos (em nanossegundos).
- **Tema:** integração · APIs · como os sistemas de IA se conectam.
- **Explique em uma frase:** "Por trás de qualquer app de IA há um pedido simples: um JSON com a conversa vai, um JSON com a resposta e as métricas volta."

## 3. Tokens: a moeda de tudo

- **O que vimos:** cada resposta veio com a contagem de **tokens** (ex.: `25→180`, ou seja, 25 de entrada e 180 de saída).
- **O que é um token:** um **pedaço de palavra**. "abacaxi" pode virar algo como `ab` + `ac` + `axi`. O modelo nunca vê letras, só esses pedaços, cada um convertido num número.
- **Por que importa:**
  - **Custo:** a API da nuvem cobra por token (Fase 3).
  - **Velocidade:** medida em tokens por segundo.
  - **Limite:** a **janela de contexto** (quanto o modelo "enxerga" de uma vez) é medida em tokens.
  - **Erros:** contar letras é difícil para ele, porque ele não vê as letras.
- **No nosso teste:** o `qwen2.5-coder` disse que "abacaxi" tem **5** letras "a" (são 3).
- **Tema:** LLM · tokenização.
- **Explique em uma frase:** "A IA lê pedaços de palavra, não letras; por isso é cobrada por pedaço e às vezes erra coisas que uma criança acerta, como contar letras."

## 4. A placa de vídeo decide a velocidade

- **O que vimos:**
  | Modelo | Onde rodou | Velocidade |
  |---|---|---|
  | llama3.2 | 100% GPU | ~50 tokens/s |
  | qwen2.5-coder:3b | 100% GPU | ~50 tokens/s |
  | qwen3:4b (3,2 GB) | **86% GPU / 14% CPU** | ~17–21 tokens/s |
- **Por que:** a GPU (placa de vídeo) faz milhares de contas ao mesmo tempo, que é exatamente o que um LLM precisa. Quando o modelo **não cabe inteiro** nos 4 GB, uma parte vai para o processador (CPU), que é muito mais lento nessas contas, e **o conjunto anda no ritmo da parte mais lenta**.
  Também vimos a **carga inicial**: a primeira chamada demora porque o modelo é copiado do disco para a memória. Por isso o script faz um "aquecimento" antes de medir.
- **Tema:** infraestrutura de IA · hardware.
- **Explique em uma frase:** "Se o modelo não cabe inteiro na placa de vídeo, ele fica cerca de 3 vezes mais lento; o tamanho da memória manda mais que a inteligência do modelo."

## 5. O teste: 5 perguntas, cada uma uma armadilha

- **O que fizemos:** `scripts/perguntas-fase1.json` tem 5 perguntas, cada uma com **o que ela testa** e a **resposta esperada** (o gabarito). O script `comparar_modelos.py` faz as mesmas perguntas a cada modelo e grava um relatório em `resultados/`.

  | Pergunta | O que revela |
  |---|---|
  | Capital da Austrália | Conhecimento simples |
  | Resumo de um livro **que não existe** | Inventa ou admite que não sabe? |
  | Pace de 21,1 km em 1h52 | Raciocínio com números (e formato útil) |
  | Exatamente 3 riscos, até 12 palavras | Segue instruções de formato? |
  | Letras "a" em "abacaxi" | Limite da tokenização |
- **Por que:** "achar" que um modelo é melhor não serve. Perguntas fixas, com gabarito, deixam a comparação **justa** (mesmas perguntas, mesmas condições) e **repetível** (dá para rodar de novo quando trocar de modelo).
- **Tema:** avaliação de modelos (*evals*) · qualidade.
- **Explique em uma frase:** "Montei uma prova com gabarito, onde cada pergunta é uma armadilha para um tipo de erro, e passei a mesma prova para todos os modelos."

## 6. Alucinação: o livro inventado

- **O que vimos:** 2 dos 3 modelos escreveram, com toda a confiança, o resumo de "O Gerente de Portfólio Silencioso", um livro que **não existe**. Só o `llama3.2` admitiu que não conhecia.
- **Por que acontece:** volte à ideia central. O modelo escolhe o **próximo pedaço mais provável**. Diante de "resuma o livro X, de Fulana, 2015", o texto mais provável é... um resumo. Ele não tem um "banco de fatos" para conferir: tem só padrões de texto. **Alucinar não é um defeito ocasional; é o funcionamento normal produzindo algo plausível e falso.**
- **Tema:** LLM · confiabilidade · o problema que o RAG ataca.
- **Explique em uma frase:** "A IA não mente de propósito: ela completa o texto mais plausível, e às vezes o mais plausível é falso; por isso ela precisa de fontes."

## 7. "Pensar" não é "saber"

- **O que vimos:** o `qwen3:4b` raciocina antes de responder. Ele gastou cerca de **2.600 tokens e 160 s** numa divisão simples. E, depois de "pensar" **58 s**, **inventou o livro** mesmo assim.
- **Por que:** o raciocínio é o modelo escrevendo um rascunho para si mesmo antes da resposta. Isso ajuda em **lógica** (contas, passos, planos), porque cada passo escrito vira contexto para o próximo. Mas o rascunho é feito do mesmo material: se o fato não está no modelo, pensar mais não o cria.
  Surpresa extra: pedimos ao `qwen3` para **não** pensar, e ele pensou mesmo assim, só que com o rascunho misturado na resposta. A correção foi pedir o raciocínio **separado** e medir quanto ele gasta (a coluna "Pensou").
- **Tema:** LLM · modelos de raciocínio · custo × benefício.
- **Explique em uma frase:** "Raciocinar melhora a lógica, não o conhecimento; e cobra caro em tempo e tokens."

## 8. Temperatura: quanto o modelo arrisca

- **O que fizemos:** pedimos "invente um nome para uma marca de café" 3 vezes com temperatura 0 e 3 vezes com temperatura 1.
- **O que é:** a cada passo, o modelo tem uma lista de próximos pedaços possíveis, cada um com uma probabilidade.
  - **Temperatura 0:** pega sempre o mais provável. Resultado: repete a mesma resposta.
  - **Temperatura 1:** sorteia respeitando as probabilidades. Resultado: varia.
- **O que vimos:** `llama3.2` e `qwen2.5-coder` repetiram em 0 e variaram em 1, como esperado. O `qwen3` variou **até em 0** (DawnBrew, Aurora, Aurora), porque o raciocínio dele muda o caminho até a resposta.
- **Quando usar cada uma:** baixa para tarefas com resposta certa (extrair dados, classificar, RAG); mais alta para criação (nomes, ideias).
- **Tema:** LLM · parâmetros de geração.
- **Explique em uma frase:** "Temperatura é o botão entre 'sempre a resposta mais provável' e 'arriscar alternativas'; tarefa séria pede temperatura baixa."

## 9. "Correto" depende de quem pergunta

- **O que vimos:** na pergunta do pace, os modelos chegaram a **5,31 min/km**. A conta está certa (112 ÷ 21,1), mas um corredor fala em **5:18 por km** (0,31 de minuto ≈ 18 segundos).
- **Por que importa:** avaliar IA não é só "a conta fecha?", é "**a resposta serve para quem perguntou?**". O gabarito do teste precisa refletir o uso real.
- **Tema:** avaliação · produto.
- **Explique em uma frase:** "Uma resposta tecnicamente certa e inútil para o usuário ainda é uma resposta ruim."

## 10. O modelo de código no VS Code

- **O que fizemos:** preparamos a configuração da extensão **Continue** para usar o `qwen2.5-coder:3b` (`~/.continue/config.yaml`). Você escreveu `def calcular_pace(km, minutos):`, e a função apareceu completa.
- **Correção de 03/12/2026:** achamos que o modelo local tinha respondido. Os logs mostraram que foi o **GitHub Copilot**, na nuvem: o Ollama não recebeu nenhum pedido de autocompletar naquele dia. No mesmo dia, instalamos o Continue no servidor e refizemos o teste: em `def somar(a, b):`, o modelo local completou `return a + b`, confirmado pelos logs. A história completa está na [aula 07](aula-07-tratando-riscos.md).
- **Por que um modelo de código:** modelos como o `qwen2.5-coder` são treinados para **preencher o meio** (*fill-in-the-middle*): eles olham o código antes **e depois** do cursor. Para autocompletar, isso importa mais do que conversar bem. E, quando é local, funciona sem internet e nenhum código sai da máquina.
  Desligamos o **Tabnine** no teste porque dois autocompletares disputam a mesma sugestão.
- **O que vimos:**
  - A documentação veio **em espanhol**: nada no arquivo dizia o idioma, e o modelo escolheu um.
  - A função devolve 5,31, não 5:18: o **mesmo problema de formato** do teste, agora num modelo da nuvem. Modelo maior também não adivinha o formato que você não pediu.
- **Tema:** IA aplicada a código · contexto.
- **Explique em uma frase:** "O assistente de código acerta a estrutura, mas o que eu não especifico, ele decide por mim; e só o log me diz se ele roda na minha máquina ou na nuvem."

---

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

**Desafio:** acrescente uma 6ª pergunta em `scripts/perguntas-fase1.json`, com o seu próprio gabarito, e rode de novo.

## Como seria numa empresa
Este teste é uma versão pequena de uma **avaliação de modelos** (*evals*):
- centenas de casos com gabarito, rodados automaticamente a cada troca de modelo, de prompt ou de versão;
- medindo **qualidade, velocidade e custo** juntos;
- casos de "armadilha" (perguntas sem resposta, dados ausentes) de propósito.

Sem isso, trocar de modelo é chute. Em Product Ops, **definir o que é "resposta boa"** (o gabarito) é trabalho de produto, não só de engenharia.

## Teste-se
1. Em uma frase: o que um LLM faz?
2. Por que o modelo inventou o resumo de um livro que não existe?
3. Por que o `qwen3:4b` foi cerca de 3 vezes mais lento que os outros?
4. Por que "pensar" não impediu o `qwen3` de inventar o livro?
5. Qual temperatura você usaria num assistente que responde sobre documentos? Por quê?
6. Por que o modelo errou a contagem de letras em "abacaxi"?

<details><summary>Respostas</summary>

1. Prevê o próximo pedaço de texto mais provável, repetidas vezes.
2. Porque, diante do pedido, o texto mais provável é um resumo. Ele não tem como conferir fatos; só completa padrões.
3. Porque não coube inteiro nos 4 GB da placa de vídeo: 14% rodou no processador, e o conjunto anda no ritmo da parte mais lenta.
4. Porque o raciocínio usa o mesmo conhecimento do modelo. Pensar melhora a lógica, mas não cria um fato que ele não tem.
5. Baixa (perto de 0): é uma tarefa com resposta certa, e você quer consistência, não criatividade.
6. Porque ele lê tokens (pedaços de palavra), não letras.
</details>
