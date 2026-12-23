# Aula 05 · As decisões do projeto

**Nível:** Intermediário · **Antes desta:** [aula 02](aula-02-seguranca-primeiro.md) · **Depois:** [aula 06](aula-06-saif-seguranca-de-ia.md)

**Objetivo da aula:** entender as escolhas de estratégia, custo e governança que guiam todas as fases, e saber defendê-las.

**Contexto:** antes de instalar qualquer coisa, planejamos (o `PLANO.md`). Esta aula explica as decisões desse plano. Em projetos de IA, as decisões de **dados, custo e risco** costumam pesar mais que a escolha do modelo, e são o terreno de Product Ops.

No restaurante da aula 00, esta aula é a **gerência**: quanto gastar, o que pode sair pela porta e como anotar o que se decidiu.

---

## 1. O laboratório é a prática do estudo, não mais uma prioridade

- **O que é:** o projeto usa o mesmo tempo do estudo: o bloco das 5h, em pedaços de 25 min. Cada fase acompanha um curso (T1b, T1c, Automatizando, AI-901). Numa semana ruim, vira a versão mínima (1 bloco), sem cancelar.
- **No dia a dia:** quem aprende a cozinhar assistindo à aula e cozinhando o jantar do mesmo dia. Não é uma tarefa a mais: o jantar já ia existir.
  - **Onde a comparação falha:** o jantar tem hora marcada. A fase pode escorregar, e por isso existe a versão mínima.
- **Por que:** um projeto novo competindo com o estudo viraria uma 4ª prioridade, e você trabalha com no máximo 3. Juntos, o curso dá a teoria e o laboratório dá a prática.
- **Como:** a fase e o curso andam em par no `PLANO.md`.
- **Tema:** gestão de foco · aprendizado ativo.
- **Explique em uma frase:** "O laboratório é onde aplico o que estudo; não é um projeto a mais, é o mesmo estudo com as mãos."

## 2. Cada fase tem um "pronto quando"

- **O que é:** um critério de término, escrito **antes** de começar. Depois que ele é cumprido, não se volta a polir: as melhorias vão para uma fila.
- **No dia a dia:** a lista do mercado. Quando os itens estão no carrinho, você paga e sai, mesmo passando por uma prateleira interessante.
  - **Onde a comparação falha:** a lista é óbvia de conferir. Um "pronto" mal escrito ("melhorar o chat") não tem como marcar.
- **Por que:** sem critério, sempre dá para melhorar mais um pouco, e a fase nunca termina. O critério também mostra o progresso.
- **Como:** na Fase 1, o pronto era "explicar com o próprio teste por que o modelo erra" mais "autocompletar funcionando".
- **Tema:** gestão de produto · *definition of done*.
- **Explique em uma frase:** "Defino antes de começar o que é 'terminado', para não cair no polimento infinito."

## 3. Assinatura × API: o conceito mais importante para o orçamento

- **O que é:** duas formas de pagar pelo mesmo tipo de modelo.
  - **Assinatura** (Claude, Google AI Pro): **você** usando o modelo numa tela (chat, Claude Code, app Gemini, Antigravity). Preço fixo, com limites de uso.
  - **API:** **o seu código** chamando o modelo. Cobrada **por token**, à parte.
- **No dia a dia:** a assinatura é o bufê de preço fixo, para você comer no salão. A API é o pedido por peso, para viagem: quanto mais leva, mais paga.
  - **Onde a comparação falha:** no balcão você vê o prato enchendo. Um programa pede sozinho, sem ninguém olhando.
- **Por que:** confundir as duas é o jeito mais comum de levar um susto na fatura. Um script em repetição chamando a API pode gastar em minutos o que a assinatura cobriria num mês.
- **Como:** neste projeto, o Claude Code e o Antigravity são assinatura; o gateway (seção 4) é o que chama por API.
- **Tema:** custo de IA · modelo de cobrança.
- **Explique em uma frase:** "Assinatura é para quando eu uso; API é para quando o meu código usa, e é paga por pedaço de texto."

## 4. Gasto R$ 0, sem cartão ([ADR-007](../decisoes/ADR-007-nuvem-sem-cartao.md))

