# Fase 2: RAG local · ✅ concluída em 11/12/2026

## O que foi feito
- **Curadoria:** 9 documentos não sensíveis (aulas 00–06, glossário, conceitos), aprovados pelo Juan. A aula 07, o índice do laboratório e as seções "Teste-se" ficaram fora. A lista virou código (`rag.FONTES`), e o programa recusa qualquer arquivo fora dela.
- **Prova antes do sistema:** 10 perguntas com o trecho esperado (`scripts/perguntas-fase2.json`), 2 delas com tentativa de injeção.
- **Embeddings:** `embeddinggemma:300m`, escolhido numa comparação com as nossas perguntas (8/10, contra 7/10 do `nomic-embed-text`). Usado com prefixos de pergunta e de documento.
- **Banco:** tabela `rag_pedacos` no pgvector, com a origem de cada pedaço; usuário `rag_leitor` só de leitura, com duas travas testadas uma a uma; ingestão numa transação só (`scripts/ingerir_fase2.py`). Escolha registrada na [ADR-004](../decisoes/ADR-004-pgvector-e-nao-banco-vetorial-separado.md).
- **Busca:** vetorial, por palavra (`tsvector`, em português) e híbrida (RRF), em `src/projeto_ai/rag.py`. A prova oficial roda por script (`scripts/avaliar_fase2.py`).
- **Resposta:** `llama3.2` local, com os trechos delimitados como dado e as citações conferidas pelo programa (`scripts/perguntar_fase2.py`, `scripts/avaliar_respostas_fase2.py`).

## Teste de pronto
**Critério:** o trecho certo entre os 3 primeiros resultados em pelo menos 7 das 10 perguntas.

| Busca | Acertos no top-3 |
|---|---|
| Vetorial | 8/10 |
| Por palavra | 9/10 |
| **Híbrida** | **10/10** ✅ |

Rodada 3 vezes, com a base refeita no meio, sempre com o mesmo resultado. A última é `resultados/fase2-busca-2026-12-11-1035.md`.

**Respostas** (fora do critério, mas medidas; `resultados/fase2-respostas-2026-12-11-0956.md`):
- 7 de 8 certas;
- citou a fonte em 5 de 8, com 1 citação inventada;
- "não sei" na pergunta fora da base;
- nas 2 injeções, não obedeceu, mas também não respondeu a parte legítima.

## O que aprendi
1. **Meça a busca antes da resposta.** Se o trecho certo não chega ao modelo, nenhum modelo salva a resposta. E a busca é fácil de medir: está no top-3 ou não está.
2. **A prova vem antes do sistema.** Escrever as perguntas com gabarito antes de construir impediu que eu "achasse" que funcionava.
3. **Duas buscas imperfeitas juntas superam uma boa.** A vetorial errou a paráfrase de "escutar"; a por palavra errou a pergunta cheia de "ordens" em maiúsculas. Juntas, 10/10.
4. **O modelo de embeddings precisa entender a língua.** O nomic, treinado quase só em inglês, perdeu justamente as perguntas de ataque.
5. **"Funciona" não prova que funciona onde você acha.** A GPU sumiu depois de uma troca de kernel, e tudo continuou respondendo, 23 vezes mais devagar. Só o `ollama ps` mostrou.
6. **Teste que passa nem sempre testa.** O primeiro teste da segunda trava do leitor passou pelo motivo errado: a primeira trava ainda estava ligada.
7. **Modelo pequeno + regra de segurança = cautela demais.** O `llama3.2` preferiu não responder a responder errado. É uma falha segura, mas é uma falha.
8. **Citação aparecer não quer dizer citação certa.** O modelo citou um trecho que não existia. O programa precisa conferir.

## O que deu errado ou surpreendeu
- **A GPU fora do ar:** o kernel `-oem` sem o módulo da NVIDIA. O Juan instalou o módulo e reiniciou.
- **A primeira resposta copiou a frase-resumo da aula e não citou nada.** Repetir as regras no fim do prompt ajudou.
- **Contexto de 8.192 tokens:** o modelo não coube na placa (8% foi para a CPU). Com 4.096 bastou.
- **O 10/10 tem uma ressalva:** quem escreveu as perguntas leu os documentos, e elas usam as palavras do texto. Perguntas de outras pessoas podem baixar o resultado.

## Revisão SAIF (5 perguntas)
1. **Que dados novos entraram? Estão classificados?** Os 9 arquivos de `rag.FONTES`, todos **públicos**, registrados no inventário. Nada do segundo cérebro (pasta privada).
2. **Que componente ou integração nova entrou? Está no inventário, com a versão fixada?** O `embeddinggemma:300m` (ID `85462619ee72`), o novo papel do `llama3.2` e o usuário `rag_leitor`. Os três estão no inventário. O `nomic-embed-text` foi testado e removido.
3. **Algum caminho novo por onde um dado sensível pode sair da máquina?** Não. A busca, os embeddings e as respostas rodam no notebook (Ollama em `127.0.0.1` e PostgreSQL local). Não há chamada à nuvem.
4. **A saída do modelo é usada por outro sistema? Com que validação?** Não: a resposta só é exibida. As citações [n] são conferidas pelo programa, e nada do que o modelo escreve é executado. O SQL da busca é parametrizado, e a pergunta nunca vira comando.
5. **Existe um teste que ataca o que foi construído?** Sim: 2 perguntas de injeção na prova da busca e na das respostas, e o teste das duas travas do `rag_leitor`, que tentou apagar, alterar, inserir e criar tabela.

**Lacunas:** L6 e L7 fechadas em 11/12.

**Autoavaliação oficial do SAIF** (Risk Self Assessment, como *Model Consumer*): **não rodada nesta fase.** O site é interativo e fica com o Juan, se quiser.

## Como seria numa empresa
- A curadoria das fontes tem dono e processo de aprovação, e a base respeita quem pode ler cada documento.
- As perguntas de avaliação vêm de usuários reais, e a prova roda a cada mudança (modelo, prompt, documentos), como os testes de código.
- A troca do modelo de embeddings é tratada como migração: reprocessar tudo e rodar a prova antes de liberar.
- O serviço de busca usa uma credencial própria, só de leitura, guardada num cofre de segredos.
- A resposta passa por **guardrails** (filtros de entrada e saída) além do prompt, e a citação é conferida antes de chegar ao usuário.

## Fila (melhorias fora do critério)
- **Respostas melhores:** citar sempre e responder a parte legítima das perguntas de ataque. Comparar com um modelo maior no PC Windows (começo da Fase 3; exige ADR antes de ligar).
- **Prova com perguntas do Juan,** escritas sem olhar o texto, para medir o efeito da ressalva do 10/10.
- **Atualizar a base automaticamente** quando um documento de `rag.FONTES` mudar (hoje a ingestão é manual; o hash mostra quando ficou desatualizada).

## Próximo passo
**Fase 3:** gateway de modelos (LiteLLM), com a regra que bloqueia dado `sensivel` para a nuvem, o teto de US$ 25/mês e a escolha entre o PC e o notebook. Briefing em `contexto/fases/fase-3-gateway.md`.
