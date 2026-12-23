# Aula 12 · Construir agentes (Fase 6, em construção)

**Nível:** Avançado · **Antes desta:** [aula 11](aula-11-operar-escala.md) · **Depois:** fim da trilha

**Objetivo da aula:** montar, com código nosso, os padrões que organizam o trabalho de um ou mais modelos, num caso real: o relatório da manhã do laboratório.

**O caso:** todo dia três rotinas rodam sozinhas (provas, limpeza de logs e backup). Conferir se rodaram era abrir três arquivos. A aula cresce junto com a fase, uma seção por padrão.

---

## 1. Encadear prompts

- **O que é:** dividir um pedido grande em pedidos menores, em fila. As partes:
  - **Prompt:** o pedido escrito que vai ao modelo.
  - **Encadeamento (*prompt chaining*):** a resposta de um pedido entra no pedido seguinte.
  - **Conferência no meio:** um código comum olha a resposta antes de passar adiante. Se algo sumiu, a fila para.
- **No dia a dia:** a cozinha do restaurante em duas estações. A primeira separa o que estragou na despensa. O chefe confere a lista contra as prateleiras. A segunda estação decide o que repor primeiro.
  - O cozinheiro de cada estação é o modelo. O chefe que confere é o código. A lista que passa de uma para a outra é a resposta.
  - **Onde a comparação falha:** o chefe lê a lista e entende. O nosso código só procura o nome de cada rotina com falha, e uma explicação errada com o nome certo passa.
- **Por que:** um pedido que faz tudo de uma vez erra sem mostrar onde. Em fila, cada pedido tem uma tarefa e o erro aparece entre um e outro.
- **Como:** `src/projeto_ai/agente/relatorio.py`, com o modelo local `llama3.1:8b`.

  ```
  logs → código: ok ou falhou → prompt 1: explica → código: confere → prompt 2: ordena → relatório
  ```

  - Passou ou falhou é decisão do código. A linha do log diz `codigo=0` ou `OK:`. Perguntar isso ao modelo custaria tempo e arriscaria um erro.
  - Sem falha, o modelo nem é chamado.
  - Com o modelo fora do ar, o placar continua: o relatório sai com os ✅ e ❌.
  - O log é dado, nunca instrução. Vai entre `<log>` e `</log>`, e a resposta só é impressa, nunca executada.
  - Prova: 10 testes em `tests/test_agente_relatorio.py`, com um modelo falso. Em 22/12, o relatório real saiu com três ✅. Com uma falha de backup simulada, o modelo de verdade levou 28 segundos.
  - O que o teste real mostrou: o segundo pedido pedia o primeiro passo para conferir, e o modelo não deu. Com uma falha só, ordenar também não serve para nada. O teste com modelo falso não pega isso.
- **Tema:** engenharia de prompts · agentes (*workflows*).
- **Explique em uma frase:** "Encadear prompts é quebrar o pedido em passos e conferir com código o que passa de um para o outro."

## 2. Ver o que cada passo fez (rastro)

- **O que é:** gravar, no painel (Langfuse), uma linha por passo do agente, para você ver depois o que aconteceu. As partes:
  - **Rastro (*trace*):** o registro do relatório inteiro, do começo ao fim.
  - **Etapa (*span*):** um passo dentro do rastro. Aqui, `explicar` e `priorizar`.
  - **Metadado:** informação *sobre* o passo (quanto tempo, quantos tokens, se passou na conferência), e não o texto dele.
- **No dia a dia:** o ponto eletrônico da cozinha. Ele anota que cada cozinheiro entrou às 8h, saiu às 9h e fez 30 pratos. Não anota a receita nem o que estava na panela.
  - **Onde a comparação falha:** o ponto não sabe se o prato saiu certo. O nosso rastro sabe: o código confere se nenhuma falha sumiu e grava `ok` conforme o resultado.
- **Por que:** sem o rastro, não há como saber por que um relatório saiu ruim. Com ele dá para ver qual etapa errou, quanto custou e se o modelo estava lento por causa da carga. Também é a régua para comparar dois jeitos de fazer a mesma coisa, como o *code mode*.
- **Como:** `rastreio.py` monta o rastro e `relatorio.py` junta os dados de cada etapa.
  - O que entra: nome da etapa, quais rotinas falharam, quantas falhas o modelo deixou de citar, tokens, tempo de carga, tokens por segundo, horário real de início e o desfecho (`tudo-certo`, `so-placar`, `so-explicado` ou `explicado-e-priorizado`).
  - O que nunca entra: o texto do log e o texto da resposta. A lista do que pode entrar é fechada: um nome de rotina fora de `provas`, `podar-logs` e `backup` é descartado, mesmo que o código tente mandar.
  - Dois erros que o painel escondia e agora mostra: uma resposta que pulou uma falha aparece com `ok` falso, e o Ollama fora do ar vira uma etapa com erro. Antes, os dois apareciam como se estivesse tudo bem.
  - Horário real: antes, todas as etapas ganhavam o horário do envio. Agora cada uma leva o horário em que rodou.
  - Prova: 36 testes do agente passam. Em 22/12, o relatório real, com falhas simuladas, apareceu no painel com as duas etapas (11 s e 13 s), `input` e `output` vazios, e as rotinas `provas` e `backup` marcadas.
- **Tema:** observabilidade · rastreamento (*tracing*) · privacidade por lista fechada.
- **Explique em uma frase:** "O rastro grava o que cada passo fez e quanto custou, nunca o que ele leu ou escreveu."

## Mão na massa

Rode o relatório de hoje, dentro da pasta `ecossistema-ia`:

```bash
uv run python -m projeto_ai.agente.relatorio
```

## Como seria numa empresa

O placar iria para um alerta automático, que chama alguém quando algo falha. O modelo entraria depois, para resumir o erro a quem foi chamado. Cada passo ficaria registrado num painel, com tempo e custo.

## Teste-se

1. O que passa do primeiro pedido para o segundo?
2. Por que o passou ou falhou não é decidido pelo modelo?
3. A conferência do meio garante que a explicação está certa?

<details>
<summary>Respostas</summary>

1. A explicação de cada falha, depois de o código conferir que nenhuma sumiu.
2. A regra já é conhecida e está escrita no log. O código acerta sempre e não gasta tempo de modelo.
3. Não. Ela só garante que o nome de cada rotina com falha aparece.

</details>
