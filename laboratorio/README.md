# Laboratório de estudo do ecossistema de IA

- **O que é:** as aulas do projeto, com um glossário. O `PLANO.md` diz o que vamos fazer, o `diario/` registra o que aconteceu, e o laboratório ensina o que está por trás.
- **Por que:** para você conseguir **explicar** cada peça a outra pessoa, e não só repetir os comandos.
- **Como usar:** siga a trilha abaixo, uma aula por vez, com o método a seguir.

---

## Como estudar (o método)

Cada aula leva de 1 a 2 blocos de 25 min. Para cada aula:

1. **Leia** a aula uma vez, sem pressa de decorar.
2. **Refaça** a seção "Mão na massa": rodar os comandos com as próprias mãos fixa mais do que ler.
3. **Explique em voz alta** a frase "Explique em uma frase" de cada item, com as suas palavras. Se travar, releia só aquele item.
4. **Teste-se** com as perguntas do fim. As respostas ficam escondidas: tente antes de abrir.
5. **Revise com o Claude** (opcional): a skill `/estudar` tem dois modos. No Feynman, você explica um conceito e ela pergunta até a explicação fechar. Nos cartões, ela faz revisão espaçada do que errou.

Aula estudada = você responde às perguntas sem abrir as respostas. Não precisa ser perfeito, só conseguir explicar.

## Como cada aula é organizada

Cada seção responde, nesta ordem:

| Bloco | O que responde |
|---|---|
| **O que é** | O conceito em palavras comuns, parte por parte |
| **No dia a dia** | Uma comparação com algo que você já viveu |
| **Por que** | O problema que isso resolve. Sem problema, não há motivo para fazer |
| **Como** | O que fizemos: o comando, o arquivo, a prova |
| **Tema** | A área de conhecimento (segurança, dados, LLM…), para ligar com os cursos |
| **Explique em uma frase** | Como você diria isso numa conversa, numa entrevista ou num post |

A aula termina com **Mão na massa** (quando houver), **Como seria numa empresa** e **Teste-se**. A parte da empresa existe porque o objetivo também é a carreira (Product Ops / IA).

---

## Trilha: a ordem de estudo

A numeração dos arquivos é a ordem em que construímos. Para estudar, siga a trilha.

| Nível | Ordem | A pergunta que o nível responde |
|---|---|---|
| Iniciante | 00 → 03 → 04 → 01 → 02 | O que é IA, como o modelo funciona e onde ele roda |
| Intermediário | 05 → 06 → 07 → 08 | Como decidir, proteger e dar conhecimento ao modelo |
| Avançado | 09 → 10 → 11 → 12 | Como operar vários modelos, agentes e escala |

---

## Mapa das aulas

| Aula | Assunto | Fase do projeto | Status |
|---|---|---|---|
| [00 · O mapa](aula-00-o-mapa.md) | O que é um "ecossistema de IA" e quais são as peças | Visão geral | ✅ |
| [01 · A bancada](aula-01-a-bancada.md) | Python, uv, banco de dados, segredos e git: a base do código | Antes da Fase 0 | ✅ |
| [02 · Segurança primeiro](aula-02-seguranca-primeiro.md) | Quem consegue chegar nos seus serviços, e como fechar | Fase 0 | ✅ |
| [03 · O LLM por dentro](aula-03-o-llm-por-dentro.md) | Tokens, temperatura, GPU, "pensar" e alucinação, com o nosso teste | Fase 1 | ✅ |
| [04 · Melhorar o retorno da IA](aula-04-melhorar-o-retorno.md) | Prompt, RAG, fine-tuning e grounding: qual usar e quando | Ponte para a Fase 2 | ✅ |
| [05 · As decisões do projeto](aula-05-as-decisoes.md) | Assinatura × API, custo, dados sensíveis, ADRs e o jeito de trabalhar | Todas | ✅ |
| [06 · SAIF: segurança feita para IA](aula-06-saif-seguranca-de-ia.md) | O framework do Google, os riscos que nos atingem e o checklist de cada fase | Todas (referência) | ✅ |
| [07 · Tratando riscos](aula-07-tratando-riscos.md) | Eliminar, mitigar, transferir ou aceitar: os casos do Tabnine e do Claude Code, e treino × contexto | Todas (referência) | ✅ |
| [08 · RAG local](aula-08-rag-local.md) | Curadoria, prova com gabarito, embeddings, pedaços, pgvector e usuário só de leitura | Fase 2 | ✅ |
| [09 · Gateway e nuvem](aula-09-gateway.md) | Uma porta para vários modelos: o PC atrás de três travas, a cadeia de suprimentos do gateway, o porteiro de pedido, a nuvem sem cartão e a regra `sensivel` | Fase 3 | ✅ |
| [10 · Agentes e MCP](aula-10-agentes-mcp.md) | Do modelo que responde ao modelo que age: o servidor MCP só de leitura, a barreira no banco e a injeção que tenta virar ação | Fase 4 | ✅ |
| [11 · Operar e pensar em escala](aula-11-operar-escala.md) | Medir antes de mexer, rastrear cada chamada, avaliar sem alguém olhar e o que muda de 1 para 1.000 usuários | Fase 5 | ✅ |
| [12 · Construir agentes](aula-12-construir-agentes.md) | Padrões de agentes em código nosso, num caso real | Fase 6 | 🚧 Em construção |
| [Como isto rodaria numa empresa](numa-empresa.md) | O laboratório com mil pessoas, camada por camada | Fase 5 | ✅ |
| [Glossário](glossario.md) | Todos os termos, em uma linha cada | — | cresce sempre |

**A cada fase nova** entra uma aula aqui, no mesmo formato. Ela cresce uma seção por passo e fecha junto com a fase.
