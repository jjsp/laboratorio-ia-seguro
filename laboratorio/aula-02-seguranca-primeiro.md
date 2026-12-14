# Aula 02 · Segurança primeiro (Fase 0)

**Objetivo da aula:** entender como um serviço fica "exposto", como fechamos a exposição e por que cada passo foi feito do jeito que foi.

**Contexto:** antes de construir qualquer coisa nova, fizemos um levantamento do que já existia. Encontramos um problema real: o **Ollama** (que roda os modelos) e o **Open WebUI** (o chat) estavam abertos para **qualquer aparelho do wi-fi**, sem senha. Funcionava havia semanas, e ninguém tinha percebido.

> A lição que abre tudo: **"funciona" não quer dizer "está seguro".** A pergunta de segurança é sempre: *quem consegue chegar nisto?*

---

## 1. O endereço em que um serviço "escuta"

- **O que fizemos:** o Ollama passou de `0.0.0.0:11434` para `127.0.0.1:11434`, e o Open WebUI passou a escutar em `127.0.0.1:3000`.
- **Por que:** um serviço de rede fica "ouvindo" num endereço e numa porta, esperando pedidos.
  - `0.0.0.0` = "aceito pedidos de **qualquer** caminho que chegue a esta máquina" (wi-fi, cabo, tudo).
  - `127.0.0.1` (o *localhost*) = "só aceito pedidos **da própria máquina**".
  - A **porta** (11434, 3000) é como o número do apartamento: diz qual serviço atende.

  O Ollama **não tem senha**. Escutando em `0.0.0.0`, qualquer aparelho da casa (ou um aparelho invadido) podia usar os modelos e a placa de vídeo.
- **Tema:** segurança de rede · superfície de ataque.
- **Explique em uma frase:** "Mudei os serviços de 'atendo todo mundo' para 'atendo só esta máquina'; uma linha de configuração mudou o risco inteiro."

## 2. O Docker passa por cima do firewall

- **O que fizemos:** em vez de só criar uma regra no firewall (`ufw`), configuramos o próprio Open WebUI para escutar só localmente (`network_mode: host` + `HOST: 127.0.0.1`).
- **Por que:** o **firewall** é o porteiro que decide o que entra. Só que o **Docker**, quando publica uma porta, escreve as próprias regras de rede direto no sistema (iptables) e **passa na frente do porteiro**. Uma regra no `ufw` daria a sensação de proteção sem proteger.
  A correção certa foi na origem: o serviço nem aceita conexões de fora.
- **Tema:** segurança de rede · defesa na origem.
- **Explique em uma frase:** "Não confiei só no porteiro: fiz o próprio serviço recusar visitas de fora, porque o Docker abre portas por cima do firewall."

## 3. Acesso de fora só pelo Tailscale

- **O que fizemos:** `tailscale serve --bg 3000` publica o Open WebUI com HTTPS, só para os aparelhos da sua conta Tailscale.
- **Por que:** você ainda quer usar o chat do PC e do celular. O **Tailscale** cria uma **rede privada** entre os seus aparelhos (uma VPN moderna, baseada em WireGuard), por onde as conexões passam cifradas.
  - Só aparelhos logados na sua conta entram.
  - O `tailscale serve` ainda dá um endereço com **HTTPS** (cadeado), sem você precisar mexer em certificados.
  - Não abre nenhuma porta para a internet.

  Essa decisão virou a **ADR-001**.
- **Tema:** segurança de rede · acesso remoto · *zero trust* (confiar na identidade do aparelho, não na rede em que ele está).
- **Explique em uma frase:** "De fora, só entra quem é aparelho meu, por uma rede privada cifrada; de resto, os serviços nem existem."

## 4. Infraestrutura como código: `infra/compose.yaml`

- **O que fizemos:** a configuração do Open WebUI, que antes era um comando digitado uma vez, virou um arquivo versionado (`infra/compose.yaml`). Ele diz qual imagem usar, em que endereço escutar e onde ficam os dados.
- **Por que:**
  - Comando digitado à mão **se perde**. Ninguém lembra, seis meses depois, como aquilo foi montado.
  - Com um arquivo, se a máquina morrer, `docker compose up -d` refaz **igual**.
  - Cada mudança fica no histórico do git, com o motivo.
- **Tema:** DevOps · *Infrastructure as Code* (IaC).
- **Explique em uma frase:** "A minha infra é uma receita versionada, não uma lembrança: dá para recriar tudo a partir do arquivo."

## 5. Imagem fixada por *digest*

- **O que fizemos:** no compose, a imagem é `open-webui@sha256:0b399a…` em vez de `open-webui:latest`.
- **Por que:** a **imagem** é o pacote pronto do programa. Uma *tag* como `latest` é um **apelido que muda**: hoje aponta para uma versão, amanhã para outra. O *digest* (`sha256:…`) é a **impressão digital** de uma versão exata.
  - Ninguém troca o que está rodando sem você saber, nem por acidente, nem por um ataque à cadeia de fornecimento.
  - Atualizar vira uma decisão consciente: trocar o digest no arquivo, testar e fazer o commit.
- **Tema:** segurança · cadeia de suprimentos (*supply chain*) · reprodutibilidade.
- **Explique em uma frase:** "Fixo a versão exata pela impressão digital, então só atualizo quando eu decido."

## 6. Dados preservados: volume, chave secreta e backup

