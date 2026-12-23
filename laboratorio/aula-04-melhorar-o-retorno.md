# Aula 04 · Melhorar o retorno da IA (ponte para a Fase 2)

**Nível:** Iniciante · **Antes desta:** [aula 03](aula-03-o-llm-por-dentro.md) · **Depois:** [aula 01](aula-01-a-bancada.md)

**Objetivo da aula:** escolher entre prompt, RAG e fine-tuning para cada tipo de problema, e explicar o que é grounding.

**Contexto:** a aula 03 mostrou **como** os modelos erram. Esta aula responde **o que fazer** com cada erro. O material vem do curso Google Gen AI Leader (T1b), ligado aos nossos testes. A tabela completa está em [conceitos/melhorar-o-retorno-da-ia.md](../conceitos/melhorar-o-retorno-da-ia.md).

---

## A ideia central

Quatro palavras, que as seções abaixo detalham:
- **Prompt:** o texto do pedido que você manda ao modelo.
- **RAG:** o sistema procura o trecho certo nos seus documentos e entrega junto com o pedido.
- **Fine-tuning:** continuar o treino do modelo com exemplos seus.
- **Grounding** (ancoragem): o **objetivo** de apoiar a resposta em fontes que dá para conferir.

Grounding é aonde se quer chegar. Prompt, RAG e fine-tuning são caminhos, do mais barato ao mais caro.

> Regra de bolso: **o prompt diz o que você quer agora. O RAG ensina o que o modelo deve saber. O fine-tuning ensina como ele deve se comportar.**

No restaurante da aula 00: o prompt é a **comanda**, o RAG é o **caderno de receitas** aberto na bancada e o fine-tuning é mandar o **cozinheiro** fazer um curso.

---

## 1. Engenharia de prompt: a primeira tentativa, sempre

- **O que é:** escrever o pedido com três coisas claras:
  - **contexto:** quem pergunta e para quê;
  - **instrução:** o que fazer;
  - **formato:** como a resposta deve vir.
- **No dia a dia:** pedir um corte no barbeiro. "Corta o cabelo" dá qualquer corte. "Máquina 2 dos lados, tesoura em cima, tenho entrevista amanhã" dá o que você quer.
  - **Onde a comparação falha:** o barbeiro pergunta quando fica em dúvida. O modelo costuma escolher por você e seguir.
- **Por que:** custa quase zero e se muda em segundos. Muitos "erros do modelo" são **falta de instrução**.
- **Como:** dois erros do nosso teste se resolvem no pedido.
  - O pace saiu em 5,31 porque ninguém pediu "minutos:segundos". "Responda no formato m:ss por km" resolve.
  - A documentação do código saiu em espanhol porque nada dizia o idioma. Um comentário "# documentação em português" resolve.
- **Tema:** engenharia de prompt · engenharia de contexto (escolher tudo o que o modelo recebe junto da pergunta).
- **Explique em uma frase:** "Antes de culpar o modelo, confiro se eu disse com clareza o que queria."

## 2. RAG: dar a fonte certa na hora de responder

- **O que é:** RAG é a sigla de *Retrieval-Augmented Generation*, "geração com busca". São três passos:
  1. **Buscar** os trechos de documento que mais têm a ver com a pergunta.
  2. **Juntar** esses trechos ao pedido.
  3. **Gerar** a resposta a partir deles, de preferência citando a fonte.
- **No dia a dia:** prova com consulta. O aluno não decorou o livro: abre na página certa, lê e responde. Se a página está certa e atual, a resposta também tende a estar.
  - **Onde a comparação falha:** o aluno folheia e entende o livro. A busca entrega só alguns trechos. Se ela traz o trecho errado, o modelo responde em cima dele.
- **Por que:** resolve **falta de conhecimento**: fatos que o modelo não tem, documentos internos, informação nova. Quando o documento muda, basta trocar o documento, sem treinar nada.
- **Como:** contra o livro inventado da aula 03, o RAG vem com a instrução "se a resposta não estiver nas fontes, diga que não sabe". O modelo passa a ter base para admitir que não conhece. Construímos na Fase 2 ([aula 08](aula-08-rag-local.md)):
  1. pegamos documentos não sensíveis;
  2. dividimos em pedaços;
  3. um modelo local transforma cada pedaço num **embedding**, uma lista de números que representa o significado;
  4. os números ficam no **PostgreSQL** (um banco de dados) com o **pgvector** (um complemento que compara essas listas);
  5. na hora da pergunta, o banco devolve os pedaços de significado mais parecido.
