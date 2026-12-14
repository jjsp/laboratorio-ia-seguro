# Aula 04 · Melhorar o retorno da IA (ponte para a Fase 2)

**Objetivo da aula:** saber escolher entre prompt, RAG e fine-tuning para cada tipo de problema, e explicar o que é grounding.

**Contexto:** a aula 03 mostrou **como** os modelos erram. Esta aula responde **o que fazer** com cada erro. O material vem do curso Google Gen AI Leader (T1b) e foi ligado aos nossos testes. A tabela completa está em [conceitos/melhorar-o-retorno-da-ia.md](../conceitos/melhorar-o-retorno-da-ia.md).

---

## A ideia central
- **Grounding** (ancoragem) é o **objetivo**: a resposta do modelo deve se apoiar em fontes que dá para verificar.
- **Prompt, RAG e fine-tuning** são as **técnicas** para chegar lá, da mais barata para a mais cara.

> Regra de bolso: **RAG ensina o que o modelo deve saber. Fine-tuning ensina como ele deve se comportar. O prompt diz o que você quer agora.**

---

## 1. Engenharia de prompt: a primeira tentativa, sempre

- **O que é:** escrever a pergunta com **contexto, instrução e formato** claros.
- **Por que primeiro:** custa quase zero e se muda em segundos. Muitos "erros do modelo" são, na verdade, **falta de instrução**.
- **No nosso teste:**
  - O pace saiu em 5,31 porque ninguém pediu "minutos:segundos". Um prompt com "responda no formato m:ss por km" resolve.
  - A docstring saiu em espanhol porque nada dizia o idioma. Um comentário "# documentação em português" resolve.
- **Tema:** engenharia de prompt · engenharia de contexto.
- **Explique em uma frase:** "Antes de culpar o modelo, confiro se eu disse claramente o que queria."

## 2. RAG: dar a fonte certa na hora de responder

- **O que é:** *Retrieval-Augmented Generation*.
  1. **Buscar** os trechos de documento mais relevantes para a pergunta.
  2. **Adicionar** esses trechos ao prompt.
  3. **Gerar** a resposta a partir deles, de preferência citando a fonte.
- **Por que:** resolve **falta de conhecimento**: fatos que o modelo não tem, documentos internos, informação nova. E, quando o documento muda, basta atualizar o documento, sem treinar nada.
- **No nosso teste:** o livro inventado. Com RAG e a instrução "se a resposta não estiver nas fontes, diga que não sabe", o modelo tem base para admitir que não conhece.
- **Como vamos construir (Fase 2):** documentos não sensíveis → divididos em pedaços → transformados em vetores (embeddings) por um modelo local → guardados no PostgreSQL com pgvector (aula 02) → busca pelos pedaços mais parecidos com a pergunta.
- **Tema:** RAG · busca vetorial · grounding.
- **Explique em uma frase:** "Em vez de confiar na memória do modelo, entrego o trecho certo do documento junto com a pergunta e peço que ele responda a partir dali."

## 3. Fine-tuning: mudar o comportamento do modelo

- **O que é:** pegar um modelo pronto e **treiná-lo mais** com exemplos da sua tarefa (ex.: milhares de pares "pergunta → resposta no formato da empresa").
- **Quando vale:** quando o problema é de **comportamento** que o prompt não fixa: um estilo muito específico, repetido em grande volume, ou para um modelo pequeno e barato fazer muito bem uma única tarefa.
- **Quando não vale:** para ensinar **fatos**. Fatos mudam, e cada mudança exigiria treinar de novo. Para isso existe o RAG.
- **No nosso projeto:** **fora do plano por enquanto.** A placa de 4 GB não comporta um treino completo. Uma versão leve (LoRA num modelo pequeno) pode virar experimento depois da Fase 5, se aparecer um caso que prompt e RAG não resolvam.
- **Tema:** fine-tuning · custo × benefício.
- **Explique em uma frase:** "Fine-tuning é para ensinar um jeito de se comportar, não para ensinar fatos; e é a técnica mais cara, então fica por último."

## 4. E quando nenhuma das três resolve: ferramentas

- **No nosso teste:** contar letras em "abacaxi". O problema é a **tokenização** (aula 03): nenhum prompt, documento ou treino faz o modelo enxergar letras.
- **A saída:** dar ao modelo uma **ferramenta**, um pedaço de código que conta letras, e deixar que ele a chame. É o tema dos **agentes** (Fase 4).
- **Explique em uma frase:** "Quando a tarefa é exata, como contar ou calcular, a IA deve chamar uma ferramenta em vez de adivinhar."

---

## O quadro para decidir

| O problema é... | Exemplo do nosso teste | Use |
|---|---|---|
| Formato, tom, idioma | Pace em 5,31; docstring em espanhol | **Prompt** |
| Falta de conhecimento ou fonte | Livro inventado | **RAG** |
| Comportamento repetido em escala que o prompt não fixa | — (ainda não tivemos) | **Fine-tuning** |
| Tarefa exata (contar, calcular, consultar sistema) | Letras em "abacaxi" | **Ferramenta / agente** |

## Como seria numa empresa
A maioria dos projetos de IA corporativos é **prompt + RAG**. Fine-tuning aparece bem menos, porque é caro de manter e o conhecimento da empresa muda toda semana.
Uma pergunta valiosa em reunião de produto: **"esse problema é de conhecimento, de comportamento ou de tarefa exata?"** A resposta já aponta a técnica e o custo.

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
