# Aula 05 · As decisões do projeto

**Objetivo da aula:** entender as escolhas de estratégia, custo e governança que guiam todas as fases, e saber defendê-las.

**Contexto:** antes de instalar qualquer coisa, planejamos (o `PLANO.md`). Esta aula explica as decisões desse plano. Em projetos de IA, as decisões de **dados, custo e risco** costumam importar mais que a escolha do modelo, e são exatamente o terreno de Product Ops.

---

## 1. O laboratório é a prática do estudo, não mais uma prioridade

- **O que decidimos:** o projeto usa o bloco de estudo das 5h, em pedaços de 25 min, e cada fase acompanha um curso (T1b, T1c, Automatizando, AI-901). Numa semana ruim, vira a versão mínima (1 bloco), sem cancelar.
- **Por que:** um projeto novo competindo com o estudo viraria uma 4ª prioridade, e você trabalha com no máximo 3. Juntando os dois, o curso dá a teoria e o laboratório dá a prática.
- **Tema:** gestão de foco · aprendizado ativo.
- **Explique em uma frase:** "O laboratório é onde aplico o que estudo; não é um projeto a mais, é o mesmo estudo com as mãos."

## 2. Cada fase tem um "pronto quando"

- **O que decidimos:** toda fase tem um critério de pronto escrito **antes** de começar (ex.: Fase 1 = "explicar com o próprio teste por que o modelo erra" + "autocompletar funcionando"). Depois do pronto, não se volta a polir: melhorias vão para uma fila.
- **Por que:** sem critério, sempre dá para melhorar mais um pouco, e a fase nunca termina. O critério também é o que mostra o progresso.
- **Tema:** gestão de produto · definição de pronto (*definition of done*).
- **Explique em uma frase:** "Defino antes de começar o que é 'terminado', para não cair no polimento infinito."

## 3. Assinatura × API: o conceito mais importante para o orçamento

- **O que entendemos:**
  - **Assinatura** (Claude, Google AI Pro) = **você** usando o modelo numa interface (chat, Claude Code, app Gemini, Antigravity). Preço fixo, com limites de uso.
  - **API** = **o seu código** chamando o modelo. Cobrada **por token**, à parte.
- **Por que importa:** confundir as duas é o jeito mais comum de levar um susto na fatura. Um script em loop chamando a API pode gastar em minutos o que a assinatura cobriria num mês.
- **Tema:** custo de IA · modelo de cobrança.
- **Explique em uma frase:** "Assinatura é para quando eu uso; API é para quando o meu código usa, e é paga por pedaço de texto."

## 4. Teto de US$ 25/mês, só a partir da Fase 3

- **O que decidimos:** gasto com API só a partir da Fase 3 (jan/2027), com teto rígido de US$ 25/mês: crédito pré-pago, **sem recarga automática**, teto no console e no gateway. Antes de ativar, vale a regra das 24h, e a linha entra no orçamento.
- **Por que:**
  - As Fases 0–2 rodam inteiras com modelos locais (custo zero). Não faz sentido pagar antes de precisar.
  - Pré-pago sem recarga = o pior caso é perder US$ 25, nunca uma surpresa.
  - O teto em dois lugares (console + gateway) é **defesa em camadas**: se um falhar, o outro segura.
- **Tema:** FinOps · governança de custo.
- **Explique em uma frase:** "Só pago API quando o projeto exige, com teto rígido e pré-pago, então o pior caso é conhecido antes de começar."

## 5. Dado sensível só passa por modelo local

- **O que decidimos:** tudo o que vem do segundo cérebro (pasta privada) (finanças, saúde, diário) é **sensível** e só pode passar pelo Ollama, na sua máquina. Nunca por uma API na nuvem.
  Na Fase 3, o gateway vai **recusar** mandar dado marcado `sensivel` para a nuvem, e um teste vai provar isso.
  **Ajuste de 01/12/2026 ([ADR-003](../decisoes/ADR-003-claude-code-no-segundo-cerebro.md)):** a regra vale sem exceção para o que é **automatizado** (RAG, API, gateway, MCP). O uso interativo do Claude Code no segundo cérebro é um risco aceito, com controles. O porquê está na [aula 07](aula-07-tratando-riscos.md).
- **Por que:**
  - Ao mandar um texto para uma API, ele sai do seu controle: passa por servidores de terceiros, pode ficar em log e, em camadas gratuitas, pode até ser usado para treinar modelos.
  - **Classificar o dado antes** de decidir para onde ele vai é o centro da LGPD e da governança de IA.
  - É o mesmo problema que um banco enfrenta com dados de clientes.
