# Laboratório de IA com segurança desde o começo

## O que é

Um conjunto de IA montado e operado em casa. Os modelos rodam nos meus computadores, respondem com base em documentos e usam ferramentas como agentes. Um gateway decide para onde cada pergunta pode ir.

> Esta é a vitrine pública de um repositório privado. Ficaram de fora endereços, portas próprias, regras de rede, lacunas de segurança abertas e tudo o que é pessoal ([ADR-009](decisoes/ADR-009-vitrine-publica.md)). Algumas páginas citam documentos privados, como o plano e o inventário. Eles não estão aqui.

## Por que

Aprendo construindo. Quero explicar cada peça, e não só rodar comandos. Por isso cada fase tem:

- um **critério de pronto** definido antes de começar;
- uma **prova por script** que tenta derrubar o próprio sistema;
- uma **decisão escrita** (ADR) com o motivo, quando há o que decidir;
- uma **aula** que ensina o que está por trás.

## Como funciona

```
                 ┌───────────────────────────────────────┐
 pergunta ──────►│  Gateway (LiteLLM)                    │
 + rótulo de     │  · porteiro: só passa o permitido     │
   sensibilidade │  · sem rótulo, a pergunta é sensível  │
                 └───────┬───────────────┬───────────┬───┘
              sensível ou│        público│    público│
              público    ▼               ▼           ▼
              ┌────────────────┐ ┌──────────────┐ ┌──────────────────┐
              │ Notebook       │ │ PC (8 GB)    │ │ Nuvem gratuita   │
              │ Ollama 3–4B    │ │ Ollama 7–8B  │ │ só dado público  │
              │ (sempre ligado)│ │              │ │ (gasto R$ 0)     │
              └────────────────┘ └──────────────┘ └──────────────────┘

 Ao redor do gateway:
   RAG      PostgreSQL + pgvector, busca híbrida, resposta com a fonte citada
   Agentes  ferramentas só de leitura, por MCP e em código próprio
   Operação painel das chamadas, provas diárias, backup cifrado
```

Os serviços escutam só em `127.0.0.1`. O acesso de fora da máquina é por uma rede privada cifrada (Tailscale). Se o PC não responder, o gateway volta para o notebook.

## As fases

| Fase | O que entrou | Prova | Decisões |
|---|---|---|---|
| 0 · Fundação segura | Serviços só em `127.0.0.1`, acesso pela rede privada, imagens fixadas por digest | Portas fechadas para a rede de casa | [ADR-001](decisoes/ADR-001-acesso-so-via-tailscale.md), [ADR-002](decisoes/ADR-002-saif-como-referencia-de-seguranca.md) |
| 1 · O LLM por dentro | Tokens, temperatura, GPU e alucinação, medidos com modelos locais | [`resultados/`](resultados/), arquivos `fase1-*` | [ADR-003](decisoes/ADR-003-claude-code-no-segundo-cerebro.md) |
| 2 · RAG local | Curadoria, embeddings, pgvector, busca híbrida, resposta com a fonte | Busca **10/10** no top-3, com perguntas de ataque | [ADR-004](decisoes/ADR-004-pgvector-e-nao-banco-vetorial-separado.md) |
| 3 · Gateway e nuvem | Segunda máquina atrás de três travas, LiteLLM, regra de sensibilidade | Regra `sensivel` **6/6**, e o teste falha se a regra for desligada | [ADR-005](decisoes/ADR-005-pc-windows-como-motor-de-modelos.md) a [ADR-009](decisoes/ADR-009-vitrine-publica.md) |
| 4 · Agentes e MCP | Ferramenta de consulta só de leitura, detector de instrução escondida, anotações pessoais consultadas só por modelo local | 17 ataques à ferramenta, todos barrados ([diário](diario/fase-4-agentes-mcp.md)) | [ADR-010](decisoes/ADR-010-segundo-cerebro-no-pc.md) |
| 5 · Operar e pensar em escala | Painel das chamadas, primeiro agente escrito do zero, rotinas diárias, backup cifrado | Painel **26/26** e backup restaurado sem diferença ([diário](diario/fase-5-operar-escala.md)) | [ADR-011](decisoes/ADR-011-langfuse-como-painel-de-chamadas.md), [ADR-012](decisoes/ADR-012-antigravity-cli-como-segunda-porta.md) |
| 6 · Construir agentes | **Em andamento:** os padrões de agentes em código próprio, a começar por um relatório da manhã | Ainda sem prova de fim de fase ([aula 12](laboratorio/aula-12-construir-agentes.md)) | |

