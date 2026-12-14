# ADR-005: O PC Windows como motor de modelos, atrás de três travas

- **Data:** 2026-12-11
- **Status:** aceita (Juan, 11/12/2026)
- **Fase:** 3, passo 1. Completa a [ADR-001](ADR-001-acesso-so-via-tailscale.md), que já previa: "se um dia o Ollama precisar de outra máquina, ele passa por um proxy ou pelo gateway, nunca de volta para `0.0.0.0`".
- **Versão pública:** endereços, portas próprias e regras da rede foram trocados por termos genéricos (ADR-009). A decisão e o porquê estão completos.

## Contexto
A placa do notebook (GTX 1650, 4 GB) limita os modelos a 3–4B. Na Fase 2, o `llama3.2` citou a fonte, mas foi cauteloso demais nas perguntas de ataque. O PC Windows (RTX 5060, 8 GB) roda modelos de 7–8B. A divisão de trabalho foi aceita em 04/12/2026: o PC dá as respostas difíceis quando estiver ligado, e o notebook segue com o resto.

Para o servidor chamar o Ollama do PC, alguma porta do PC precisa aceitar conexão de fora. Esse é exatamente o erro de 30/11: o Ollama aberto na rede de casa, **sem senha**. O Ollama não tem autenticação nenhuma, então qualquer um que chegue na porta usa os modelos.

O PC também é diferente do servidor: é a máquina de jogos, com mais programas instalados e uso do dia a dia. Por isso ele é tratado como **menos confiável** que o notebook.

## Decisão
O servidor fala com o Ollama do PC só se passar por **três travas independentes**. Se uma falhar, as outras duas seguram.

```
servidor
   │  Tailscale (cifrado)
   ▼
[trava 1] regra do Tailscale: só o servidor chega no PC, e só na porta do proxy
   ▼
[trava 2] Firewall do Windows: a porta do proxy só aceita o IP do servidor
   ▼
[trava 3] proxy (Caddy) no IP do Tailscale do PC: sem a chave, responde 401
   ▼
Ollama do PC em 127.0.0.1:11434 (nunca 0.0.0.0)
```

1. **O Ollama do PC escuta só em `127.0.0.1:11434`.** No Windows: `OLLAMA_HOST=127.0.0.1` fixado como variável de ambiente, e a opção "Expose Ollama to the network" do aplicativo **desligada**. Prova: `netstat -ano | findstr 11434` mostra só `127.0.0.1`.
2. **Trava 1: regra do Tailscale.** A regra da conta deixa de ser o padrão "todos falam com todos". Uma linha explícita libera **só** servidor → PC, na porta do proxy. Os acessos que já eram usados ganham as suas próprias linhas. A política leva **testes** (a seção `tests` do Tailscale), que provam o que deve passar e o que deve ser barrado. Se a regra quebrar um teste, o Tailscale recusa salvar.
3. **Trava 2: Firewall do Windows.** Uma regra de entrada libera a porta do proxy só para o IP do servidor no Tailscale. O resto é negado.
4. **Trava 3: proxy com chave (Caddy).** O Caddy escuta só no IP do Tailscale do PC, confere o cabeçalho `Authorization: Bearer <chave>` e só então repassa para `127.0.0.1:11434`.
   - A chave tem 32 bytes aleatórios (`openssl rand -hex 32`). No servidor, ela fica no `.env` como `OLLAMA_PC_KEY`, com a linha vazia no `.env.example`. No PC, fica numa variável de ambiente do Caddy, nunca num arquivo do repositório.
   - O log do Caddy registra quem chamou, quando e com que resposta. Nunca o corpo da pergunta.
   - O tráfego vai em HTTP simples **dentro** do túnel do Tailscale, que já é cifrado. HTTPS em cima disso fica para quando houver um segundo cliente.
5. **PC desligado ou em jogo: volta para o notebook.**
   - **Até o gateway:** a escolha é manual, pelo `OLLAMA_URL`. Se o PC não responder, roda-se no notebook.
   - **Com o gateway (passos seguintes da Fase 3):** o LiteLLM tenta o PC com tempo curto de espera e, se ele falhar, manda para o notebook com o modelo menor. Ninguém precisa avisar o sistema.
   - **Em jogo:** o `OLLAMA_KEEP_ALIVE` fica curto no PC, para o modelo largar a placa logo depois de usado. Para jogar pesado, basta fechar o Ollama, e a volta para o notebook cobre a falta.
6. **Só dado público no PC.** Durante a Fase 3, só passam pelo PC os documentos públicos do RAG e as perguntas da prova. **Nada do segundo cérebro (pasta privada).** O PC é local (não é nuvem), mas é a máquina menos protegida das duas. Gatilho para rever: as três travas provadas, o Windows revisado (programas, atualizações, antivírus) e uma nova ADR.
7. **Modelos do PC no inventário.** Cada modelo baixado no PC entra no inventário privado com o ID (`ollama list`), como já se faz no notebook.

## Alternativas consideradas
- **Ollama do PC em `0.0.0.0` com o firewall do Windows:** descartada. É a exposição de 30/11 com uma trava só, e o Ollama continua sem senha.
- **`tailscale serve` no PC, direto para o Ollama:** limita o acesso a aparelhos da conta, mas não pede chave. Qualquer aparelho liberado na regra usa os modelos sem se identificar para o serviço. Serve como ideia para o futuro (HTTPS), não como única trava.
- **Túnel SSH do servidor para o PC:** exige um servidor SSH ligado no Windows, que é uma porta a mais e mais poderosa que a do Ollama (dá terminal). Superfície maior para resolver o mesmo problema.
- **Não usar o PC:** é o caminho seguro, mas deixa sem saída a fila da Fase 2 (respostas melhores com um modelo maior), e um modelo maior pela API teria custo.

## Consequências
- ✅ Modelos de 7–8B disponíveis sem gastar com API e sem dado sair de casa.
- ✅ Três travas independentes: uma falha sozinha (regra mal escrita, regra do Windows apagada, chave vazada) não expõe o Ollama.
- ✅ O pedido sempre volta para o notebook se o PC sumir.
- ⚠️ Mais peças para manter: Caddy e Ollama no Windows entram no inventário, com a versão anotada.
- ⚠️ Mudar a regra do Tailscale mexe na conta inteira. Se faltar uma linha, um acesso que hoje funciona pode parar. Os testes da política reduzem esse risco, e o teclado do notebook continua sendo a porta de emergência.
- ⚠️ O Caddy só sobe depois do Tailscale, porque escuta no IP dele. Se o PC ligar sem rede, o Caddy falha. É o comportamento desejado (falha fechada), mas pode exigir reiniciar o Caddy.
- 🏢 **Em escala (empresa):** é o padrão de defesa em camadas com *zero trust*: rede privada com regra por identidade (trava 1), firewall da máquina (trava 2) e autenticação no serviço (trava 3). Em empresa, a chave fixa vira SSO ou mTLS, e a volta automática vira um balanceador com *health check*.

## Como provar
Do servidor:
- com a chave, um `curl` em `/api/tags` do proxy do PC lista os modelos;
- sem a chave, com chave errada ou com `Bearer` vazio, o mesmo `curl` dá **401**;
- a porta direta do Ollama do PC não conecta.

Trava 1: a regra do Tailscale só é salva se os testes dela passarem.

No PC: `netstat` mostra o Ollama só em `127.0.0.1:11434`.