- **Tema:** RAG · busca por significado · grounding.
- **Explique em uma frase:** "Em vez de confiar na memória do modelo, entrego o trecho certo do documento junto com a pergunta e peço que responda a partir dali."

## 3. Fine-tuning: mudar o comportamento do modelo

- **O que é:** pegar um modelo pronto e **treiná-lo mais** com exemplos da sua tarefa, por exemplo milhares de pares "pergunta → resposta no formato da empresa". O **LoRA** é uma versão leve: ajusta uma pequena parte extra em vez do modelo inteiro.
- **No dia a dia:** um atendente novo. Um bilhete resolve um pedido de hoje (prompt). O manual na mesa resolve a regra que ele não sabe (RAG). Semanas de treinamento mudam o jeito de ele atender (fine-tuning). Ninguém faz o treinamento de novo porque um preço mudou.
  - **Onde a comparação falha:** a pessoa lembra do treinamento e das regras novas ao mesmo tempo. Um treino novo no modelo pode piorar o que ele já fazia bem.
- **Por que:** vale quando o problema é de **comportamento** que o prompt não fixa: um estilo muito específico, repetido em grande volume, ou um modelo pequeno e barato que precisa fazer muito bem uma única tarefa. Não vale para ensinar **fatos**: fatos mudam, e cada mudança pediria outro treino.
- **Como:** ficou **fora do plano por enquanto**. A placa de vídeo de 4 GB não comporta um treino completo. Um experimento com LoRA num modelo pequeno pode vir depois da Fase 5, se aparecer um caso que prompt e RAG não resolvam.
- **Tema:** fine-tuning · custo × benefício.
- **Explique em uma frase:** "Fine-tuning ensina um jeito de se comportar, não fatos; é a técnica mais cara, então fica por último."

## 4. E quando nenhuma das três resolve: ferramentas

- **O que é:** uma **ferramenta** é um pedaço de código que o modelo pode pedir para executar: contar, calcular, consultar um sistema. Um modelo que usa ferramentas é o começo de um **agente** (camada 6 da aula 00).
- **No dia a dia:** você não faz a conta do mercado de cabeça quando tem calculadora no bolso. Saber quando pegar a calculadora já resolve.
  - **Onde a comparação falha:** você percebe quando a conta é difícil. O modelo às vezes responde de cabeça mesmo com a ferramenta à mão.
- **Por que:** contar letras em "abacaxi" esbarra nos **tokens** (aula 03): o modelo vê pedaços, não letras. Prompt, documento e treino não dão a ele as letras.
- **Como:** é o assunto da Fase 4 ([aula 10](aula-10-agentes-mcp.md)).
- **Tema:** ferramentas · agentes.
- **Explique em uma frase:** "Quando a tarefa é exata, como contar ou calcular, a IA deve chamar uma ferramenta em vez de adivinhar."

---

## O quadro para decidir

| O problema é... | Exemplo do nosso teste | Use |
|---|---|---|
| Formato, tom, idioma | Pace em 5,31; documentação em espanhol | **Prompt** |
| Falta de conhecimento ou de fonte | Livro inventado | **RAG** |
| Comportamento repetido em escala que o prompt não fixa | (ainda não tivemos) | **Fine-tuning** |
| Tarefa exata (contar, calcular, consultar sistema) | Letras em "abacaxi" | **Ferramenta / agente** |

## Como seria numa empresa
A maioria dos projetos de IA nas empresas é **prompt + RAG**. Fine-tuning aparece bem menos, porque é caro de manter e o conhecimento da empresa muda toda semana.

Uma pergunta que vale fazer em reunião de produto: **"esse problema é de conhecimento, de comportamento ou de tarefa exata?"** A resposta já aponta a técnica e o custo.

## Teste-se
1. Qual é a diferença entre grounding e RAG?
2. Por que não usar fine-tuning para ensinar à IA as regras da empresa que mudam todo mês?
3. Um modelo responde certo, mas em inglês, quando você queria português. Qual técnica primeiro?
4. Por que o RAG ajuda contra a alucinação do livro inventado?

<details><summary>Respostas</summary>

1. Grounding é o objetivo (resposta apoiada em fontes verificáveis); RAG é uma técnica para chegar lá.
2. Porque cada mudança exigiria um novo treino. Com RAG, basta atualizar o documento.
3. Prompt: dizer o idioma. É a mais barata e resolve problema de formato.
4. Porque o modelo passa a responder a partir de trechos reais. Se nada for encontrado, a instrução manda dizer que não sabe, em vez de completar com algo plausível.
</details>
