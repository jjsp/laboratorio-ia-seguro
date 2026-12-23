# Aula 02 · Segurança primeiro (Fase 0)

**Nível:** Iniciante · **Antes desta:** [aula 01](aula-01-a-bancada.md) · **Depois:** [aula 05](aula-05-as-decisoes.md)

**Objetivo da aula:** entender como um serviço fica "exposto", como fechamos a exposição e por que cada passo foi feito assim.

**Contexto:** antes de construir qualquer coisa nova, levantamos o que já existia. Havia um problema real: o **Ollama** (que roda os modelos) e o **Open WebUI** (a tela de conversa) estavam abertos para **qualquer aparelho do wi-fi**, sem senha. Funcionava havia semanas e ninguém tinha percebido.

> A lição que abre tudo: **"funciona" não quer dizer "está seguro".** A pergunta de segurança é sempre: *quem consegue chegar nisto?*

No restaurante da aula 00, esta aula é o **prédio**: portas, fechaduras e quem tem a chave.

---

## 1. O endereço em que um serviço "escuta"

- **O que é:**
  - **Serviço:** um programa que fica ligado esperando pedidos.
  - **Endereço:** por quais caminhos ele aceita esses pedidos. `0.0.0.0` quer dizer **qualquer** caminho que chegue à máquina (wi-fi, cabo). `127.0.0.1` (o *localhost*) quer dizer **só a própria máquina**.
  - **Porta:** um número que diz qual serviço atende (11434 é o Ollama, 3000 é o Open WebUI).
- **No dia a dia:** um prédio. `127.0.0.1` é o interfone interno, que só quem está dentro usa. `0.0.0.0` é a porta da rua aberta. A porta do serviço é o número do apartamento.
  - **Onde a comparação falha:** num prédio você vê o estranho no corredor. Um aparelho na rede usa o serviço sem aparecer na tela.
- **Por que:** o Ollama **não tem senha**. Em `0.0.0.0`, qualquer aparelho da casa (ou um aparelho invadido) podia usar os modelos e a placa de vídeo.
- **Como:** o Ollama passou de `0.0.0.0:11434` para `127.0.0.1:11434`, e o Open WebUI passou a escutar em `127.0.0.1:3000`.
- **Tema:** segurança de rede · superfície de ataque (tudo o que um atacante consegue alcançar).
- **Explique em uma frase:** "Mudei os serviços de 'atendo todo mundo' para 'atendo só esta máquina'; uma linha de configuração mudou o risco inteiro."

## 2. O Docker passa por cima do firewall

- **O que é:**
  - **Firewall:** o porteiro da rede, que decide o que entra. O nosso é o `ufw`.
  - **Docker:** roda programas em **containers**, caixas fechadas com tudo o que o programa precisa. Quando um container **publica** uma porta, o Docker escreve regras de rede próprias no sistema (no `iptables`, a tabela de regras do Linux), e elas **passam na frente do porteiro**.
- **No dia a dia:** o condomínio tem porteiro, mas um morador abriu uma porta própria para a rua. O porteiro continua lá, atento, e as visitas entram pela outra porta.
  - **Onde a comparação falha:** o morador abre a porta porque quis. O Docker abre por padrão, sem avisar.
- **Por que:** uma regra no `ufw` daria sensação de proteção sem proteger.
- **Como:** corrigimos na origem: o Open WebUI escuta só localmente (`network_mode: host` + `HOST: 127.0.0.1`), então nem aceita conexão de fora. O `ufw` foi ligado em 04/12, como segunda camada: entrada só pelo Tailscale.
- **Tema:** segurança de rede · defesa na origem.
- **Explique em uma frase:** "Não confiei só no porteiro: fiz o próprio serviço recusar visitas de fora, porque o Docker abre portas por cima do firewall."

## 3. Acesso de fora só pelo Tailscale

- **O que é:**
  - **Tailscale:** cria uma **rede privada** entre os seus aparelhos (uma VPN, baseada em WireGuard). As conexões passam **cifradas**, ilegíveis para quem intercepta.
  - **HTTPS:** a conexão com cadeado do navegador.
- **No dia a dia:** um corredor particular que liga a sua casa ao seu escritório. Só abre para quem tem o crachá, e da rua ninguém vê que existe.
  - **Onde a comparação falha:** crachá roubado abre o corredor. Aparelho perdido precisa ser removido da conta.
- **Por que:** você ainda quer usar o chat do PC e do celular. Assim só entram aparelhos da sua conta, e nenhuma porta é aberta para a internet.
- **Como:** `tailscale serve --bg 3000` publica o Open WebUI com HTTPS, sem você mexer em certificados (os arquivos que garantem o cadeado). A decisão virou a **ADR-001** (seção 10).
- **Tema:** acesso remoto · *zero trust* (confiar na identidade do aparelho, não na rede em que ele está).
- **Explique em uma frase:** "De fora, só entra aparelho meu, por uma rede privada cifrada; para o resto, os serviços nem existem."

