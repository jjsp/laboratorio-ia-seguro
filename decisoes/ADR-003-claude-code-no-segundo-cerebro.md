# ADR-003: Claude Code no segundo cérebro, como risco aceito com controles

- **Data:** 2026-12-01
- **Status:** aceita (lacuna L3 da avaliação SAIF)

## Contexto
A regra "dado do segundo cérebro (pasta privada) só passa por modelo local" foi escrita para o que o **ecossistema** constrói: RAG, chamadas de API, gateway e pontes MCP.
Mas as sessões do Claude Code que cuidam de Finanças, Saúde, Carreira e Marca Pessoal **leem esses arquivos**. Ao ler, o conteúdo vai para a nuvem da Anthropic, onde é processado. No SAIF, isso é o risco *Sensitive Data Disclosure*.
Os modelos locais que cabem na placa (3–4B) não fazem hoje o trabalho dessas sessões: ler extratos, projetar o fluxo de caixa, escrever textos.

## Decisão
1. O uso **interativo** do Claude Code no segundo cérebro continua, como **risco aceito pelo Juan**.
2. A regra "só local" vale, sem exceção, para tudo o que o ecossistema **automatiza**: RAG, scripts que chamam API, gateway e pontes MCP. Código não manda dado sensível para a nuvem.
3. Controles:
   - **Treino desligado:** na conta Claude (Configurações → Privacidade), a opção de usar as conversas para melhorar os modelos fica **desligada**. Isso não afeta a memória, o `CLAUDE.md` nem os arquivos do projeto, que são o que dá continuidade ao trabalho.
   - **Mascarar identificadores:** número completo de cartão, conta, CPF, senhas e códigos de acesso não entram em arquivos nem em mensagens. Usar só os 4 últimos dígitos.
   - **Nada sai por outro caminho:** nenhum dado do segundo cérebro é publicado (Artifact, post) nem enviado a outro serviço sem pedido explícito, como já dizem as regras da pasta privada.

## Consequências
- ✅ O funcionamento atual das sessões e da memória continua igual.
- ✅ O risco fica escrito, com dono e controles, em vez de implícito.
- ⚠️ O conteúdo lido nas sessões continua sendo processado na nuvem. A proteção vem dos termos da conta e dos controles acima, não da arquitetura.
- ⚠️ As regras da pasta privada dizem que os extratos brutos "nunca saem da máquina". Na prática, uma sessão que lê um extrato envia o conteúdo para processamento. Ajustar essa frase é tarefa da sessão dona daquela pasta, se o Juan quiser.
- 🔁 **Rever** quando houver um modelo local capaz de fazer parte desse trabalho (ex.: o RAG local da Fase 2 para consultas ao segundo cérebro).
