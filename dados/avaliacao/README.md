# Perguntas de avaliação

Os gabaritos das provas: cada pergunta com a resposta esperada e, no RAG, o trecho que a busca deve achar. **Só dado público.**

| Arquivo | Quem usa | O que mede |
|---|---|---|
| `perguntas-fase1.json` | `scripts/comparar_modelos.py` | 5 perguntas que revelam um comportamento do modelo (aula 03) |
| `perguntas-fase2.json` | `scripts/avaliar_fase2.py`, `scripts/avaliar_respostas_fase2.py` | 10 perguntas da busca pública, 2 com tentativa de injeção (aula 08). Pronto: trecho certo no top-3 em ≥ 7/10; hoje, híbrida 10/10 |

**Fica fora daqui, de propósito:** a pergunta do segundo cérebro usada em `scripts/provar_cerebro.py`. Ela é sobre a vida do Juan e não entra na vitrine.

Mudar um gabarito muda a régua: registre o motivo no commit e rode a prova de novo.