## Segurança

A referência é o **SAIF**, o framework de segurança de IA do Google. Cada fase marca os riscos que toca e fecha respondendo às mesmas cinco perguntas. O mapa está em [`seguranca/SAIF.md`](seguranca/SAIF.md), e as revisões ficam nos [diários](diario/).

Regras do projeto:

- **Dado pessoal não vai do código para a nuvem.** Automações usam modelo local, e um teste prova que o gateway recusa o resto. O uso interativo de um assistente de código é um risco aceito e escrito ([ADR-003](decisoes/ADR-003-claude-code-no-segundo-cerebro.md)), com exceções registradas na [ADR-012](decisoes/ADR-012-antigravity-cli-como-segunda-porta.md).
- **Na dúvida, é sensível.** Um pedido sem rótulo é tratado como sensível.
- **Saída de modelo não é executada sem revisão humana.** Agentes têm permissão mínima.
- **Programa baixado da internet** tem versão fixada e hash ou assinatura conferidos antes de rodar.

## O que há em cada pasta

| Pasta | O que é | Por que existe | Como usar |
|---|---|---|---|
| [`laboratorio/`](laboratorio/README.md) | Aulas e [glossário](laboratorio/glossario.md) | Explicar cada peça para quem não é da área | Siga a trilha do índice. A [página "numa empresa"](laboratorio/numa-empresa.md) fecha o percurso |
| [`decisoes/`](decisoes/) | ADRs: uma decisão por arquivo | Lembrar o motivo e o que foi recusado | Leia a da fase que interessa |
| [`diario/`](diario/) | O que cada fase fez | Registrar o que deu certo e o que deu errado | Um arquivo por fase |
| [`resultados/`](resultados/) | Saídas das avaliações | Mostrar a prova com data | O nome diz a fase e o dia |
| [`dados/avaliacao/`](dados/avaliacao/) | Perguntas com gabarito | Medir antes de afirmar que melhorou | Usadas pelos `avaliar_*` |
| [`conceitos/`](conceitos/) | Notas de conceito e o documento do teste de injeção | Apoiar aulas e testes | O teste de injeção é falso de propósito |
| [`seguranca/`](seguranca/SAIF.md) | Mapa de riscos | Saber o que cada peça expõe | Lido no começo e no fim de cada fase |
| [`src/projeto_ai/`](src/projeto_ai/) | Código reutilizável: `base/`, `clientes/`, `rag/`, `ferramentas/`, `agente/` | Uma implementação só de cada coisa | Os scripts importam daqui |
| [`scripts/`](scripts/) | Programas que se rodam | Ingerir, avaliar e provar | `avaliar_*`, `provar_*`, `testar_*` |
| [`tests/`](tests/) | Testes automáticos | Pegar o que quebrou | `uv run pytest` |
| [`prompts/`](prompts/) | Textos de instrução dos modelos | Mudar o prompt sem mexer no código | Um arquivo por uso |
| [`infra/`](infra/) | Serviços em contêiner e o gateway | Subir o mesmo ambiente de novo | `infra/compose.yaml` |

## Como o projeto se organiza

O repositório privado segue o mesmo desenho em todos os projetos. Estes arquivos de trabalho não são publicados.

| Peça | O que é | Por que |
|---|---|---|
| Regras | O que o assistente de IA precisa saber para trabalhar ali | Não repetir a explicação a cada conversa |
| Estado | Uma página só com o agora | Parar e voltar no outro dia sem perder o fio |
| Histórico | O passado, que só cresce | Manter o estado curto |
| Decisões | As ADRs, publicadas aqui | Guardar o motivo |
| Tarefas | Uma por arquivo, com situação | Saber o que falta |

## Como rodar

O código é Python com [uv](https://docs.astral.sh/uv/). Ele precisa de Ollama, PostgreSQL com pgvector e, para o gateway, do LiteLLM (`infra/compose.yaml`). As variáveis ficam num `.env`, a partir dos `.env.example`.

```bash
uv sync
uv run scripts/teste_banco.py
```

## Licença

- **Código:** MIT ([`LICENSE`](LICENSE)).
- **Textos** (aulas, ADRs, diários, resultados): CC BY 4.0 ([`LICENSE-docs`](LICENSE-docs)). Pode reutilizar, desde que cite o autor.

Autor: Juan Salvador.
