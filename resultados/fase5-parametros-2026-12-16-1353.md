# Fase 5 · Ficha de parâmetros (16/12/2026 13:51)

## A. top-p (temperatura 1, `llama3.2:latest`, 5 vezes cada)

| top-p | Respostas | Diferentes |
|---|---|---|
| 1.0 | Café Aurora · Café Aurora. · Café Aurora · "Coração de Café" · Café Aurora | 3 |
| 0.5 | Café Azul · Café Aurora · Café Aurora · Café Aurora · Café Aurora | 2 |
| 0.1 | Café Aurora · Café Aurora · Café Aurora · Café Aurora · Café Aurora | 1 |

## B. Tamanho da saída (`num_predict`, temperatura 0, `llama3.2:latest`)

| num_predict | Motivo do fim | Tokens de saída | Começo da resposta |
|---|---|---|---|
| sem limite | `stop` | 121 | Um token é uma unidade de linguagem que representa uma parte do texto, como uma palavra, um caractere ou um símbolo. Em um modelo de linguag |
| 15 | `length` | 15 | Um token é uma unidade de linguagem que representa uma parte do texto |

## C. Contar tokens antes de enviar (a mesma pergunta do RAG)

| Motor | Quem respondeu | Estimativa local do gateway | Contagem real do motor |
|---|---|---|---|
| gateway | pc | 1970 | 1965 |
| nuvem | gemini | 1970 | 1849 |
| nuvem-gpt | groq | 1970 | 1795 |

## D. Quanto o RAG escreve (tokens de saída, 10 perguntas-teste)

| Motor | Respondidas | Menor | Média | Maior |
|---|---|---|---|---|
| gateway | 10 | 9 | 69 | 101 |
| nuvem | 10 | 49 | 88 | 136 |
| nuvem-gpt | 10 | 188 | 381 | 549 |
