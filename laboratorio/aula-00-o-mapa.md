# Aula 00 · O mapa: o que é um "ecossistema de IA"

**Nível:** Iniciante · **Antes desta:** nenhuma · **Depois:** [aula 03](aula-03-o-llm-por-dentro.md)

**Objetivo da aula:** explicar o que é IA, nomear as peças de um sistema de IA e dizer onde cada coisa que fizemos se encaixa.

---

## Antes de começar: a comparação da aula

Pense num **restaurante**. Você senta, pede um prato e ele chega. Quem come vê o prato. Por trás há prédio, cozinheiro, garçom, livro de receitas, alguém organizando os pedidos, compras e controle do caixa. Um sistema de IA é assim: você vê a resposta, e por trás há várias peças. Vamos usar o restaurante até o fim.

---

## 1. O que é IA

- **O que é:** IA (inteligência artificial) é um programa que faz tarefas que antes pediam o julgamento de uma pessoa: entender uma frase, reconhecer uma foto, resumir um texto. São quatro nomes, um dentro do outro:
  - **IA:** o campo inteiro. Qualquer programa que faz esse tipo de tarefa.
  - **Aprendizado de máquina:** o programa aprende com exemplos. Ninguém escreve as regras uma a uma.
  - **IA generativa:** usa o que aprendeu para criar coisa nova: texto, imagem, som, código.
  - **LLM** (*Large Language Model*, modelo grande de linguagem): a IA generativa de texto. Ela prevê o próximo pedaço de texto, junta ao que já escreveu e prevê o seguinte, até terminar a resposta.
- **No dia a dia:**
  - **Regra escrita** é a receita: 2 ovos, 200 g de farinha, 40 minutos. Quem segue faz só aquele bolo.
  - **Aprendizado de máquina** é a pessoa que provou centenas de bolos e reconhece quando um está solado, sem receita para isso.
  - **IA generativa** é essa pessoa inventando um bolo novo com o que aprendeu.
  - **LLM** é quem completa a frase dos outros. Você ouve "água mole em pedra dura..." e já sabe o resto. O LLM faz isso com qualquer assunto, porque leu uma quantidade enorme de texto.
  - **Onde a comparação falha:** a pessoa provou o bolo e sabe o que é um bolo. O modelo só viu texto. Ele pode descrever um sabor que nunca sentiu.
- **Por que:** há tarefa em que ninguém consegue escrever todas as regras. Um cliente pede reembolso assim: "quero meu dinheiro de volta". Outro escreve: "o produto chegou quebrado, como fica?". Os dois pedem a mesma coisa. Uma regra que procura a palavra "reembolso" perde os dois. Um modelo treinado com muitos exemplos entende os dois.
- **Como:** aqui usamos modelos já treinados, prontos para baixar. Não treinamos nenhum. O `llama3.2` roda no notebook, na placa de vídeo (a peça que faz muitas contas ao mesmo tempo). Perguntamos, ele responde. E ele erra: no nosso teste, um dos modelos disse que "abacaxi" tem 5 letras "a". São 3. Ele respondeu com a mesma firmeza de quando acerta. O resto do mapa existe para lidar com isso.
- **Tema:** fundamentos de IA.
- **Explique em uma frase:** "IA generativa é um programa que aprendeu com exemplos e cria texto novo, um pedaço de cada vez; acerta muito e erra com a mesma segurança."

## 2. O modelo é o motor, não o carro

- **O que é:** o **modelo** é o arquivo que guarda o que foi aprendido no treino. Sozinho, ele só recebe texto e devolve texto. Não lembra da conversa de ontem, não conhece os seus documentos e não aperta botão nenhum. ChatGPT, Claude e Gemini, como você usa no celular, são produtos: um modelo com várias peças em volta.
- **No dia a dia:** um motor em cima de uma bancada funciona, ronca, gasta combustível. Ninguém vai ao trabalho nele. Faltam rodas, volante, freio, cinto, painel. No restaurante: um cozinheiro excelente, sozinho no meio da rua, não é um restaurante.
  - **Onde a comparação falha:** motor bom não inventa caminho. O modelo, quando não sabe, inventa uma resposta.
- **Por que:** quem diz "usar IA" quase sempre fala só do modelo. Os problemas aparecem nas outras peças: quem pode acessar, de onde vem a informação, quanto custa, o que deu errado.
- **Como:** montamos as peças em volta do modelo, uma por fase. A seção 3 é o mapa delas.
- **Tema:** arquitetura de sistemas de IA.
- **Explique em uma frase:** "O modelo é o motor; o sistema é o carro inteiro."

## 3. As 7 camadas

- **O que é:** o mapa das peças, de baixo para cima. Cada uma se apoia na de baixo.

  ```
   7. Observação ........ o registro de cada pedido, o custo, a avaliação        (Fase 5)
   6. Agentes ........... o modelo usa ferramentas e faz coisas                  (Fase 4)
   5. Gateway ........... uma porta única para vários modelos, com regras        (Fase 3)
   4. Conhecimento ...... o modelo consulta documentos antes de responder (RAG)  (Fase 2)
   3. Interface ......... onde a pessoa conversa                                 (Fases 0 e 1)
   2. Modelos ........... os LLMs: llama3.2, qwen3, qwen2.5-coder, Claude        (Fase 1)
   1. Fundação .......... máquina, rede, segurança, banco de dados, código       (Fase 0 e antes)
  ```

