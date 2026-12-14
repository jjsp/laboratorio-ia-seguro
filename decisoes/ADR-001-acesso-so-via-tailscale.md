# ADR-001: Acesso aos serviços de IA só via Tailscale

- **Data:** 2026-11-30
- **Status:** aceita

## Contexto
O levantamento de 30/11 mostrou duas exposições na rede de casa (a rede local):
- o Ollama ouvia em `0.0.0.0:11434`, sem nenhuma autenticação;
- o Open WebUI estava em `0.0.0.0:3000`.

Na prática, qualquer aparelho no wi-fi podia usar os modelos, e uma visita ou um aparelho comprometido podia abusar deles. Além disso, o Docker publica portas mexendo direto no iptables, o que passa por cima do firewall (ufw). Por isso, uma regra de firewall sozinha não fecharia o problema.

## Decisão
1. Todo serviço escuta **só em 127.0.0.1**:
   - Ollama: `OLLAMA_HOST=127.0.0.1`.
   - Open WebUI: container com `network_mode: host` e `HOST=127.0.0.1`. O nome `host.docker.internal` aponta para 127.0.0.1, então a configuração salva continua valendo.
2. O acesso de fora da máquina é só pelo **Tailscale** (`tailscale serve`). Isso dá HTTPS e só funciona para aparelhos da conta Tailscale do Juan.
3. A infra passa a ser descrita em `infra/compose.yaml`, com a imagem fixada por digest. Nada é configurado "à mão" sem ficar registrado.

## Consequências
- ✅ A superfície de ataque cai para "aparelhos da minha conta Tailscale".
- ✅ A configuração pode ser reproduzida a partir do repositório.
- ⚠️ Usar o Open WebUI no PC ou no celular exige o Tailscale ligado.
- ⚠️ O Ollama não fica acessível de outras máquinas. Se um dia isso for preciso, ele passa por um `tailscale serve` próprio ou pelo gateway da Fase 3, nunca de volta para `0.0.0.0`.
- 🏢 **Em escala (empresa):** o mesmo princípio vira rede privada (VPN, zero trust), um proxy com autenticação (SSO) na frente de cada serviço e nenhum modelo exposto direto.
