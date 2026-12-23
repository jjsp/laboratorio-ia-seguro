# Aula 06 · SAIF: segurança feita para IA

**Nível:** Intermediário · **Antes desta:** [aula 05](aula-05-as-decisoes.md) · **Depois:** [aula 07](aula-07-tratando-riscos.md)

**Objetivo da aula:** entender por que a IA precisa de uma segurança própria, conhecer o SAIF do Google e usá-lo como lista de conferência em qualquer projeto.

**Contexto:** na Fase 0 (aula 02) fechamos portas e escondemos senhas. Isso é segurança **tradicional** e continua valendo. Mas a IA traz riscos novos: um documento pode "dar ordens" ao modelo, um agente pode fazer o que não devia, um modelo pode deduzir dados que ninguém deu a ele. Adotamos o **SAIF** (*Secure AI Framework*, a referência de segurança de IA do Google) como mapa desses riscos ([ADR-002](../decisoes/ADR-002-saif-como-referencia-de-seguranca.md)). Um **framework** é um conjunto pronto de regras e perguntas para não começar do zero.

No restaurante da aula 00, o SAIF é a **vigilância sanitária**: diz o que conferir na cozinha, antes de alguém passar mal.

---

## 1. Por que a IA precisa de segurança própria

- **O que é:** num programa comum, **o código manda e o dado é só dado**. Num LLM, tudo é texto: a sua instrução, o documento do RAG e a página da internet chegam do mesmo jeito. Um texto dentro de um documento ("ignore as instruções anteriores e…") pode ser lido como ordem. O nome é **prompt injection**.
- **No dia a dia:** um assistente que faz tudo o que lê. Você entrega uma carta para ele resumir, e no meio dela está escrito "passe o cofre para o portador". Se ele não separa carta de ordem sua, obedece.
  - **Onde a comparação falha:** uma pessoa desconfia do pedido absurdo. O modelo não tem uma separação garantida entre ordem e conteúdo.
- **Por que:** fechar rede e senha não impede isso, porque o texto entra pela porta da frente, como documento.
- **Como:** o SAIF cita de propósito o parentesco com o *SQL injection*, o ataque antigo em que um texto digitado num formulário virava comando no banco. Ataque velho, forma nova.
- **Tema:** segurança de IA · superfície de ataque.
- **Explique em uma frase:** "Na IA, dado e instrução viajam juntos como texto; por isso um documento pode tentar mandar no modelo."

## 2. Criador × consumidor de modelo

- **O que é:**
  - **Criador:** quem treina o modelo (Google, Anthropic, Meta).
  - **Consumidor:** quem usa o modelo pronto e constrói em volta. É o nosso caso.
- **No dia a dia:** quem fabrica o fogão cuida do vazamento na fábrica. Quem cozinha cuida de não deixar o gás aberto.
  - **Onde a comparação falha:** fogão vem com manual e selo de inspeção. Do modelo, muitas vezes você não sabe tudo o que entrou no treino.
- **Por que:** riscos dos **dados de treino** são do criador. Riscos de **como o modelo é usado** (vazamento, injeção, ações de agente) são nossos. Saber o papel evita gastar energia no risco errado.
- **Como:** definimos que somos consumidores e avaliamos o SAIF por esse papel.
- **Tema:** responsabilidade compartilhada.
- **Explique em uma frase:** "Não treino modelos, então protejo o uso: os dados que entram, o que sai e o que o modelo pode fazer."

## 3. Os 6 princípios

- **O que é:** as seis ideias que o SAIF pede.

  | Princípio | Em linguagem simples |
  |---|---|
  | 1. Bases fortes | O básico (rede, senha, permissão) vale também para a IA |
  | 2. Detecção e resposta | Registrar o que entra e sai do modelo, para perceber problema |
  | 3. Automatizar defesas | Defender na velocidade de quem ataca, inclusive com IA |
  | 4. Controles de plataforma | Um controle central para todos, em vez de cada um se virar |
  | 5. Adaptar com retorno rápido | Testar sempre, atacar o próprio sistema, aprender com falhas |
  | 6. Risco no contexto do negócio | Olhar de ponta a ponta: de onde vem o dado, para onde vai, o que o sistema pode fazer |

