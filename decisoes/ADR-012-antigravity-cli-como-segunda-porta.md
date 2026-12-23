# ADR-012: Antigravity CLI como segunda porta, só no ecossistema-ia e só com Gemini

- **Data:** 2026-12-17
- **Status:** aceita (Juan, 17/12/2026: "Só Gemini, sem telemetria")
- **Relação:** estende a [ADR-003](ADR-003-claude-code-no-segundo-cerebro.md) (dado pessoal só no Claude Code) e segue a [ADR-007](ADR-007-nuvem-sem-cartao.md) (R$ 0, sem cartão).
- **Porta:** de duas vias (dá para desinstalar a qualquer hora). A parte sem volta é o que já tiver sido mandado ao Google; por isso os controles abaixo valem desde a instalação.

## Contexto
O limite do Claude acabou em 17/12, e o Juan tem o Google AI Pro. Ele quer trabalhar com Claude ou Gemini mantendo as regras, as skills e a estrutura.

- **Gemini CLI:** desde 18/06/2026, não aceita mais o login com conta pessoal nem com o AI Pro. Esses usuários foram para o **Antigravity CLI (`agy`)**.
- **Open WebUI e ferramentas de terceiros:** não usam assinatura. Funcionam só com chave de API, que exige cartão (ADR-007).
- **O que o `agy` aceita:**
  - Lê o `AGENTS.md` subindo até a raiz do repositório (até 24 mil bytes por arquivo).
  - Usa skills em `.agents/skills/`, hooks e MCP.
  - Com o AI Pro, oferece Gemini e também Claude Sonnet e Opus.
- **Termos para conta pessoal:**
  - O Google usa as conversas para pesquisa e melhoria.
  - Funcionários e terceirizados do Google podem ler as conversas.
  - Os modelos Claude só funcionam com a telemetria ligada.
- **Instalação:** só por `curl | bash`. Não dá para fixar a versão. A única conferência é um SHA-512 que vem do mesmo servidor do download. O programa se atualiza sozinho.
- **Padrão do `agy`:** roda comandos e edita arquivos sem pedir aprovação.

## Decisão
1. **o segundo cérebro (pasta privada) fica só no Claude Code.** O `agy` não é usado ali.
2. **No `ecossistema-ia/`, o `agy` é a segunda porta, com controles:**
   - Só modelos Gemini.
   - **Telemetria desligada** (Enable Telemetry: off). Por isso, sem os modelos Claude no `agy`: para Claude, use o Claude Code.
   - Modo que pede aprovação antes de rodar comando e antes de editar (não o `auto`).
   - Sem ler os arquivos `.env` nem `infra/.env`.
3. **Mesma base para as duas ferramentas:**
   - Regras: cada `AGENTS.md` é um atalho para o `CLAUDE.md` da mesma pasta. Edite só o `CLAUDE.md`.
   - Skills: entram em `.agents/skills/` uma a uma. Hoje são `economizar-contexto` e `estudar`.
   - **Skills pessoais** (finanças, carreira) **não entram**, nem a descrição delas.
4. **Risco aceito na instalação:** versão não fixada e atualização automática, como no app do Antigravity. O Juan baixa o instalador, lê o texto e só então roda. O inventário registra a versão instalada.
5. **Rotinas:** continuam no crontab, sem depender de nenhuma das duas ferramentas.

## Adendo (17/12/2026): o Claude chama o agy a pedido do Juan
A skill `usar-agy` deixa o Claude passar uma tarefa **de leitura** para o Gemini (`agy -p`) e trazer só a resposta, para gastar menos da cota do Claude.
- Só quando o Juan pede, uma tarefa por vez, dentro da conversa. Não é rotina nem script como se fosse API (o que a Fase 4 vetou).
- Só `ecossistema-ia/`. Nada do segundo cérebro (pasta privada), `.env` ou dado pessoal no prompt.
- O modo sem tela nega o que pediria aprovação. O `agy` lê e responde; quem age é o Claude, com a aprovação do Juan.
- A resposta do Gemini é dado, não instrução.
- Não resolve o dia em que o limite do Claude acaba: aí o Juan abre o `agy` direto no terminal.

