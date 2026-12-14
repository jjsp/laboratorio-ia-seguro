# Fase 0: Fundação segura · concluída em 2026-11-30

## O que foi feito
- Ollama e Open WebUI deixaram de ouvir na rede de casa e passaram a escutar só em `127.0.0.1`.
- O Open WebUI ficou acessível pelo Tailscale, com HTTPS: um endereço HTTPS do Tailscale, só para aparelhos da minha conta.
- A configuração do Open WebUI virou arquivo versionado (`infra/compose.yaml`), com a imagem fixada.
- O pgvector 0.8.1 foi instalado no banco `projeto_ai`. A busca vetorial já funciona: o teste de distância deu 1.0.
- O código foi para dentro de `ecossistema-ia/` e a decisão ficou registrada na [ADR-001](../decisoes/ADR-001-acesso-so-via-tailscale.md).

## Teste de pronto
| Verificação | Resultado |
|---|---|
| Portas 11434 e 3000 pela rede de casa | ✅ fechadas |
| Open WebUI pelo Tailscale | ✅ responde (HTTP 200) |
| Open WebUI ainda conversa com o Ollama | ✅ |
| Conversas e usuários preservados | ✅ (mesmo volume de dados, com backup antes) |

## O que aprendi
1. **"Funciona" não quer dizer "está seguro".** Tudo funcionava havia semanas, e qualquer aparelho do wi-fi podia usar os modelos sem senha. Segurança começa por perguntar: *quem consegue chegar nisto?*
2. **O endereço em que um serviço "escuta" decide quem o alcança.** `0.0.0.0` quer dizer qualquer um que chegue à máquina; `127.0.0.1` quer dizer só a própria máquina. Uma linha de configuração muda o risco inteiro.
3. **O Docker passa por cima do firewall.** Uma porta publicada pelo Docker ignora o ufw. Por isso a correção certa foi fazer o serviço escutar só localmente, e não apenas criar uma regra de firewall.
4. **Infra como código.** O container foi recriado a partir de um arquivo. Se a máquina morrer, ele pode ser refeito igual, e cada mudança fica no histórico.
5. **Backup antes de mexer.** A cópia do volume (964 MB) levou 1 minuto e transformou uma mudança arriscada numa mudança tranquila.

## O que deu errado ou surpreendeu
- Nada quebrou. A surpresa foi o tamanho do problema que já existia: a exposição estava ali desde a instalação.
- Uma parte precisou de sudo, e eu não tenho acesso a sudo. A solução foi um script único e documentado (`infra/fase0-sudo.sh`), que o Juan roda.

## Como seria numa empresa
O mesmo princípio, em escala maior: rede privada (VPN ou zero trust), um proxy com login corporativo (SSO) na frente de cada serviço, nenhum modelo exposto direto e a infra 100% como código, revisada antes de entrar.

## Próximo passo
**Fase 1:** entender o LLM por dentro. Comparar 2 modelos pequenos com um teste próprio e instalar o modelo de código no VS Code.