- **O que fizemos:**
  - **Antes de mexer,** um backup do volume de dados do Open WebUI (964 MB, cerca de 1 minuto).
  - O volume foi declarado como `external` no compose, então o container novo usa **os mesmos dados** (usuários, conversas).
  - A **chave secreta** do Open WebUI (que assina os logins) estava dentro do container. Foi copiada para `infra/.env`, para os logins continuarem válidos quando o container for recriado.
- **Por que:**
  - Um container é **descartável**: apagou, recriou. Os dados ficam fora dele, num **volume**.
  - O que estava "dentro" do container (a chave) teria sumido na recriação, e todo mundo seria deslogado.
  - O backup transforma uma mudança arriscada numa mudança tranquila: se algo der errado, volta.
- **Tema:** operações · continuidade.
- **Explique em uma frase:** "Container é descartável, dado não: separei os dois, guardei a chave fora e fiz backup antes de mexer."

## 7. Ajustes do Ollama para uma placa de 4 GB

- **O que fizemos:** `OLLAMA_MAX_LOADED_MODELS=1`, ou seja, só um modelo carregado por vez.
- **Por que:** a GTX 1650 tem 4 GB de memória de vídeo (VRAM). Dois modelos ao mesmo tempo não cabem. O que sobra vai para o processador, e tudo fica muito mais lento (você viu isso na aula 03 com o `qwen3`).
- **Tema:** infraestrutura de IA · recursos de hardware.
- **Explique em uma frase:** "Com 4 GB de vídeo, um modelo por vez é o que mantém a velocidade."

## 8. pgvector: preparando o banco para o RAG

- **O que fizemos:** instalamos a extensão **pgvector 0.8.1** no PostgreSQL (`CREATE EXTENSION vector`) e testamos uma conta de distância entre dois vetores (resultado 1.0, o esperado).
- **Por que:** o RAG (Fase 2) transforma textos em **vetores**, listas de números que representam o significado. Para achar "textos parecidos com a pergunta", o banco precisa saber medir distância entre vetores. O pgvector ensina isso ao PostgreSQL.
  Escolher o pgvector, e não um banco vetorial separado, significa **um banco só** para dados e vetores. É menos peça para proteger e fazer backup.
- **Tema:** dados · busca vetorial · RAG.
- **Explique em uma frase:** "Ensinei o banco que eu já tinha a procurar por significado, em vez de colocar mais um banco no sistema."

## 9. O script de sudo: quem faz o quê

- **O que fizemos:** os passos que exigem administrador (sudo) ficaram num script único e comentado, `infra/fase0-sudo.sh`, que **você** rodou. O script pode ser rodado de novo sem estragar nada (é *idempotente*: só garante o estado final).
- **Por que:**
  - A IA que trabalha com você **não tem sudo**, de propósito. É o princípio do **menor privilégio**: cada um tem só o acesso de que precisa.
  - Num script, você **lê antes de rodar** e fica registrado exatamente o que mudou no sistema.
- **Tema:** segurança · menor privilégio · governança de agentes de IA.
- **Explique em uma frase:** "A IA prepara, eu reviso e executo o que exige poder de administrador: o controle fica com o humano."

## 10. ADR: registrar a decisão, não só o resultado

- **O que fizemos:** escrevemos `decisoes/ADR-001-acesso-so-via-tailscale.md`, com contexto, decisão e consequências (incluindo as ruins, como "usar no celular exige o Tailscale ligado").
- **Por que:** daqui a seis meses, a pergunta não vai ser "*o que* está configurado?" (isso o arquivo mostra), e sim "*por que* está assim?". A ADR (*Architecture Decision Record*) responde isso em uma página e impede que alguém (inclusive você) desfaça a decisão sem entender o motivo.
- **Tema:** governança · documentação de arquitetura.
- **Explique em uma frase:** "Cada decisão importante tem uma página curta com o problema, a escolha e o preço da escolha."

---

## Mão na massa
```bash
ss -tlnp | grep -E '11434|3000'
```
As duas portas devem aparecer com `127.0.0.1`, nunca com `0.0.0.0` ou `*`.

```bash
tailscale serve status
```
Mostra o endereço HTTPS do Open WebUI dentro da sua rede Tailscale.

## Como seria numa empresa
- **Rede privada** (VPN corporativa ou *zero trust*, como Cloudflare Access ou o próprio Tailscale em versão empresarial).
- Um **proxy com login corporativo (SSO)** na frente de cada serviço, e nenhum modelo exposto direto.
- A infra 100% como código, com **revisão** antes de entrar, e varredura automática de portas abertas.
- O seu levantamento inicial tem nome: **avaliação de superfície de ataque**. É o primeiro passo de qualquer auditoria de segurança.

## Teste-se
1. Qual é a diferença entre um serviço escutar em `0.0.0.0` e em `127.0.0.1`?
2. Por que só uma regra no firewall não resolveria o problema do Open WebUI?
3. O que o digest protege que a tag `latest` não protege?
4. Por que a chave secreta do Open WebUI teve que sair de dentro do container?
5. Por que a IA não roda comandos com sudo neste projeto?

<details><summary>Respostas</summary>

1. `0.0.0.0` aceita conexões de qualquer rede que chegue à máquina; `127.0.0.1` aceita só da própria máquina.
2. Porque o Docker publica portas escrevendo regras de rede que passam por cima do `ufw`. A correção precisava ser no próprio serviço.
3. Garante que a versão rodando é exatamente aquela que você escolheu. A tag pode passar a apontar para outra versão sem aviso.
4. Porque o container é descartável: ao recriá-lo, a chave sumiria e todos os logins deixariam de valer.
5. Pelo princípio do menor privilégio: a IA prepara um script legível, e o humano revisa e executa o que exige poder de administrador.
</details>