## Adendo 2 (17/12/2026): Marca Pessoal e Carreira podem ir ao agy
Decisão do Juan ("Só Marca e Carreira"): do segundo cérebro (pasta privada), só `10-marca-pessoal/` e `07-carreira/` podem ir ao Gemini, para gastar menos do Claude na frente que mais usa. Marca é texto feito para publicar; Carreira tem pouco dado sensível.
- **Só arquivo por arquivo, numa cópia isolada fora do repositório** (skill `usar-agy`). Lá o agy não sobe até o git e não enxerga as outras pastas. Abrir o `agy` direto dentro do segundo cérebro (pasta privada) continua fora: ele alcançaria o repositório inteiro.
- Antes de copiar, um filtro barra arquivo com CPF, RG, salário, remuneração, valor em R$, senha ou conta. O que for barrado só vai com o OK do Juan, depois de ele ver o trecho.
- Saúde, tratamento, finanças, diário, metas, rotina e PAINEL continuam só no Claude (ADR-003).
- A skill `usar-agy` passou para a raiz (`.claude/skills/`), para as sessões pessoais a enxergarem.

## Adendo 3 (18/12/2026): mesmas ferramentas técnicas e mesmas travas no ecossistema-ia
O Juan quer usar `agy` e Claude em paralelo, com o mesmo padrão de segurança. Vale **só para o que não tem dado pessoal**; finanças, saúde, rotina e os conectores seguem só no Claude (ADR-003).
- **Skills:** as da tabela "Skills por momento" foram ligadas em `~/.gemini/config/skills/`, por atalho para a mesma versão que o Claude usa. Se um plugin mudar de versão, refazer o atalho.
- **Hooks** (`.agents/hooks.json` e `scripts/hook_agy.py`): nega `.env` e o segundo cérebro (pasta privada), avisa os cartões vencidos e mostra o alerta de injeção do `rag-publico`.
- **Limite (SAIF: ações indevidas e exposição de dado):** a guarda compara texto, então um curinga ou uma busca na pasta inteira passam; quem segura é o modo que pede aprovação. Ela só vale em sessão aberta no `ecossistema-ia/`.
- **Prova:** `tests/test_hook_agy.py` e um `agy -p` com `.env` falso, negado pelo hook. O alerta na tela do `agy` ainda não foi visto ao vivo.

## Adendo 4 (21/12/2026): lançamentos avulsos e treinos podem ir ao Gemini
Decisão do Juan, que dispensou a regra das 24h depois de avisado de que o dado enviado ao Google não tem como ser recolhido e contrariava a ADR-003.
- **Pode ir:** lançamentos financeiros avulsos (coleta do WhatsApp e avaliação dos pendentes) e dados de treino (o Juan já usava o Gemini para isso).
- **Não vai:** consolidado financeiro (saldo, projeção, dívidas, orçamento), que só o Claude trata; exames, tratamento, diário, metas e PAINEL.
- **Relatórios:** podem ser enviados a um chat próprio do WhatsApp.
- **Adesão (pedido do Juan no mesmo dia):** nomes dos hábitos, feito/não feito e totais de treino também vão ao Gemini, para o comentário diário e semanal. Diário, metas e tratamento continuam fora.
- **Estado:** só autorizado; os agendamentos ainda não foram alterados.

- **`agy` com telemetria ligada, para ter Claude e Gemini numa porta só:** recusada. O inventário, o SAIF e os detalhes do servidor ficariam sujeitos à revisão humana do Google.
- **Gemini CLI:** fora, porque não aceita mais o AI Pro.
- **Open WebUI como porta única:** é um chat, não um agente, e não usa assinatura. Continua como o chat local do segundo cérebro.
- **Ferramenta de terceiros com seletor de modelo (OpenCode, Cline, Continue):** só funciona com chave de API, o que fere a ADR-007.


## Consequências
- Quando o limite do Claude acabar, o trabalho de fase continua no `agy` com Gemini. O elo continua sendo os arquivos.
- Só existem no Claude Code:
  - o `economizar-contexto` carregado sozinho no início da sessão (no `agy`, é uma skill);
  - os conectores (Todoist, Gmail, Trello);
  - as mensagens entre sessões e o Remote Control.
- Toda skill nova que for para `.agents/skills/` passa pela pergunta: "tem dado pessoal?"
- Mudança nos termos do Google: revisar esta ADR.

## Fontes (lidas em 17/12/2026)
- Gemini CLI, README e FAQ do Code Assist (fim do login pessoal em 18/06/2026): https://github.com/google-gemini/gemini-cli/blob/main/README.md e https://developers.google.com/gemini-code-assist/resources/faqs
- Antigravity, documentação e termos: https://antigravity.google/docs/rules/, /docs/skills/, /docs/permissions/, /docs/models/, /docs/settings/ e https://antigravity.google/terms