- **O que é:** nenhum cartão cadastrado e nenhum gasto. A nuvem entra só por planos gratuitos (Gemini pelo AI Studio, GPT-OSS pelo Groq), e só com dado público. O plano original previa API paga a partir da Fase 3, com teto pré-pago de US$ 25/mês; isso mudou na própria Fase 3. Se um dia entrar cartão, o teto é decidido em reais, com a regra das 24h.
- **No dia a dia:** sair de casa só com o dinheiro da passagem. Não há promessa de autocontrole envolvida: não há como gastar mais.
  - **Onde a comparação falha:** sem dinheiro você volta a pé. Sem cartão, o plano gratuito apenas para de responder ao bater no limite.
- **Por que:**
  - Os modelos locais e os planos gratuitos cobrem o que as fases pedem. Não faz sentido pagar antes de precisar.
  - **Sem cartão, não existe fatura surpresa.** É um controle mais forte que qualquer teto.
  - Plano gratuito tem outro preço: em alguns, os dados podem ser usados para treino. Por isso, nuvem só com dado público.
- **Como:** **defesa em camadas** (várias proteções, uma atrás da outra): sem cartão, o limite do próprio fornecedor e, no **gateway** (a porta única dos modelos, aula 00), só **nomes lógicos** (o código pede "nuvem-publica", e o gateway decide qual modelo é) e teto de 1024 tokens por resposta (aula 11).
- **Tema:** FinOps (cuidar do custo da tecnologia) · governança de custo.
- **Explique em uma frase:** "Só pago quando o projeto exigir, e sem cartão o pior caso de custo é zero; a nuvem gratuita só recebe dado público."

## 5. Dado sensível só passa por modelo local

- **O que é:** tudo o que vem do segundo cérebro (pasta privada) (finanças, saúde, diário) é **sensível** e só pode passar pelo Ollama, na sua máquina. Nunca por uma API na nuvem.
- **No dia a dia:** o extrato do banco você lê em casa. Não entrega a um atendente de uma loja para ele resumir.
  - **Onde a comparação falha:** o atendente esquece. Um texto enviado a um servidor pode ficar guardado.
- **Por que:**
  - Ao mandar um texto para uma API, ele sai do seu controle: passa por servidores de terceiros, pode ficar em log e, em planos gratuitos, pode ser usado para treinar modelos.
  - **Classificar o dado antes** de decidir para onde ele vai é o centro da **LGPD** (a lei brasileira de proteção de dados) e da governança de IA.
  - É o mesmo problema que um banco enfrenta com dados de clientes.
- **Como:** desde a Fase 3, o gateway **recusa** mandar dado marcado `sensivel` para a nuvem, e um teste prova isso (`scripts/testar_sensivel.py`).
  - **Ajuste de 01/12/2026 ([ADR-003](../decisoes/ADR-003-claude-code-no-segundo-cerebro.md)):** a regra vale sem exceção para o que é **automatizado** (RAG, API, gateway, MCP). O uso interativo do Claude Code no segundo cérebro é um risco aceito, com controles. O porquê está na [aula 07](aula-07-tratando-riscos.md).
- **Tema:** governança de dados · LGPD · privacidade.
- **Explique em uma frase:** "Classifico o dado antes de escolher o modelo: dado sensível não sai da máquina no que é automatizado, e o sistema recusa se alguém tentar."

## 6. O atalho da assinatura: MCP (Fase 4)

- **O que é:** **MCP** (*Model Context Protocol*) é um padrão aberto para ligar ferramentas a assistentes de IA. Um **servidor MCP** é o programa que oferece a ferramenta. O nosso oferece "buscar no meu RAG".
- **No dia a dia:** a tomada padrão. Você faz o plugue uma vez e ele serve em qualquer parede compatível.
  - **Onde a comparação falha:** a tomada só passa energia. Pelo MCP passam textos, e um texto pode carregar ordens escondidas (aula 10).
- **Por que:** as ferramentas que a assinatura já paga passam a usar o **seu** RAG sem custo de API. O atalho funciona num sentido só: a ferramenta assinada chama o seu código. O contrário é API, e é pago.
- **Como:** na Fase 4 ([aula 10](aula-10-agentes-mcp.md)) ligamos o servidor ao Claude Code e ao Antigravity. Pelo MCP, trechos do RAG vão para uma ferramenta na nuvem, então **nessa ponte só passam documentos públicos**. O segundo cérebro é consultado só pelo Open WebUI, com modelo local.
- **Tema:** agentes · integração · custo.
- **Explique em uma frase:** "Ligo o meu conhecimento às ferramentas que já pago por um padrão aberto, mas só com documentos públicos."