- **No dia a dia:** o restaurante, camada por camada.

  | Camada | No restaurante | Na IA |
  |---|---|---|
  | 1 · Fundação | O prédio, a luz, a água, as fechaduras | O computador, a rede, a senha, o **banco de dados** (o arquivo organizado onde as informações ficam guardadas) |
  | 2 · Modelos | Os cozinheiros. Há o da casa e o contratado de fora | Os LLMs. O **local** roda no seu computador. O da **nuvem** roda no computador de uma empresa, pela internet |
  | 3 · Interface | O salão e o cardápio | A tela de conversa ou o editor de código onde você pede |
  | 4 · Conhecimento | O caderno de receitas da casa. O cozinheiro consulta antes de fazer o prato da avó | **RAG**: o sistema procura o trecho certo nos seus documentos e entrega ao modelo junto com a pergunta |
  | 5 · Gateway | Quem recebe os pedidos e decide qual cozinheiro faz cada um, de olho no gasto | A porta única que escolhe o modelo, limita o custo e impede dado sigiloso de sair |
  | 6 · Agentes | O ajudante que vai ao mercado, confere a despensa e faz a reserva | O modelo que usa ferramentas: busca, calcula, age. O **MCP** é a tomada padrão onde se ligam essas ferramentas |
  | 7 · Observação | As comandas, o caixa e a reclamação anotada | O registro de cada pedido: o que entrou, o que saiu, quanto demorou, quanto custou |

  - **Onde a comparação falha:** um cozinheiro sabe quando não conhece o prato e avisa. O modelo nem sempre avisa. Por isso as camadas 4 e 7 pesam tanto.

- **Por que:** cada camada resolve um problema que o modelo sozinho não resolve.
  - **Sem fundação,** qualquer um entra pela porta dos fundos.
  - **Sem interface,** só quem programa consegue usar.
  - **Sem conhecimento,** perguntar a regra de férias da sua empresa rende uma regra inventada, com cara de verdadeira.
  - **Sem gateway,** cada programa escolhe um modelo por conta própria, e a conta chega sem aviso.
  - **Sem agentes,** o modelo explica como marcar uma reunião, mas não marca.
  - **Sem observação,** alguém reclama da resposta de terça e você não tem como ver o que aconteceu.
- **Como:** o que já está de pé, em 21/12/2026.

  | Camada | Situação |
  |---|---|
  | 1 · Fundação | ✅ Os serviços só atendem o próprio computador. De fora, só se entra pelo Tailscale (uma rede privada entre os seus aparelhos). O firewall (porteiro da rede) está ligado. O banco guarda texto também como números, para buscar por significado (pgvector) |
  | 2 · Modelos | ✅ Modelos locais comparados com um teste próprio, mais um PC com placa maior e duas nuvens gratuitas |
  | 3 · Interface | ✅ Open WebUI (tela de conversa) e VS Code (editor) sugerindo código com modelo local |
  | 4 · Conhecimento | ✅ RAG local, com a fonte citada na resposta |
  | 5 · Gateway | ✅ LiteLLM barrando dado sigiloso e com gasto R$ 0 |
  | 6 · Agentes | ✅ Busca nos documentos ligada ao Claude Code e ao Antigravity (dois assistentes de programação) |
  | 7 · Observação | ⏭️ Em construção: o painel Langfuse já recebe as chamadas |

- **Tema:** arquitetura de IA · LLMOps (manter modelos funcionando no dia a dia).
- **Explique em uma frase:** "Um sistema de IA tem sete camadas: fundação, modelos, interface, conhecimento, gateway, agentes e observação."

## 4. Por que de baixo para cima

- **O que é:** a ordem de construção. Primeiro o que sustenta, depois o que aparece.
- **No dia a dia:** ninguém compra os móveis antes de a casa ter porta com fechadura. E quem reforma a cozinha testa o encanamento antes de colocar o piso. Descobrir o vazamento depois custa o piso inteiro.
  - **Onde a comparação falha:** casa pronta fica pronta. Sistema de IA pede conferência contínua, porque modelos e programas mudam.
- **Por que:** quem começa pelo topo constrói em cima de um problema. Um RAG com a rede aberta entrega os seus documentos a quem estiver no mesmo wi-fi.
- **Como:** fechamos a rede antes de colocar qualquer documento (Fase 0). Testamos como o modelo erra (Fase 1) antes do RAG (Fase 2), para saber se o RAG melhorou alguma coisa. Cada fase fecha com um "pronto" que dá para provar.
- **Tema:** planejamento · segurança desde o desenho.
- **Explique em uma frase:** "Primeiro fecho a porta e entendo o motor; depois coloco peça em cima."

---

## Como seria numa empresa
As mesmas 7 camadas aparecem em qualquer empresa que leva IA a sério. Muda quem cuida: cada camada tem um time ou um fornecedor.
- Fundação: infraestrutura e segurança.
- Gateway: time de plataforma.
- Observação: MLOps ou LLMOps.

Em Product Ops, o seu papel é enxergar o mapa inteiro e perguntar "quem cuida desta camada?" quando algo dá errado.

## Teste-se
1. Por que dizemos que "o modelo é o motor, não o carro"?
2. Em qual camada entra a regra "dado sensível não sai da máquina"?
3. Por que a segurança veio antes do RAG?
4. Qual é a diferença entre aprendizado de máquina e IA generativa?

<details><summary>Respostas</summary>

1. Porque um sistema de IA útil precisa de várias peças em volta do modelo: segurança, interface, conhecimento, controle de custo, ferramentas e medição.
2. No **gateway** (camada 5), que decide para onde cada pedido vai. Desde a Fase 3, ele recusa mandar dado `sensivel` para a nuvem.
3. Porque o RAG coloca documentos ao alcance do modelo. Se a rede estivesse aberta, esses documentos ficariam ao alcance de qualquer aparelho do wi-fi.
4. Aprendizado de máquina é aprender com exemplos (por exemplo, separar spam). IA generativa usa o que aprendeu para criar coisa nova, como um texto.
</details>
