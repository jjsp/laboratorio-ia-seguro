# Fase 5 · Operar e pensar em escala

**De 16 a 21/12/2026** (o plano previa fev–mar/2027) · gasto R$ 0

## O que foi feito
- **Estrutura:** código em subpacotes e as provas num comando só (`pytest`).
- **Ficha de parâmetros:** teto de saída no gateway e só 5 rotas no ar (aula 11, seção 1).
- **Painel:** Langfuse local, só com metadados (ADR-011).
- **Primeiro agente próprio:** ReAct em Python, só leitura, com o rastro no painel.
- **Operação:** provas às 5:30, retenção de 90 dias às 5:40, backup cifrado às 6:00, containers endurecidos.
- **Aulas:** as 12 no padrão "O que é, Por que, Como", e a página [Como isto rodaria numa empresa](../laboratorio/numa-empresa.md).

## Teste de pronto
"Existe a página 'Como isto rodaria numa empresa', que vira peça de portfólio para o LinkedIn."
- **Página:** escrita e commitada. A postagem está registrada na frente Marca Pessoal, para um chat próprio.
- **Provas (21/12):** 57 testes passam (55 sem o PC e 2 com ele); painel 26/26; restauração completa do backup sem diferença; uma conversa real no Open WebUI respondida pelo PC depois do endurecimento.
- **Na rodada final:** 56 de 57. O caso de controle que manda dado público ao Gemini voltou 503 (serviço deles fora); as recusas de dado sensível passaram.
- **Em acompanhamento (22/12):** a primeira execução das três rotinas novas pelo crontab.

## O que aprendi
1. **"Aceito" não é "gravado".** O Langfuse respondia 207 e recusava tudo. Só olhar o painel mostrou.
2. **Modelo pequeno com ferramenta inventa.** O `llama3.2` deu valores de contas sem ler o arquivo.
3. **Backup só vale restaurado.**
4. **Olhar o resultado e o estado.** O painel passava 26/26 com um container marcado como doente.

## O que deu errado ou surpreendeu
- Três rotas de contagem de tokens mandavam texto à nuvem sem passar pelo porteiro. Fechadas em 16/12.
- A primeira versão do backup não copiava nada se o Open WebUI estivesse parado. Corrigida com teste.
- A primeira versão da página saiu fora do padrão das aulas. O Juan cobrou e ela foi reescrita.

## Revisão SAIF (5 perguntas)
1. **Que dados novos entraram? Estão classificados?** O agente lê a avaliação de treino e as pendências de Finanças, **sensíveis**, só com modelo local. O painel recebe só metadados. O backup copia dados pessoais cifrados.
2. **Que componente novo entrou? Está no inventário, com versão fixada?** Sim: Langfuse (6 imagens por digest), o agente ReAct, o backup (`restic` 0.18.1) e o `pytest` fixado.
3. **Algum caminho novo por onde dado sensível pode sair da máquina?** Não. O agente recusa `OLLAMA_URL` que não seja local, o painel escuta só na própria máquina e o backup fica no HD interno.
4. **A saída do modelo é usada por outro sistema? Com que validação?** O agente escolhe a ferramenta: só há duas, só de leitura, com lista de permitidos, limite de 5 voltas e conteúdo marcado como dado.
5. **Existe um teste que ataca o que foi construído?** Sim: teto e rotas (12/12), porteiro, escape da marca de dado no agente e a frase-marcador que não pode aparecer no painel (26/26).

## Como seria numa empresa
Ver [a página](../laboratorio/numa-empresa.md).

## Fila (melhorias fora do critério)
- Segunda cópia do backup fora da máquina.
- Alerta quando uma rotina falha.
- ~~Revisão `code-review` de todo o código da fase~~ **feita em 22/12/2026** (`db46640..bb67625`, dois eixos, subagentes). Resultado abaixo; nenhum achado barra o fechamento.
- ClickHouse com disco só de leitura.

## Revisão geral do código da fase (22/12/2026)
Padrões e especificação, em `src/`, `scripts/`, `infra/` e `tests/` (62 arquivos). Leitura por subagente, com conferência por `grep` dos pontos de maior peso. Não rodei os testes de novo.

**Padrões (para a fila, sem urgência):**
- `agente/react.py:55` chama `ollama._post`, função privada. Criar uma função pública em `clientes/ollama.py`.
- `infra/litellm/porteiro_pedido.py:265-266` executa `print` e `_fechar_rotas()` ao importar o módulo. Funciona, mas é efeito colateral no import; o arquivo também junta 4 motivos de mudança.
- `scripts/provar_cerebro.py:74` e `:106` têm o IP do Tailscale escrito no código. Ler de variável de ambiente.
- `scripts/provar_painel.py:91` e `:159` passam a senha do ClickHouse na linha de comando (`docker exec --password`); variável de ambiente é mais segura.
- `ecossistema-ia/CLAUDE.md` não lista o subpacote `agente/`. Conferir com a skill `writing-for-agents`. **Feito em 22/12 (Fase 6).**
- `agente/ferramentas.py:11` lê o segundo cérebro (pasta privada), o que a regra da raiz proíbe entre projetos. Está coberto por ADR-003 (só modelo local), mas falta citar a ADR de exceção.
- `RAIZ = Path(__file__)...parents[N]` repetido em 6 arquivos, com formas diferentes.

**Especificação (o que o diário não deve dar por provado):**
- "Custo por volta" não existe; só tokens e tempo. Com modelo local o custo é zero, mas não está escrito.
- "Aprovação antes de ação que altera dado": não há mecanismo, só ferramentas de leitura. O controle é a ausência de ferramenta de escrita.
- A comparação `qwen3:4b` × `llama3.2` pode medir o teto de tokens do raciocínio (`pensar=True`), e não a capacidade de usar ferramentas.
- O teto de `max_tokens` foi provado só no notebook; PC, Gemini e Groq não têm prova.
- `rodar_provas.sh` diz "Sem modelo de fora", mas a rotina das 5:30 inclui provas que chamam o Gemini (o diário registra um 503) e o placar 26/26 do painel; se o Langfuse cair, a rotina fica vermelha.
- Escopo extra no diff, todo documentado: `hook_agy.py`, `mapa.py`, `conferir_aula.py`, `cartoes_vencidos.sh`, `_GuardaRotas` e limite de corpo no porteiro.

**Não conferido pela revisão:** `mapa.py`, `hook_agy.py`, `conferir_aula.py`, `provar_teto_e_rotas.py`, os testes e `base/prompts.py`.

## Próximo passo
Fase 6, construir agentes: `contexto/fases/fase-6-construir-agentes.md`.
