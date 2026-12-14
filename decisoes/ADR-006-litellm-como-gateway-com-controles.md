# ADR-006: LiteLLM como gateway, com controles de cadeia de suprimentos

- **Data:** 2026-12-11
- **Status:** aceita (Juan, 11/12/2026). Assinatura da imagem conferida pelo Juan no mesmo dia (cosign v3.1.5)
- **Fase:** 3, passo 2. Segue a [ADR-001](ADR-001-acesso-so-via-tailscale.md) (só `127.0.0.1`) e a [ADR-005](ADR-005-pc-windows-como-motor-de-modelos.md) (PC atrás de três travas).

## Contexto
A Fase 3 precisa de uma porta única para os modelos: o notebook, o PC e, depois, a nuvem (Claude e Gemini). O `PLANO.md` escolheu o **LiteLLM**, o gateway de código aberto mais usado no mercado.

Ao abrir o passo 2, vimos que o LiteLLM sofreu **dois ataques à cadeia de suprimentos em 2026**:
- **Março:** as versões 1.82.7 e 1.82.8 do pacote no PyPI roubavam credenciais da máquina. A imagem Docker oficial não foi atingida.
- **Outubro:** a versão 1.107.0 saiu infectada no PyPI **e** nas imagens Docker (`v1.107.0`, `latest`, `main-latest`, `main-stable`), por cerca de 2h30 em 21/10. O invasor entrou por uma instalação do próprio LiteLLM exposta na internet e achou tokens **nos logs**: um token foi parar lá porque o log guardava o corpo das respostas. Ele montou o lançamento a partir de um repositório com nome quase igual (`Berri-AI/litellm`).
- **Depois de outubro,** o projeto passou a assinar as imagens com **cosign sem chave guardada** (*keyless*, ligado ao fluxo de lançamento no GitHub), tornou as etiquetas imutáveis e recomenda fixar a versão exata ou o digest e conferir a assinatura.

O gateway é um alvo valioso: ele vai guardar as chaves de API e ver todos os pedidos. Riscos SAIF: *Model Source Tampering* e *Insecure Integrated Component*.

## Decisão
Usar o LiteLLM, **só** dentro dos controles abaixo. Se um deles não puder ser cumprido, o gateway não sobe.

### Que imagem entra
1. **Só a imagem Docker oficial** (`ghcr.io/berriai/...`), **nunca** o pacote do PyPI no ambiente `uv` do projeto. O pacote rodaria com acesso ao `.env` e ao banco; o container, não.
2. **Versão escolhida:** `v1.108.20`, imagem sem root (`litellm-non_root`), fixada pelo **digest**:
   `ghcr.io/berriai/litellm-non_root@sha256:ff2a43d337563672cde1d26d9b53fcf0bd90758cc9a33765ba3e8114a2b13d67`
   - A linha 1.108 recebe só correções.
   - Publicada em 27/11/2026: tem **14 dias**, e nenhum alerta apareceu sobre ela.
3. **Regra para atualizar:** só uma versão com **14 dias ou mais**, sem alerta de segurança e com a **assinatura conferida**. Nunca `latest`, `main-stable` ou `main-latest`. Trocar o digest é uma decisão registrada no inventário.

### Como ele roda
4. **Só em `127.0.0.1:4000`.** De fora da máquina, só pelo Tailscale, e só se um dia for preciso.
5. **Container fechado:** sistema de arquivos só de leitura, sem nenhuma capacidade extra do Linux (`cap_drop: ALL`, `no-new-privileges`), e só o arquivo de configuração montado, também só de leitura. Nenhuma pasta do projeto, nenhum `.env` do projeto, nenhum acesso ao Docker.
6. **Segredos mínimos:** o container recebe só a chave mestra do gateway e a chave do proxy do PC, num `.env` próprio (`infra/litellm/.env`, fora do git). Sem banco de dados por enquanto. O banco só entra quando a nuvem entrar, para o teto por chave, com usuário próprio e nova revisão.
7. **Sem chamadas que ninguém pediu:** a tabela de preços é a que vem dentro da imagem (`LITELLM_LOCAL_MODEL_COST_MAP=True`), sem buscar na internet ao iniciar. Telemetria desligada.

### O que ele registra (lacuna L5)
8. **Log sem corpo:** quem chamou, quando, qual modelo respondeu, tempo, tokens e custo. **Nunca** a pergunta nem a resposta (`turn_off_message_logging`). Foi pelo log que o ataque de outubro achou os tokens.

