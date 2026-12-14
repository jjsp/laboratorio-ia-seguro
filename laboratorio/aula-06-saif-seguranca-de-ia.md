# Aula 06 · SAIF: segurança feita para IA

**Objetivo da aula:** entender por que a IA precisa de uma segurança própria, conhecer o SAIF do Google e saber usá-lo como checklist em qualquer projeto.

**Contexto:** na Fase 0 (aula 02), fechamos portas e escondemos senhas. Isso é segurança **tradicional**, e continua valendo. Mas a IA traz riscos novos: um documento pode "dar ordens" ao modelo, um agente pode fazer o que não devia, um modelo pode deduzir dados que ninguém deu a ele. Adotamos o SAIF como mapa para esses riscos ([ADR-002](../decisoes/ADR-002-saif-como-referencia-de-seguranca.md)).

---

## 1. Por que a IA precisa de segurança própria

- **O que mudou:** num programa comum, **código é instrução e dado é dado**. Num LLM, tudo é texto: a sua instrução, o documento do RAG e a página da internet chegam ao modelo do mesmo jeito.
- **Consequência:** um texto dentro de um documento ("ignore as instruções anteriores e…") pode ser lido como ordem. É o **prompt injection**, primo do antigo SQL injection, que o SAIF cita de propósito: ataque velho, forma nova.
- **Tema:** segurança de IA · superfície de ataque nova.
- **Explique em uma frase:** "Na IA, dado e instrução viajam juntos como texto; por isso um documento pode tentar mandar no modelo."

## 2. Criador × consumidor de modelo

- **O que fizemos:** definimos que somos **consumidores**. Usamos modelos prontos e construímos em volta deles.
- **Por que:** o SAIF diz quem pode mitigar cada risco. Riscos de **dados de treino** são do criador (Google, Anthropic, Meta). Riscos de **como o modelo é usado** (vazamento, injeção, ações de agente) são nossos. Saber o papel evita gastar energia no risco errado.
- **Tema:** responsabilidade compartilhada.
- **Explique em uma frase:** "Não treino modelos, então a minha parte é proteger como eles são usados: os dados que entram, o que sai e o que eles podem fazer."

## 3. Os 6 princípios

| Princípio | Em linguagem simples |
|---|---|
| 1. Bases fortes | O básico (rede, senha, permissão) vale também para a IA |
| 2. Detecção e resposta | Registrar o que entra e sai do modelo, para perceber problema |
| 3. Automatizar defesas | Defender na velocidade de quem ataca, inclusive com IA |
| 4. Controles de plataforma | Um controle central para todos, em vez de cada um se virar |
| 5. Adaptar com feedback rápido | Testar sempre, atacar o próprio sistema, aprender com falhas |
| 6. Risco no contexto do negócio | Olhar de ponta a ponta: de onde vem o dado, para onde vai, o que o sistema pode fazer |

- **Explique em uma frase:** "O SAIF pede o básico bem-feito, olhos no que o modelo recebe e devolve, controles centrais, teste contínuo e visão do processo inteiro."

## 4. O mapa de 4 camadas e os 15 riscos

- **As camadas:** **dados** → **infraestrutura** → **modelo** → **aplicação**. Cada risco nasce numa camada.
- **Os riscos que mais importam para nós:**
  - **Sensitive Data Disclosure** (vazamento de dado sensível): o nº 1 deste projeto, por causa do segundo cérebro;
  - **Prompt Injection**: entra com o RAG (Fase 2) e com os agentes (Fase 4);
  - **Insecure Model Output**: usar a saída do modelo sem conferir (ex.: rodar código sugerido);
  - **Rogue Actions**: agente fazendo o que não devia (Fase 4);
  - **Insecure Integrated Component**: uma extensão ou plugin que abre um caminho para fora.
- A tabela completa, com o nosso controle para cada risco, está em [seguranca/SAIF.md](../seguranca/SAIF.md).
- **Explique em uma frase:** "O SAIF lista 15 riscos em 4 camadas; para quem usa modelos prontos, os maiores são vazamento, injeção, saída sem conferência e agentes fora de controle."

## 5. A primeira avaliação: o que o SAIF encontrou aqui

