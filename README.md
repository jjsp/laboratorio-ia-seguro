# Laboratório de IA com segurança desde o começo

Um ecossistema de IA montado e operado em casa, fase a fase: modelos locais, RAG com avaliação, um gateway que decide para onde cada pergunta pode ir e um mapa de riscos que acompanha cada passo.

O foco não é só fazer funcionar. Cada fase tem um **critério de pronto definido antes de começar**, uma **prova por script** que tenta derrubar o próprio sistema e uma **decisão escrita** (ADR) explicando o porquê.

> Esta é a vitrine pública de um repositório privado. Ficaram de fora endereços, portas próprias, regras de rede, lacunas de segurança abertas e tudo o que é pessoal ([ADR-009](decisoes/ADR-009-vitrine-publica.md)). Algumas páginas citam documentos privados (o plano, o inventário, a avaliação de lacunas). Esses documentos não estão aqui.

## A arquitetura

```
                 ┌──────────────────────────────────────┐
 pergunta ──────►│  Gateway (LiteLLM, só em 127.0.0.1)  │
 + rótulo de     │  · porteiro de pedido (lista do que   │
   sensibilidade │    é permitido, não do que é proibido)│
                 │  · regra "sensível": padrão sensível  │
                 └───────┬───────────────┬───────────┬───┘
                         │               │           │
              sensível ou│        público│    público│
              público    ▼               ▼           ▼
              ┌────────────────┐ ┌──────────────┐ ┌──────────────────┐
              │ Notebook       │ │ PC (8 GB)    │ │ Nuvem gratuita   │
              │ Ollama 3–4B    │ │ Ollama 7–8B  │ │ só dado público  │
              │ (sempre ligado)│ │ atrás de três│ │ (gasto R$ 0)     │
              └───────┬────────┘ │ travas       │ └──────────────────┘
                      │          └──────────────┘
                      ▼
         RAG: PostgreSQL + pgvector, busca híbrida,
         usuário do banco só de leitura, resposta com a fonte citada
```

Tudo escuta só em `127.0.0.1`, e o acesso de fora da máquina é só por uma rede privada cifrada (Tailscale). Se o PC não responder, o gateway volta sozinho para o notebook.

## As fases

| Fase | O que entrou | Prova | Decisões |
|---|---|---|---|
| 0 · Fundação segura | Serviços só em `127.0.0.1`, acesso pela rede privada, imagens fixadas por digest | Portas fechadas pela rede de casa | [ADR-001](decisoes/ADR-001-acesso-so-via-tailscale.md), [ADR-002](decisoes/ADR-002-saif-como-referencia-de-seguranca.md) |
| 1 · O LLM por dentro | Tokens, temperatura, GPU e alucinação, medidos com modelos locais | [`resultados/fase1-*`](resultados/) | [ADR-003](decisoes/ADR-003-claude-code-no-segundo-cerebro.md) |
| 2 · RAG local | Curadoria, embeddings, pgvector, busca híbrida, resposta com a fonte citada | Busca **10/10** no top-3, com perguntas de ataque | [ADR-004](decisoes/ADR-004-pgvector-e-nao-banco-vetorial-separado.md) |
| 3 · Gateway e nuvem | Segunda máquina atrás de três travas, LiteLLM com controles de cadeia de suprimentos, regra de sensibilidade | Mesma prova nos 3 motores; regra `sensivel` **6/6**, e o teste falha se a regra for desligada | [ADR-005](decisoes/ADR-005-pc-windows-como-motor-de-modelos.md) a [ADR-008](decisoes/ADR-008-regra-de-sensibilidade-no-gateway.md) |
| 4 · Agentes e MCP | Em andamento | | |
| 5 · Operar e pensar em escala | Planejada | | |

## Segurança

A referência é o **SAIF**, o framework de segurança de IA do Google. Cada fase marca os riscos que toca e fecha respondendo às mesmas cinco perguntas. O mapa de riscos está em [`seguranca/SAIF.md`](seguranca/SAIF.md), e as revisões de fim de fase ficam nos [diários](diario/).

Alguns princípios que aparecem em todo o código:
- **Dado pessoal só passa por modelo local.** Na nuvem, só documento público. O gateway recusa o resto, e um teste prova isso.
- **Na dúvida, é sensível.** Um pedido sem rótulo é tratado como sensível.
- **Saída de modelo não é executada sem revisão humana.** Agentes têm permissão mínima.
- **Programa baixado da internet:** versão fixada, assinatura ou hash conferido e quarentena antes de usar.

## Por onde começar

| Quero… | Abra |
|---|---|
| entender o porquê de cada peça | [`laboratorio/`](laboratorio/README.md): uma aula por fase, no formato O que fizemos / Por que / Tema / Explique em uma frase |
| ver as decisões | [`decisoes/`](decisoes/) |
| ver o que deu certo e o que deu errado | [`diario/`](diario/) |
| ver as provas | [`resultados/`](resultados/) e [`scripts/`](scripts/) (`avaliar_*`, `provar_*`, `testar_*`) |
| ler o código | [`src/projeto_ai/`](src/projeto_ai/) |

## Como rodar

O código é Python com [uv](https://docs.astral.sh/uv/). Ele precisa de Ollama, PostgreSQL com pgvector e, para a Fase 3, do LiteLLM (`infra/compose.yaml`). As variáveis ficam num `.env`, a partir dos `.env.example`.

```bash
uv sync
uv run scripts/teste_banco.py
```

## Licença

- **Código:** MIT ([`LICENSE`](LICENSE)).
- **Textos** (aulas, ADRs, diários, resultados): CC BY 4.0 ([`LICENSE-docs`](LICENSE-docs)). Pode reutilizar, desde que cite o autor.

Autor: Juan Salvador.