## 4. Infraestrutura como código: `infra/compose.yaml`

- **O que é:** a **infraestrutura** são os serviços que mantêm o sistema de pé. "Como código" quer dizer descrevê-los num arquivo. O `compose.yaml` diz qual imagem usar (seção 5), em que endereço escutar e onde ficam os dados.
- **No dia a dia:** montar um móvel com o manual guardado, em vez de "de cabeça". Se quebrar, monta outro igual.
  - **Onde a comparação falha:** o manual do móvel não muda. O arquivo muda, e o git guarda cada versão.
- **Por que:** comando digitado à mão se perde; seis meses depois ninguém lembra como foi montado. Com o arquivo, `docker compose up -d` refaz igual, e cada mudança fica no histórico com o motivo.
- **Como:** a configuração do Open WebUI, que era um comando digitado uma vez, virou `infra/compose.yaml`.
- **Tema:** DevOps (juntar desenvolvimento e operação) · *Infrastructure as Code*.
- **Explique em uma frase:** "A minha infra é uma receita versionada, não uma lembrança: dá para recriar tudo a partir do arquivo."

## 5. Imagem fixada por *digest*

- **O que é:**
  - **Imagem:** o pacote pronto de um programa, de onde o container nasce.
  - **Tag:** um apelido de versão, como `latest`. **Muda**: hoje aponta para uma versão, amanhã para outra.
  - **Digest** (`sha256:…`): a **impressão digital** de uma versão exata.
- **No dia a dia:** pedir "o prato do dia" (tag) ou "o prato 12 do cardápio impresso de março" (digest). O primeiro muda sem avisar.
  - **Onde a comparação falha:** o restaurante pode mudar o prato 12. Um conteúdo diferente tem outro digest, sempre.
- **Por que:** ninguém troca o que está rodando sem você saber, nem por acidente, nem por ataque à **cadeia de suprimentos** (alguém adulterar o pacote antes de chegar a você). Atualizar vira decisão: trocar o digest, testar e fazer o commit.
- **Como:** no compose, a imagem é `open-webui@sha256:0b399a…` em vez de `open-webui:latest`.
- **Tema:** segurança · cadeia de suprimentos · reprodutibilidade.
- **Explique em uma frase:** "Fixo a versão exata pela impressão digital, então só atualizo quando eu decido."

## 6. Dados preservados: volume, chave secreta e backup

- **O que é:**
  - **Container:** descartável. Apaga e recria.
  - **Volume:** o espaço onde os dados ficam, **fora** do container (usuários, conversas).
  - **Chave secreta:** o segredo que o Open WebUI usa para assinar os logins.
  - **Backup:** uma cópia para voltar atrás.
- **No dia a dia:** trocar de armário na academia. O armário (container) pode ser outro; a sua mochila (dados) vai junto. E o cadeado precisa ser o mesmo, senão a chave que você tem não abre.
  - **Onde a comparação falha:** mochila se carrega uma só. Dado se copia, e a cópia é o backup.
- **Por que:** o que estava dentro do container (a chave) sumiria na recriação, e todos seriam deslogados. O backup transforma uma mudança arriscada em tranquila.
- **Como:**
  - Antes de mexer, backup do volume do Open WebUI (964 MB, cerca de 1 minuto).
  - No compose, o volume foi declarado como `external`, então o container novo usa os **mesmos dados**.
  - A chave saiu de dentro do container e foi para `infra/.env`.
- **Tema:** operações · continuidade.
- **Explique em uma frase:** "Container é descartável, dado não: separei os dois, guardei a chave fora e fiz backup antes de mexer."

## 7. Ajustes do Ollama para uma placa de 4 GB

- **O que é:** um ajuste (`OLLAMA_MAX_LOADED_MODELS=1`) que limita a **um modelo carregado** por vez.
- **No dia a dia:** cozinha com uma boca de fogão boa. Duas panelas ao mesmo tempo, e uma vai para o fogareiro.
  - **Onde a comparação falha:** trocar de panela é imediato. Trocar de modelo pede uma nova carga (aula 03).
- **Por que:** a GTX 1650 tem 4 GB de memória de vídeo. Dois modelos não cabem, o que sobra vai para o processador e tudo fica muito mais lento, como o `qwen3` na aula 03.
- **Como:** a variável foi definida na configuração do Ollama.
- **Tema:** infraestrutura de IA · hardware.
- **Explique em uma frase:** "Com 4 GB de vídeo, um modelo por vez é o que mantém a velocidade."