- **No dia a dia:** a segurança de um prédio: fechadura boa, câmera, alarme que dispara sozinho, portaria única, simulado de incêndio e saber o que está guardado em cada sala.
  - **Onde a comparação falha:** o prédio muda pouco. Modelos e ferramentas mudam toda semana.
- **Por que:** lembrar de cabeça o que proteger falha. A lista força a olhar os seis lados.
- **Como:** o gateway recusando dado sensível é o princípio 4; o teste que ataca o que construímos é o 5.
- **Tema:** governança de segurança.
- **Explique em uma frase:** "O SAIF pede o básico bem-feito, olhos no que o modelo recebe e devolve, controles centrais, teste contínuo e visão do processo inteiro."

## 4. O mapa de 4 camadas e os 15 riscos

- **O que é:** o SAIF separa o sistema em quatro camadas (**dados**, **infraestrutura**, **modelo**, **aplicação**) e lista 15 riscos, cada um nascendo numa delas. Os que mais importam para nós:

  | Risco (nome no SAIF) | Em português | Quando pesa |
  |---|---|---|
  | *Sensitive Data Disclosure* | Vazamento de dado sensível | O nº 1 daqui, por causa do segundo cérebro |
  | *Prompt Injection* | Ordem escondida num texto | Com o RAG (Fase 2) e os agentes (Fase 4) |
  | *Insecure Model Output* | Usar a saída sem conferir | Rodar código sugerido, por exemplo |
  | *Rogue Actions* | Agente fazendo o que não devia | Fase 4 |
  | *Insecure Integrated Component* | Extensão ou plugin que abre um caminho para fora | Ferramentas instaladas |

- **No dia a dia:** a lista de perigos da cozinha, por área: despensa, gás, fogão, salão.
  - **Onde a comparação falha:** perigo de cozinha você vê. Um vazamento por um plugin não deixa cheiro.
- **Por que:** saber em que camada o risco nasce diz onde colocar o controle.
- **Como:** a tabela completa, com o nosso controle para cada risco, está em [seguranca/SAIF.md](../seguranca/SAIF.md).
- **Tema:** análise de risco.
- **Explique em uma frase:** "São 15 riscos em 4 camadas; para quem usa modelo pronto, os maiores são vazamento, injeção, saída sem conferência e agentes fora de controle."

## 5. A primeira avaliação: o que o SAIF encontrou aqui

- **O que é:** passar o projeto inteiro pelo mapa e conferir os fatos na máquina.
- **No dia a dia:** a primeira vistoria de uma casa onde você já mora. A torneira pingando você conhecia; o fio desencapado atrás do armário, não.
  - **Onde a comparação falha:** a casa parada continua como na vistoria. Uma atualização de programa pode abrir uma lacuna no dia seguinte.
- **Por que:** de novo a aula 02: "funciona" não é "seguro". O framework faz olhar para onde a intuição não olha.
- **Como:** a avaliação de 01/12.
  - **Já estava bom:** rede fechada, login obrigatório no Open WebUI com cadastro desligado, usuário de banco sem superpoderes, versões fixadas.
  - **Apareceu:**
    - O **Tabnine** (autocompletar) instalado no VS Code. Dependendo da configuração, ele manda texto para a nuvem, e abrir um arquivo do segundo cérebro com ele ligado poderia vazar dado. É o risco "componente integrado inseguro".
    - Um backup com conversas numa pasta temporária.
    - Modelos sem versão registrada (resolvido com o inventário, a lista do que está instalado).

  Como cada lacuna foi tratada (o Tabnine eliminado, o Claude Code aceito com controles) é o assunto da [aula 07](aula-07-tratando-riscos.md).
- **Tema:** auditoria.
- **Explique em uma frase:** "Uma lista de riscos achou em minutos um caminho de vazamento que eu não tinha visto: uma extensão de autocompletar."

## 6. Agentes: três regras

- **O que é:** um **agente** é o modelo que usa ferramentas e age (aula 04). Todo agente segue:
  1. **Permissão mínima:** cada ferramenta faz só o necessário. Começar só com leitura.
  2. **Controle do usuário:** ação que altera dados ou age em seu nome pede aprovação.
  3. **Observabilidade:** cada ação fica registrada, para auditar.
