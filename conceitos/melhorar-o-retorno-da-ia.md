# Como melhorar o retorno da IA: prompt, RAG, fine-tuning e grounding

Fonte: material do curso Google Gen AI Leader (T1b, módulo de grounding/RAG), adaptado e ligado aos testes deste projeto.

## A ideia central
- **O que é:** **grounding** é o **objetivo**, ancorar a resposta do modelo em fontes que dá para verificar. RAG e fine-tuning são **técnicas** para chegar lá.
- **Por que:** o modelo completa o que não sabe com o que parece plausível. Sem fonte, não dá para conferir a resposta.
- **Como:** começar pela engenharia de prompt, que é a mais barata, e só então passar ao RAG ou ao fine-tuning.

## Comparação

| | Engenharia de prompt | RAG | Fine-tuning | Grounding |
|---|---|---|---|---|
| **O que é** | Dar contexto e instruções claras na própria pergunta | Buscar trechos relevantes numa base externa e colocá-los no prompt antes de gerar a resposta | Treinar mais um modelo já pronto com um conjunto de dados novo, para adaptá-lo a uma tarefa ou domínio | Ligar a resposta do modelo a fontes verificáveis |
| **Como funciona** | Escrever → testar → ajustar | Buscar → adicionar ao prompt → gerar | Escolher modelo → juntar dados → treinar → avaliar e refinar | Dar acesso às fontes → usar RAG ou fine-tuning para ligar a resposta a elas |
| **De onde vem a informação** | De quem pergunta | Bases externas (banco de dados, documentos, internet) | Um conjunto de dados da tarefa ou do domínio | Bases externas ou conjuntos de dados específicos |
| **Relação com grounding** | Pede ao modelo para se limitar ao que foi dado | Uma técnica **específica** para chegar ao grounding | Melhora a capacidade do modelo de se ancorar num domínio | É o **objetivo**, alcançado com as outras técnicas |
| **Custo e esforço** | Quase zero | Médio: banco vetorial, ingestão de documentos, avaliação | Alto: dados rotulados, GPU, novo ciclo a cada mudança | — |
| **Quando o conhecimento muda** | Muda o prompt | Atualiza os documentos (sem treinar nada) | Treina de novo | — |

## Ordem prática: do mais barato ao mais caro
1. **Prompt primeiro.** Resolve problemas de formato, idioma e tom.
2. **RAG quando falta conhecimento** ao modelo: fatos, documentos internos, informação recente. Também deixa citar a fonte.
3. **Fine-tuning só quando** o problema é de **comportamento** que o prompt não fixa: um estilo ou formato muito específico, repetido milhares de vezes, ou para um modelo menor e mais barato fazer bem uma única tarefa.

Regra de bolso: **RAG ensina o que o modelo deve saber. Fine-tuning ensina como ele deve se comportar.**

## Ligação com os nossos testes (Fase 1)

| O que aconteceu | Tipo de problema | Técnica que resolve |
|---|---|---|
| 2 de 3 modelos inventaram o resumo de um livro que não existe | Falta de conhecimento + modelo que "completa" com o plausível | **RAG** com a instrução "se não estiver nas fontes, diga que não sabe" (Fase 2) |
| Pace em 5,31 em vez de 5:18 min/km | Formato | **Prompt**: "responda em minutos:segundos por km" |
| Docstring em espanhol no VS Code | Falta de contexto | **Prompt/contexto**: um comentário ou instrução de idioma no arquivo |
| Contar letras em "abacaxi" | Limite da tokenização | Nenhuma das três resolve bem: **dar uma ferramenta** (código que conta) ao modelo. É o tema da Fase 4 (agentes) |

## Neste projeto
- **Prompt:** aplicado desde já, em todas as fases.
- **RAG:** em uso desde a Fase 2 (local, pgvector). Na Fase 3, comparamos modelos locais e de nuvem.
- **Fine-tuning:** **fora do plano por enquanto.** A placa de 4 GB não comporta um treino completo. Uma versão leve (LoRA num modelo pequeno) pode virar um experimento opcional depois da Fase 5, se aparecer um caso que prompt + RAG não resolvam.
- **Grounding com busca na internet** (ex.: Gemini com Google Search): só com dados públicos, nunca com dados do segundo cérebro.