### Para onde ele manda (passo 2)
9. **Um nome, dois motores.** O RAG pede `rag-resposta`. O gateway tenta o PC (`llama3.1:8b`, com a chave da ADR-005) com tempo curto de espera e, se falhar, manda para o notebook (`llama3.2`). A busca (embeddings) continua direto no notebook.
10. **A nuvem não entra neste passo.** Ela vem no passo 3, com a regra que barra `sensivel`. O gasto ficou em R$ 0, sem cartão ([ADR-007](ADR-007-nuvem-sem-cartao.md)).
11. **Porteiro de pedido (acrescentado em 14/12, bloco 4).** O pedido só pode ter os nomes lógicos da configuração, os campos que o nosso código usa e nenhuma credencial (`infra/litellm/porteiro_pedido.py`, montado só para leitura). Motivo: a prova campo a campo (`scripts/provar_roteamento_gateway.py`) achou dois furos que a lista de proibidos do próprio LiteLLM não pega: `api_key` no pedido e o nome real da máquina no lugar do lógico. Campo novo legítimo entra na lista com revisão. Ao atualizar a imagem, rodar a prova de novo: o porteiro depende de detalhes internos do LiteLLM (`proxy_server_request`, `requester_metadata`).

## Antes de subir (bloco 2)
Conferir a assinatura da imagem com o cosign, pelo digest, com a identidade exata que o LiteLLM publica (`--certificate-identity https://github.com/BerriAI/project-releaser/.github/workflows/release.yml@refs/heads/main`, `--certificate-oidc-issuer https://token.actions.githubusercontent.com`).
- O cosign é baixado do lançamento oficial do sigstore, com o hash conferido.
- Se a imagem sem root não tiver assinatura válida, vale a imagem padrão da mesma versão, desde que ela tenha.
- Lição do próprio incidente: a imagem infectada de outubro tinha assinatura válida com a chave antiga. **Assinatura confere quem publicou; não prova que o lançamento era legítimo.** Por isso a quarentena de 14 dias junta com a assinatura.

**Resultado (11/12/2026, rodado pelo Juan):** assinatura válida para o digest `ff2a43d3…`, emitida para `BerriAI/project-releaser` (fluxo `release`, `refs/heads/main`), com registro no log de transparência do Sigstore em 27/11/2026 21:35 UTC, o dia do lançamento.

## Alternativas consideradas
- **Gateway próprio em Python:** poucas peças e nenhuma dependência grande. Mas foge do padrão de mercado que a fase quer ensinar, e os erros de segurança passariam a ser nossos. **Fica como plano B** (gatilho abaixo).
- **Pacote do PyPI no `uv`:** descartado. Foi o canal dos dois ataques, e rodaria com acesso a tudo o que o projeto acessa.
- **Serviços de gateway na nuvem (OpenRouter e parecidos):** descartados. Todo pedido passaria por mais uma empresa, o que contraria a regra do dado sensível.

## Consequências
- ✅ Aprende-se o gateway que o mercado usa, com os controles que uma empresa exigiria depois desses ataques.
- ✅ Se uma imagem futura vier infectada, o estrago fica limitado: ela só vê o que está no container (duas chaves e a configuração), e o crédito da nuvem será pré-pago, sem recarga.
- ⚠️ A rede do container é a do host (`network_mode: host`), para alcançar o Ollama em `127.0.0.1` e o PC pelo Tailscale. Ele pode, em tese, falar com a internet. Quando as chaves da nuvem entrarem, rever: rede própria com saída só para os provedores.
- ⚠️ Atualizar dá trabalho (quarentena, assinatura, inventário). É o preço de não ser pego por um lançamento infectado.
- **Gatilho para trocar pelo gateway próprio:** um novo incidente que atinja uma versão que usamos, ou um controle desta ADR que o LiteLLM deixe de permitir.
- 🏢 **Em escala (empresa):** é o que se chama de segurança da cadeia de suprimentos de software. Na prática: fontes aprovadas, versões fixadas, assinatura conferida por política (ex.: o Sigstore Policy Controller no Kubernetes), quarentena de versões novas, inventário (SBOM) e segredos mínimos por serviço.

## Fontes
- Relato oficial do incidente de outubro: docs.litellm.ai/blog/security-incident-oct-21-2026
- Como conferir a imagem: docs.litellm.ai/docs/proxy/docker_image_security
- Incidente de março: bleepingcomputer.com (litellm compromised in TeamPCP supply chain attack)
