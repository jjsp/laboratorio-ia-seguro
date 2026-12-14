# ADR-004: pgvector no PostgreSQL, e não um banco vetorial separado

- **Data:** 2026-12-11
- **Status:** aceita

## Contexto
O RAG da Fase 2 precisa guardar vetores (embeddings) e achar os mais próximos de uma pergunta. Há duas opções:
- um **banco vetorial separado** (Qdrant, Chroma, Weaviate, Pinecone…), feito só para isso;
- a **extensão pgvector** no PostgreSQL que o projeto já tem.

O pgvector 0.8.1 foi instalado na Fase 0, mas a escolha nunca tinha sido registrada.

## Decisão
Os vetores do RAG ficam no **PostgreSQL 18 com pgvector**, na tabela `rag_pedacos` do banco `projeto_ai`, ao lado do texto e da origem de cada pedaço.

## Por que
- **Menos peças para proteger.** Um serviço a menos escutando numa porta, para atualizar, fixar a versão e pôr no inventário. O controle de acesso que já existe vale para os vetores: o usuário `rag_leitor` só lê (L7).
- **Busca híbrida num lugar só.** O mesmo banco faz a busca por significado (`<=>`) e a por palavra (`tsvector`, com raiz em português). A prova deu 10/10 com as duas juntas, numa consulta comum, sem sincronizar dois sistemas.
- **Texto, vetor e origem juntos, numa transação.** A ingestão refaz a base inteira de uma vez: ou entra tudo, ou nada muda. Com dois bancos, o texto e o vetor poderiam ficar dessincronizados.
- **Um backup só.** A rotina de backup do banco já cobre os vetores.
- **O tamanho cabe com folga.** 88 pedaços hoje, e milhares no futuro. O pgvector tem índices (HNSW, IVFFlat) para quando a base crescer. Por enquanto, a busca exata, sem índice, é rápida e não perde exatidão.

## Alternativas consideradas
- **Qdrant ou Chroma locais (em container):** mais recursos de busca vetorial pronta, mas trazem um serviço a mais, outra porta e outra cópia dos dados. Não resolvem nenhum problema que temos hoje.
- **Pinecone ou outro serviço na nuvem:** descartado. Tiraria os vetores da máquina, e embeddings podem revelar o conteúdo de onde vieram. Também contraria a regra de dado sensível só local, que vai valer quando o segundo cérebro entrar no RAG (Fase 4).

## Consequências
- ✅ Um banco, um usuário leitor, um backup e uma consulta para a busca híbrida.
- ✅ A origem de cada pedaço (arquivo, seção, hash, commit, modelo) fica ao lado do vetor, o que facilita citar a fonte e auditar (L6).
- ⚠️ Com bases muito grandes (milhões de vetores), um banco vetorial dedicado pode ser mais rápido. Gatilho para rever: a busca passar de 1 s, ou a base passar de 100 mil pedaços.
- ⚠️ Trocar de modelo de embeddings exige refazer a base inteira, e isso vale para qualquer banco. Por isso cada vetor registra o modelo e o ID.
- 🏢 **Em escala (empresa):** o "Postgres primeiro" é uma escolha comum até o volume justificar outra peça. O que importa é a busca ficar atrás de uma interface (`rag.buscar`) para dar para trocar o banco sem mexer no resto.