## 8. pgvector: preparando o banco para o RAG

- **O que é:** o RAG (aula 04) transforma textos em **vetores**, listas de números que representam o significado. O **pgvector** é uma extensão (um complemento) que ensina o PostgreSQL a medir a **distância** entre essas listas: quanto menor, mais parecido o significado.
- **No dia a dia:** um mapa. Cada texto é um ponto, e textos sobre o mesmo assunto ficam no mesmo bairro. Procurar é olhar o que está perto da pergunta.
  - **Onde a comparação falha:** o mapa tem 2 direções. Um vetor tem centenas, que não dá para desenhar.
- **Por que:** escolher o pgvector, e não um banco vetorial separado, mantém **um banco só** para dados e vetores. É menos uma peça para proteger e copiar.
- **Como:** instalamos o **pgvector 0.8.1** (`CREATE EXTENSION vector`) e testamos uma conta de distância entre dois vetores (resultado 1.0, o esperado).
- **Tema:** dados · busca vetorial · RAG.
- **Explique em uma frase:** "Ensinei o banco que eu já tinha a procurar por significado, em vez de colocar mais um banco no sistema."

## 9. O script de sudo: quem faz o quê

- **O que é:**
  - **sudo:** o comando que roda algo com poder de **administrador** (mexe em qualquer coisa do sistema).
  - **Script:** um arquivo com vários comandos em sequência.
  - **Idempotente:** pode rodar de novo sem estragar, porque só garante o estado final.
  - **Menor privilégio:** cada um tem só o acesso de que precisa.
- **No dia a dia:** o ajudante prepara o cheque preenchido; quem assina é o dono da conta, depois de ler.
  - **Onde a comparação falha:** cheque tem um valor só. Um script pode ter muitas linhas, e ler todas é a parte que importa.
- **Por que:** a IA que trabalha com você **não tem sudo**, de propósito. Com o script, você lê antes de rodar e fica registrado o que mudou no sistema.
- **Como:** os passos com sudo ficaram em `infra/fase0-sudo.sh`, comentado e idempotente, que **você** rodou.
- **Tema:** segurança · menor privilégio · governança de agentes de IA.
- **Explique em uma frase:** "A IA prepara, eu reviso e executo o que exige poder de administrador: o controle fica com o humano."

## 10. ADR: registrar a decisão, não só o resultado

- **O que é:** **ADR** (*Architecture Decision Record*) é uma página com o problema, a escolha e as consequências, inclusive as ruins.
- **No dia a dia:** o bilhete colado no quadro de luz: "não ligar o disjuntor 3, a fiação do quintal está em curto". Sem o motivo, alguém liga.
  - **Onde a comparação falha:** o bilhete avisa de um perigo. A ADR também registra o que se preferiu e o preço pago.
- **Por que:** daqui a seis meses, a pergunta não será "o que está configurado?" (o arquivo mostra), e sim "**por que** está assim?". A ADR impede que alguém, inclusive você, desfaça a decisão sem entender.
- **Como:** escrevemos `decisoes/ADR-001-acesso-so-via-tailscale.md`, com consequências como "usar no celular exige o Tailscale ligado".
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
- **Rede privada** (VPN corporativa ou *zero trust*, como o Cloudflare Access ou o Tailscale em versão empresarial).
- Um **proxy** (intermediário que recebe os pedidos) com **login corporativo (SSO)** na frente de cada serviço, e nenhum modelo exposto direto.
- A infra toda como código, com **revisão** antes de entrar e varredura automática de portas abertas.
- O seu levantamento inicial tem nome: **avaliação de superfície de ataque**. É o primeiro passo de uma auditoria de segurança.

## Teste-se
1. Qual é a diferença entre um serviço escutar em `0.0.0.0` e em `127.0.0.1`?
2. Por que só uma regra no firewall não resolveria o problema do Open WebUI?
3. O que o digest protege que a tag `latest` não protege?
4. Por que a chave secreta do Open WebUI teve que sair de dentro do container?
5. Por que a IA não roda comandos com sudo neste projeto?

<details><summary>Respostas</summary>

1. `0.0.0.0` aceita conexões de qualquer rede que chegue à máquina; `127.0.0.1` aceita só da própria máquina.
2. Porque o Docker publica portas escrevendo regras de rede que passam por cima do `ufw`. A correção precisava ser no próprio serviço.
3. Garante que a versão rodando é exatamente a que você escolheu. A tag pode passar a apontar para outra versão sem aviso.
4. Porque o container é descartável: ao recriá-lo, a chave sumiria e todos os logins deixariam de valer.
5. Pelo princípio do menor privilégio: a IA prepara um script legível, e o humano revisa e executa o que exige poder de administrador.
</details>
