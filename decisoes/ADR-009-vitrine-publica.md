# ADR-009: o que entra na vitrine pública do laboratório

- **Data:** 2026-12-14
- **Versão pública:** a lista da varredura foi descrita sem os padrões literais, para a própria ADR não disparar a varredura.
- **Status:** aceita pelo Juan em 14/12/2026, depois da revisão da sessão principal. Quem cria o repositório e publica é o Juan.
- **Fase:** fechamento da 3. Segue a trilha profissional (`PLANO.md`, seção 8) e a [ADR-001](ADR-001-acesso-so-via-tailscale.md) (este repositório continua sem remoto).

## Contexto
O laboratório já tem o que o mercado quer ver: decisões escritas (ADRs), provas que atacam o próprio sistema, aulas e código. Mas tudo está num repositório privado, sem remoto, cheio de detalhes da casa: IPs, nomes de máquina, regras de firewall, lacunas abertas, o estado do dia a dia e ligações com o segundo cérebro. A seção 8 do `PLANO.md` pediu uma **vitrine**: uma cópia limpa, num repositório **separado**.

Uma varredura em 14/12 (IPs do Tailscale, nomes de máquina, a porta do proxy do PC, caminhos da pasta do usuário e menções ao segundo cérebro) achou detalhes em 23 dos 82 arquivos versionados.

## Decisão

### O que entra
| Pasta ou arquivo | Como |
|---|---|
| `src/projeto_ai/`, `scripts/` (menos `scripts/rotinas/`), `pyproject.toml`, `uv.lock` | Como está, depois da varredura |
| `infra/compose.yaml`, `infra/litellm/config.yaml`, `infra/litellm/porteiro_pedido.py`, os `.env.example` | Como está: só portas padrão dos programas, em `127.0.0.1`. Os `.env.example` só com o nome das variáveis e valores genéricos (endereço local, nome do banco). Nenhum endereço da casa: o `OLLAMA_PC_URL` fica vazio, com o formato num comentário (corrigido em 14/12, também neste repositório) |
| `decisoes/`: ADR-001, 002, 004, 006, 007, 008 e esta | Como está, depois da varredura |
| `decisoes/`: ADR-003 e ADR-005 | **Versão limpa:** sem IPs, porta do proxy, nomes de máquina e detalhes do segundo cérebro. A decisão e o porquê ficam |
| `laboratorio/` (aulas 00–09 e glossário) | Varredura; nas aulas 01, 05, 08 e 09, trocar IP, porta própria e nome de máquina por termos genéricos ("o IP do servidor", "a porta do proxy"). Na aula 05, o nome do banco usado como exemplo vira "um banco" (nome de cliente ou empregador não entra) |
| `diario/` (fases 0–3) | Versão limpa (o da Fase 0 tem o endereço do Open WebUI) |
| `resultados/` | Como está: são as provas, com perguntas e respostas sobre documentos públicos |
| `seguranca/SAIF.md` | Como está, depois da varredura: é o mapa de riscos, sem as lacunas abertas |
| `conceitos/` | Como está |
| Um `README.md` novo | Escrito para a vitrine: o que é o laboratório, a arquitetura em um desenho, as fases e onde estão as provas |

### Como citar o segundo cérebro
A separação entre dado público e dado pessoal é o ponto forte do laboratório e **fica** na vitrine. Só o nome da pasta muda: na cópia, ela vira **"o segundo cérebro (pasta privada)"** em todo arquivo (aulas 01, 05 e 08, `src/projeto_ai/rag.py` e o que mais a varredura achar). Assim a varredura continua rígida, sem exceção.

### O que não entra
- `contexto/` inteiro (`ESTADO.md`, `HISTORICO.md`, `COMO-TRABALHAMOS.md` e os briefings): é o dia a dia e as decisões pessoais.
- `PLANO.md`: tem a ponte com as finanças, a carreira e o segundo cérebro. A vitrine conta as fases no `README.md` novo.
- `CLAUDE.md` deste repositório e o da raiz.
- `infra/pc-windows/` (regra do Tailscale, Caddyfile, passo a passo do Windows) e `seguranca/inventario.md` (versões, portas e IPs, tudo junto, é um mapa para quem quer atacar).
- `seguranca/avaliacao-2026-12-01.md`: lacunas de segurança abertas.
- **Trecho de lacuna aberta dentro de um arquivo que entra** (16/12/2026): envolvido por ``, o trecho é retirado pelo `montar_vitrine.py`. Um aviso de risco residual no formato das ADRs (⚠️ seguido do título em negrito) fora dos marcadores trava a varredura (falha fechada).
- `scripts/rotinas/`: rotinas pessoais (finanças, treino).
- Qualquer `.env`, qualquer coisa do segundo cérebro (pasta privada).
- Nome de cliente ou de empregador, em qualquer arquivo.

### Como publicar (cada vez)
1. Montar a cópia numa pasta **fora** de `projeto-ai/`, só com a lista acima. O histórico do git **não** vai junto: a vitrine começa com um commit novo.
2. Varredura automática na cópia. Resultado zero, ou não publica:
   - **chaves:** `sk-`, `AQ.`, `AIza`, `gsk_`, `Bearer`;
   - **rede:** IPs do Tailscale e da rede local, o domínio da rede privada, nomes de máquina, a porta do proxy do PC;
   - **pessoal:** caminhos da pasta do usuário, o usuário do sistema, o e-mail pessoal, o segundo cérebro (pasta privada), nomes de clientes e de empregadores.
3. O Juan revisa **arquivo por arquivo** e só então cria o repositório e publica.

### Autor e licença (recomendação da revisão de 14/12; o Juan confirma ao publicar)
- **E-mail dos commits:** o e-mail "noreply" que o GitHub oferece, configurado só no repositório da vitrine (`git config user.email`). O e-mail pessoal não aparece no histórico público.
- **Licença:** MIT para o código e CC BY 4.0 para os textos (aulas, ADRs, diário). Qualquer um pode reutilizar, desde que cite o autor. Sem licença, ninguém pode reutilizar legalmente.

## Consequências
- O laboratório vira evidência pública para a carreira, sem abrir o mapa da casa.
- A vitrine fica sempre um pouco atrás deste repositório: é atualizada por fase, não por commit.
- Manter duas versões de ADR-003 e ADR-005 dá trabalho. Alternativa futura: escrever as ADRs novas já sem detalhes da casa, com os detalhes num anexo privado.

## Alternativas consideradas
- **Publicar este repositório:** mais simples, mas o histórico do git guarda tudo o que já passou por ele, inclusive o que for limpo depois. Recusada.
- **Só um post ou um PDF:** sem código nem provas, a evidência fica fraca. Recusada.
- **Esperar o fim do laboratório (Fase 5):** perde a vitrine durante a busca por trabalho. Recusada: começa agora e cresce por fase.