- **Tema:** governança de dados · LGPD · privacidade.
- **Explique em uma frase:** "Classifico o dado antes de escolher o modelo: dado sensível nunca sai da máquina, e o sistema recusa se alguém tentar."

## 6. O atalho da assinatura: MCP (Fase 4)

- **O que planejamos:** um **servidor MCP** próprio, com a ferramenta "buscar no meu RAG", usado pelo Claude Code e pelo Antigravity.
- **O que é MCP:** *Model Context Protocol*, um padrão aberto para conectar ferramentas a assistentes de IA. Funciona como uma tomada universal: você escreve a ferramenta uma vez, e qualquer assistente compatível a usa.
- **Por que:** as ferramentas que a assinatura já paga passam a usar o **seu** RAG sem custo de API. O atalho funciona num sentido só: a ferramenta assinada chama o seu código. O contrário é API, e é pago.
- **O limite de segurança:** pelo MCP, trechos do RAG vão para uma ferramenta na nuvem. Por isso, **nessa ponte só passam documentos públicos**. O segundo cérebro é consultado só pelo Open WebUI, com modelo local.
- **Tema:** agentes · integração · custo.
- **Explique em uma frase:** "Conecto o meu conhecimento às ferramentas que já pago por um padrão aberto, mas só com documentos públicos."

## 7. Nada de "pontes" não oficiais

- **O que decidimos:** não usar projetos não oficiais que transformam a assinatura em API (ex.: "antigravity-connector").
- **Por que:** provavelmente violam os termos de uso. O risco é perder a conta Google, onde estão o Drive com os backups e o Gmail. Economizar alguns dólares não paga esse risco.
- **Tema:** risco · conformidade com termos de uso.
- **Explique em uma frase:** "Não arrisco uma conta de que dependo para economizar no custo de API."

## 8. Registrar para aprender: ADR, diário e laboratório

- **O que fazemos:**
  - **ADR** (`decisoes/`): o porquê de cada decisão de arquitetura.
  - **Diário** (`diario/`): uma página por fase, com o que foi feito, o que aprendi, o que deu errado e como seria numa empresa.
  - **Conceitos** (`conceitos/`): notas de estudo ligadas aos testes.
  - **Laboratório** (`laboratorio/`): as aulas para estudar e explicar.
- **Por que:** construir sem registrar vira uma experiência que se esquece. Registrar transforma a experiência em **material de estudo, de entrevista e de portfólio**.
- **Tema:** aprendizado · documentação.
- **Explique em uma frase:** "Cada fase deixa três rastros: a decisão, o aprendizado e a aula, para eu conseguir explicar depois, e não só lembrar que fiz."

## 9. A série no LinkedIn

- **O que fazemos:** ao fechar cada fase, um resumo simples (feito, aprendido, deu errado, próximo passo) vai para a sessão Marca Pessoal, que escreve o post. Você aprova antes de publicar. Nunca entram dados do segundo cérebro nem detalhes de segurança do servidor.
- **Por que:** explicar para não técnicos é a prova final de que você entendeu. E torna o aprendizado visível para a carreira.
- **Tema:** marca pessoal · comunicação.
- **Explique em uma frase:** "Se consigo explicar para quem não é técnico, aprendi; e publicar mostra o caminho, não só o resultado."

---

## Como seria numa empresa
As mesmas decisões, com outros nomes:
- **Classificação de dados** e política de uso de IA (o que pode ir para qual modelo);
- **FinOps** com orçamento por time e alerta de gasto;
- **Comitê de arquitetura** com ADRs;
- **Avaliação de fornecedor** antes de adotar uma ferramenta (termos de uso, onde o dado fica).

Em Product Ops / governança de IA, **esta aula é o seu trabalho**.

## Teste-se
1. Por que um script pode gerar uma fatura grande mesmo com a assinatura paga?
2. Por que o teto de gasto fica em dois lugares?
3. Por que o MCP só pode levar documentos públicos?
4. Qual é o primeiro passo antes de decidir para qual modelo um dado vai?
5. Por que escrever o "pronto quando" antes de começar a fase?

<details><summary>Respostas</summary>

1. Porque o código usa a **API**, que é cobrada por token e à parte da assinatura.
2. Defesa em camadas: se o controle do gateway falhar, o do console segura (e vice-versa).
3. Porque o MCP entrega os trechos a uma ferramenta que roda na nuvem; dado sensível sairia da máquina.
4. Classificar o dado (público ou sensível).
5. Para saber quando parar e não cair no polimento infinito.
</details>