## 7. Nada de "pontes" não oficiais

- **O que é:** há projetos de terceiros que fazem a assinatura funcionar como se fosse API (por exemplo, "antigravity-connector"). Não usamos.
- **No dia a dia:** o "gato" de TV a cabo. Funciona e economiza, até a operadora cortar o serviço e a conta junto.
  - **Onde a comparação falha:** aqui o que se perde pode ser muito maior que o serviço economizado.
- **Por que:** provavelmente violam os termos de uso. O risco é perder a conta Google, onde estão o Drive com os backups e o Gmail. A economia não paga esse risco.
- **Como:** o que precisa de API usa a API oficial, nos planos gratuitos.
- **Tema:** risco · termos de uso.
- **Explique em uma frase:** "Não arrisco uma conta de que dependo para economizar no custo de API."

## 8. Registrar para aprender: ADR, diário e laboratório

- **O que é:** quatro lugares, cada um com uma pergunta.
  - **ADR** (`decisoes/`): por que decidimos assim (aula 02).
  - **Diário** (`diario/`): o que foi feito, aprendido e deu errado em cada fase, e como seria numa empresa.
  - **Conceitos** (`conceitos/`): notas de estudo ligadas aos testes.
  - **Laboratório** (`laboratorio/`): as aulas para estudar e explicar.
- **No dia a dia:** o caderno de receitas com anotações na margem: "menos sal", "queimou em 200 graus". Na próxima vez você não repete o erro.
  - **Onde a comparação falha:** a anotação é para você. Estes registros também servem para mostrar a outra pessoa.
- **Por que:** construir sem registrar vira experiência esquecida. Registrada, ela vira **material de estudo, de entrevista e de portfólio**.
- **Como:** cada fase fecha com o diário, a aula e as ADRs do que foi decidido.
- **Tema:** aprendizado · documentação.
- **Explique em uma frase:** "Cada fase deixa a decisão, o aprendizado e a aula, para eu conseguir explicar depois, e não só lembrar que fiz."

## 9. A série no LinkedIn

- **O que é:** um post por fase, contando o que foi feito, aprendido, o que deu errado e o próximo passo.
- **No dia a dia:** explicar o seu trabalho no almoço de família. Se a tia entendeu, você entendeu.
  - **Onde a comparação falha:** no almoço dá para corrigir na hora. O post publicado fica.
- **Por que:** explicar para quem não é técnico é a prova de que você entendeu, e torna o aprendizado visível para a carreira.
- **Como:** ao fechar a fase, um resumo vai para a sessão Marca Pessoal, que escreve o post. Você aprova antes de publicar. Não entram dados do segundo cérebro nem detalhes de segurança do servidor.
- **Tema:** marca pessoal · comunicação.
- **Explique em uma frase:** "Se consigo explicar para quem não é técnico, aprendi; e publicar mostra o caminho, não só o resultado."

---

## Como seria numa empresa
As mesmas decisões, com outros nomes:
- **classificação de dados** e política de uso de IA (o que pode ir para qual modelo);
- **FinOps** com orçamento por time e alerta de gasto;
- **comitê de arquitetura** com ADRs;
- **avaliação de fornecedor** antes de adotar uma ferramenta (termos de uso, onde o dado fica).

Em Product Ops e governança de IA, **esta aula é o seu trabalho**.

## Teste-se
1. Por que um script pode gerar uma fatura grande mesmo com a assinatura paga?
2. Por que "sem cartão" é um controle de custo mais forte que um teto?
3. Por que o MCP só pode levar documentos públicos?
4. Qual é o primeiro passo antes de decidir para qual modelo um dado vai?
5. Por que escrever o "pronto quando" antes de começar a fase?

<details><summary>Respostas</summary>

1. Porque o código usa a **API**, que é cobrada por token e à parte da assinatura.
2. Porque um teto pode falhar ou ser mal configurado; sem cartão, o fornecedor não tem como cobrar. O pior caso de custo é zero.
3. Porque o MCP entrega os trechos a uma ferramenta que roda na nuvem; dado sensível sairia da máquina.
4. Classificar o dado (público ou sensível).
5. Para saber quando parar e não cair no polimento infinito.
</details>