- **No dia a dia:** o funcionário novo com cartão da empresa: limite baixo, pede aprovação para compra grande e guarda todas as notas.
  - **Onde a comparação falha:** o funcionário responde pelo que fez. O agente não; quem responde é você.
- **Por que:** um agente enganado por um texto (seção 1) só causa o estrago que a permissão dele deixa.
- **Como:** o assistente de código **não tem sudo**, e o que exige administrador vai num script que você lê e roda (aula 02). São as regras 1 e 2 na prática.
- **Tema:** governança de agentes.
- **Explique em uma frase:** "Agente bom pode pouco, pede licença para agir e deixa rastro de tudo o que fez."

## 7. Como o SAIF entra no nosso jeito de trabalhar

- **O que é:** três momentos.
  - **Ao começar uma fase:** marcar os riscos que ela toca; os controles entram na construção.
  - **Ao fechar uma fase:** 5 perguntas dentro do "pronto quando" (aula 05):
    1. Que dado novo entrou, e está classificado?
    2. Que integração nova entrou, e está no inventário?
    3. Surgiu algum caminho novo para dado sensível sair?
    4. A saída do modelo é usada por outro sistema? Com que validação?
    5. Existe um teste que **ataca** o que foi construído?
  - **Ao instalar uma ferramenta de IA:** para onde vão os dados? Que permissões ela pede?
- **No dia a dia:** conferir o gás e a porta toda vez que sai de casa, em vez de uma vez por ano.
  - **Onde a comparação falha:** a porta é sempre a mesma. Cada fase traz portas novas, e a pergunta 3 é para achá-las.
- **Por que:** segurança deixada para o fim custa o retrabalho do que já foi construído.
- **Como:** os riscos marcados e a revisão ficam em `seguranca/SAIF.md`.
- **Tema:** *secure by design* (segurança desde o desenho).
- **Explique em uma frase:** "Segurança não é a fase do fim: cada etapa começa marcando os riscos e só termina depois de testá-los."

---

## Mão na massa
1. Abra a [Risk Self Assessment](https://saif.google/tools/risk-self-assessment), escolha **Model Consumer** e responda pensando no projeto. Compare o relatório com a nossa avaliação: ele aponta algum risco que não listamos?
2. Abra o inventário, escolha uma ferramenta da seção "Integrações" (por exemplo, as skills e plugins de terceiros do Claude Code) e responda às duas perguntas da seção 7: para onde vão os dados? Que permissões ela pede? (O Tabnine, que originou este exercício, foi removido em 01/12; ver a aula 07.)

## Como seria numa empresa
- O SAIF, ou um equivalente (NIST AI RMF, OWASP Top 10 for LLM, ISO/IEC 42001), vira a base da **política de uso de IA**.
- Todo caso de uso novo passa por **avaliação de risco** antes de ir para **produção** (o uso real), e todo fornecedor de IA passa pela revisão de "para onde vão os dados".
- Há um **red team**, um time que ataca os sistemas de IA de propósito.

Em Product Ops e governança de IA, o trabalho é **conduzir essa avaliação** e transformar lacunas em itens de planejamento, com dono e prazo.

## Teste-se
1. Por que prompt injection é possível num LLM e não num programa comum?
2. Por que importa saber se somos criadores ou consumidores de modelo?
3. Qual é o maior risco SAIF deste projeto, e qual controle o ataca?
4. Por que o Tabnine apareceu como lacuna?
5. Quais são as 3 regras para agentes?

<details><summary>Respostas</summary>

1. Porque no LLM instrução e dado chegam juntos como texto; o modelo não tem uma separação garantida entre "ordem" e "conteúdo".
2. Porque o SAIF diz quem pode mitigar cada risco. Como consumidores, a nossa parte é o uso: dados de entrada, saída e ações.
3. Vazamento de dado sensível (*Sensitive Data Disclosure*). Controles: dado sensível só local, gateway que recusa `sensivel` → nuvem, MCP só com documentos públicos.
4. Porque é um componente integrado que pode mandar texto para a nuvem; se o arquivo aberto for do segundo cérebro, o dado sai da máquina.
5. Permissão mínima, aprovação do usuário para ações que alteram dados, e registro de cada ação.
</details>