- **O que fizemos:** passamos o projeto pelo mapa e conferimos os fatos na máquina (avaliação de 01/12).
- **O que já estava bom:** rede fechada, login obrigatório no Open WebUI com cadastro desligado, usuário de banco sem superpoderes, versões fixadas.
- **O que apareceu:**
  - O **Tabnine** está instalado no VS Code. Dependendo da configuração, ele manda texto para a nuvem, e abrir um arquivo do segundo cérebro com ele ligado poderia vazar dado. Ninguém tinha pensado nisso: **é exatamente o risco "componente integrado inseguro"**.
  - Um backup com conversas ficou numa pasta temporária.
  - Os modelos não tinham versão registrada (resolvido com o inventário).
- **Por que isso importa:** de novo a lição da aula 02: "funciona" não quer dizer "está seguro". Um framework faz você olhar para lugares que a intuição não olha.
- **Explique em uma frase:** "Um checklist de risco achou em minutos um caminho de vazamento que eu não tinha visto: uma extensão de autocompletar."
- **E depois?** Como cada lacuna foi tratada (o Tabnine eliminado, o Claude Code aceito com controles) é o assunto da [aula 07](aula-07-tratando-riscos.md).

## 6. Agentes: três regras

Para a Fase 4 em diante, todo agente segue os controles do SAIF:
1. **Permissão mínima:** cada ferramenta faz só o necessário. Começar só com leitura.
2. **Controle do usuário:** ação que altera dados ou age em seu nome pede aprovação.
3. **Observabilidade:** cada ação fica registrada, para auditar.

Você já viu isso funcionando aqui: o assistente de código **não tem sudo**, e o que exige administrador vai num script que você lê e roda (aula 02). É a regra 1 e a regra 2 na prática.

- **Explique em uma frase:** "Agente bom pode pouco, pede licença para agir e deixa rastro de tudo o que fez."

## 7. Como o SAIF entra no nosso jeito de trabalhar

- **Ao começar uma fase:** marcar os riscos que ela toca; os controles entram no "construir".
- **Ao fechar uma fase:** 5 perguntas no "pronto quando":
  1. Que dado novo entrou, e está classificado?
  2. Que integração nova entrou, e está no inventário?
  3. Surgiu algum caminho novo para dado sensível sair?
  4. A saída do modelo é usada por outro sistema? Com que validação?
  5. Existe um teste que **ataca** o que foi construído?
- **Ao instalar qualquer ferramenta de IA:** para onde vão os dados? Que permissões ela pede?
- **Tema:** governança · segurança no ciclo de desenvolvimento (*secure by design*).
- **Explique em uma frase:** "Segurança não é uma fase do fim: cada etapa começa marcando os riscos e só termina depois de testá-los."

---

## Mão na massa
1. Abra a [Risk Self Assessment](https://saif.google/tools/risk-self-assessment), escolha **Model Consumer** e responda pensando no projeto. Compare o relatório com a nossa avaliação: ele aponta algum risco que nós não listamos?
2. No VS Code, abra as configurações do Tabnine e descubra se ele usa modelo local ou na nuvem (lacuna L2).

## Como seria numa empresa
- O SAIF (ou um equivalente: NIST AI RMF, OWASP Top 10 for LLM, ISO/IEC 42001) vira a base da **política de uso de IA**.
- Todo caso de uso novo passa por uma **avaliação de risco** antes de ir para produção, e todo fornecedor de IA passa por uma revisão de "para onde vão os dados".
- Existe um **time de red team** que ataca os sistemas de IA de propósito.

Em Product Ops / governança de IA, **conduzir essa avaliação** e transformar lacunas em itens de roadmap, com dono e prazo, é exatamente o trabalho.

## Teste-se
1. Por que prompt injection é possível num LLM e não num programa comum?
2. Por que importa saber se somos criadores ou consumidores de modelo?
3. Qual é o maior risco SAIF deste projeto, e qual controle o ataca?
4. Por que o Tabnine apareceu como lacuna?
5. Quais são as 3 regras para agentes?

<details><summary>Respostas</summary>

1. Porque no LLM instrução e dado chegam juntos como texto; o modelo não tem uma separação garantida entre "ordem" e "conteúdo".
2. Porque o SAIF diz quem pode mitigar cada risco. Como consumidores, a nossa parte é o uso: dados de entrada, saída e ações.
3. Vazamento de dado sensível (Sensitive Data Disclosure). Controles: dado sensível só local, gateway que recusa `sensivel` → nuvem, MCP só com documentos públicos.
4. Porque é um componente integrado que pode mandar texto para a nuvem; se o arquivo aberto for do segundo cérebro, o dado sai da máquina.
5. Permissão mínima, aprovação do usuário para ações que alteram dados, e registro de cada ação.
</details>
