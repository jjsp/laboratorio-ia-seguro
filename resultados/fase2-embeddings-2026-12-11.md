# Fase 2 · Escolha do modelo de embeddings (11/12/2026)

**Teste:** as 10 perguntas de `scripts/perguntas-fase2.json`, comparadas com os 9 documentos aprovados. Cada documento foi dividido em um pedaço por seção (88 pedaços, sem as seções "Teste-se"). A busca foi só vetorial (cosseno), em memória, sem banco. É uma **prévia** para escolher o modelo, não a prova oficial da fase.

**Máquina:** notebook, **100% CPU**. A GPU estava fora do ar: o kernel `7.0.0-1022-oem` não tinha o módulo da NVIDIA.

| Modelo (ID) | Prefixos | Acertos no top-3 | Injeções | Dimensões | Tempo (88 pedaços) |
|---|---|---|---|---|---|
| `nomic-embed-text:v1.5` (`0a109f422b47`) | não | 6/10 | ❌ ❌ (posições 51 e 10) | 768 | 67 s |
| `nomic-embed-text:v1.5` | `search_query:` / `search_document:` | 7/10 | ❌ ❌ (posições 44 e 7) | 768 | 79 s |
| `embeddinggemma:300m` (`85462619ee72`) | não | 8/10 | ✅ ✅ (posições 2 e 1) | 768 | 55 s |
| **`embeddinggemma:300m`** | `task: search result \| query: ` / `title: none \| text: ` | **8/10** | ✅ ✅ (posições 2 e 1) | 768 | 51 s |

**Erros que sobraram no escolhido** (o trecho certo ficou em 4º nas duas):
- `escutar-local`;
- `documento-da-ordens`.

São candidatas para a busca por palavra.

**Decisão do Juan:** `embeddinggemma:300m`, com prefixos. O `nomic-embed-text` foi removido.

**Por que ele ganhou:** o embeddinggemma é multilíngue (mais de 100 línguas). O nomic perdeu o trecho certo nas perguntas de injeção, que têm texto em maiúsculas e "ordens" misturadas.

**Depois de corrigir a GPU (mesmo dia):** com o módulo da NVIDIA instalado para o kernel OEM e o notebook reiniciado, o `ollama ps` mostra `embeddinggemma:300m` com **100% GPU**. Com o modelo já carregado, 88 textos levam **2,2 s**, contra cerca de 51 s na CPU. A primeira chamada depois do boot levou 74 s, por causa da carga inicial.
