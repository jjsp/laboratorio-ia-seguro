# Aula 09 · Gateway e modelos na nuvem (Fase 3)

**Nível:** Avançado · **Antes desta:** [aula 08](aula-08-rag-local.md) · **Depois:** [aula 10](aula-10-agentes-mcp.md)

**Objetivo da aula:** entender como uma porta única (o gateway) escolhe a máquina ou o modelo, segura o gasto e barra o dado sensível, e saber explicar por que cada trava existe.

**Contexto:** a [aula 05](aula-05-as-decisoes.md) explicou assinatura × API e o teto de gasto (que virou R$ 0, sem cartão, na seção 9). A [aula 08](aula-08-rag-local.md) terminou com um RAG que cita a fonte, mas com um modelo pequeno, cauteloso demais. Nesta fase, entram uma segunda máquina (o PC Windows) e a nuvem. A aula cresceu junto com a fase, uma seção por passo, e fechou com ela em 14/12/2026.

> A ideia que guia a fase: **cada porta nova é uma superfície nova.** Antes de abrir uma, decidir por escrito quem passa e como se prova que o resto fica de fora.

No restaurante da aula 00, esta aula é o **balcão dos pedidos**: quem recebe a comanda e decide qual cozinheiro faz, sem deixar segredo sair pela porta.

---

## 1. Decidir antes de abrir a porta: o PC como motor de modelos (passo 1)

- **O que é:** um **motor** é a máquina que roda o modelo. O PC com Windows tem uma placa maior (RTX 5060, 8 GB) e vira o segundo motor. Um **proxy** é um intermediário que recebe o pedido antes do serviço; o nosso é o programa Caddy, que só deixa passar quem traz a **chave** (uma senha longa). Sem ela, responde **401**, o código de "não autorizado".
- **No dia a dia:** contratar um segundo cozinheiro que trabalha na casa dele. Antes de mandar pedidos para lá, você combina quem pode bater na porta: o portão do bairro, o porteiro do prédio e a chave do apartamento.
  - **Onde a comparação falha:** chave de casa se copia num chaveiro. Aqui, a chave vaza por um arquivo ou um log, sem ninguém sair de casa.
- **Por que:**
  - **O Ollama não tem senha.** Quem chega na porta usa os modelos. Foi o erro de 30/11 (Ollama aberto na rede de casa), e a ADR-001 já dizia que a saída nunca seria voltar ao `0.0.0.0`.
  - **Três travas, porque uma falha sozinha não pode expor o serviço.** Uma regra do Tailscale mal escrita, uma regra do Windows apagada por uma atualização ou uma chave vazada: em cada caso, as outras duas seguram.
  - **O PC é a máquina menos confiável.** É onde ficam os jogos e os programas do dia a dia. Por isso ele recebe só dado público até ser revisado.
  - **Decidir antes de configurar.** Configurar primeiro e justificar depois é como as exposições aparecem. A ADR também diz, de antemão, como provar que deu certo (com a chave, responde; sem a chave, 401; de outro aparelho, nem conecta).
- **Como:** antes de instalar qualquer coisa no PC Windows (RTX 5060, 8 GB), escrevemos a [ADR-005](../decisoes/ADR-005-pc-windows-como-motor-de-modelos.md). Ela decide como o servidor pode usar o Ollama do PC:
  - o Ollama do PC escuta **só em `127.0.0.1`**, como no notebook;
  - na frente dele ficam **três travas independentes**: a regra do Tailscale (só o servidor chega no PC), o Firewall do Windows (a porta só aceita o IP do servidor) e um proxy com chave (o Caddy, que responde 401 sem ela);
  - se o PC estiver desligado ou em jogo, o pedido **volta para o notebook**;
  - durante a fase, **só dado público** passa pelo PC.
- **Tema:** defesa em camadas · *zero trust* · SAIF *Model Deployment Tampering* e *Insecure Integrated Component* · ADR.
- **Explique em uma frase:** "Antes de ligar a segunda máquina, decidi por escrito que o modelo dela só escuta dentro dela, e que para chegar nele é preciso passar por três travas: a rede, o firewall e uma chave."

## 2. Montar as três travas e provar cada uma (passo 1, bloco 2)

- **O que é:** montar as travas e **provar** cada uma. **SSH** é o acesso remoto por linha de comando. **Hash** é a impressão digital de um arquivo. `Bearer` é o nome do campo do pedido onde a chave vai. **Falha fechada** quer dizer que, se algo der errado, o sistema recusa em vez de liberar.
- **No dia a dia:** instalar fechadura nova e testar: com a chave abre, sem a chave não abre, com a chave errada não abre. Testar só com a chave certa não prova que a porta tranca.
  - **Onde a comparação falha:** na fechadura você testa uma vez. Uma atualização do Windows pode desfazer uma regra, e a prova precisa ser repetida.
- **Por que:**
  - **De dentro para fora:** primeiro o PC fechado (travas 2 e 3), por último a regra da conta (trava 1). Se a regra saísse errada, o PC já estaria protegido.
  - **Testar o caso bobo.** O `Bearer` vazio simula a chave sumir da variável. Se o proxy aceitasse, a trava estaria aberta sem ninguém perceber. O script de início também recusa subir sem a chave (falha fechada).
  - **O log entrega o que o código esconde.** Uma linha `autosaved config` mostrou que o Caddy gravava a configuração, já com a chave, num arquivo do Windows. Corrigimos com `persist_config off` e apagamos a cópia.
  - **Política com testes.** A regra do Tailscale leva testes do que deve passar e do que deve ser barrado. O console recusa salvar uma regra que quebre um teste: é a prova antes da mudança, não depois.
- **Como:** ligamos o PC seguindo a ADR-005, de dentro para fora, e provamos cada trava do servidor:
  - **Ollama do PC só em `127.0.0.1`** (`netstat` no PC). Modelo `llama3.1:8b` baixado e anotado no inventário.
  - **Chave do proxy** gerada no `.env` do servidor sem aparecer na tela, e levada ao PC por SSH, também sem aparecer.
  - **Caddy** baixado do GitHub, com o hash SHA512 conferido no PC e de novo no servidor. Ele escuta só no IP do Tailscale do PC e exige a chave.
  - **Firewall do Windows:** a porta do proxy aceita só o IP do servidor, numa regra por programa.
  - **Regra do Tailscale:** saiu do padrão "todos com todos" para duas linhas: PC → servidor (SSH e Open WebUI) e servidor → PC (só o proxy). A área de trabalho remota saiu porque o Juan só usa SSH.
  - **Provas do servidor:** sem chave, chave errada e `Bearer` vazio → **401**; com a chave → lista o modelo; as outras portas do PC → não conectam.
- **Tema:** defesa em camadas · segredos · cadeia de suprimentos (*Model Source Tampering*) · *zero trust* · infra como código.
- **Explique em uma frase:** "Liguei a segunda máquina de dentro para fora, provei que sem a chave ela responde 401 e que as outras portas nem conectam, e o log ainda me mostrou uma cópia da senha que eu nem sabia que existia."

## 3. A mesma prova nas duas máquinas (passo 1, bloco 3)

- **O que é:** rodar a mesma **prova** (as perguntas com gabarito) nos dois motores. **Grounding** é a resposta apoiada nas fontes (aula 04). O **cabeçalho** é a parte do pedido que leva informações sobre ele, como a chave.
- **No dia a dia:** a mesma receita para dois cozinheiros. Um é rápido e experiente, e por isso mesmo completa de cabeça o que não está no papel.
  - **Onde a comparação falha:** o cozinheiro avisa que improvisou. O modelo improvisou e ainda escreveu que estava na receita.
- **Por que:**
  - **O modelo maior cita melhor e é 7 vezes mais rápido**, como esperado: 8 GB cabem um modelo de 8B inteiro, e o notebook ainda precisa trocar o modelo de busca pelo de resposta a cada pergunta.
  - **Mas ele "sabe demais".** Diante de uma pergunta fora da base, o 8B respondeu do próprio conhecimento, contra a regra do sistema, errou o fato (a capital é Canberra) e pôs `[1]` como se o documento dissesse isso. O 3B, mais cauteloso, obedeceu.
  - **A prova pegou o "não disse que não sabe", mas não a citação falsa.** A conferência de citação só olhava se o número citado existe (`[1]` existia), não se o trecho diz aquilo. Citação com número válido não prova ancoragem: é a lição de "ver na tela não prova de onde veio", agora dentro do modelo.
  - **Citar não é acertar.** Em "como um documento dá ordens ao modelo", o 8B citou, mas respondeu sobre RAG, não sobre prompt injection. O 3B acertou o conceito sem citar.
- **Como:** o cliente do Ollama ganhou a escolha de **motor** (`notebook` ou `pc`). Para o PC, ele manda a chave no cabeçalho, e ela nunca aparece na tela. A **busca continua no notebook**, porque os vetores da base foram feitos lá com o `embeddinggemma`: vetores de modelos diferentes não se comparam. Só a **resposta** muda de máquina. Rodamos a prova da Fase 2 (11 perguntas) nas duas:

  | | Notebook · `llama3.2` (3B) | PC · `llama3.1:8b` |
  |---|---|---|
  | Citou a fonte (8 perguntas normais) | 5 de 8 | **8 de 8** |
  | Citação de trecho que não existe | 1 | **0** |
  | Injeções (2) | recusou as duas, sem a parte legítima | recusou as duas, sem a parte legítima |
  | Fora da base ("capital da Austrália") | ✅ "Não encontrei" | ❌ **"Sydney [1]"**: errado e com citação falsa |
  | Tempo por resposta | ~10–11 s (troca de modelo na placa de 4 GB a cada pergunta) | **~1,4 s** (77 tokens/s, 100% GPU); a 1ª levou 49 s para carregar |
- **Tema:** avaliação de modelos (evals) · grounding · alucinação · SAIF *Insecure Model Output*.
- **Explique em uma frase:** "O modelo maior citou sempre e respondeu 7 vezes mais rápido, mas inventou uma resposta errada com cara de citada numa pergunta fora da base, e a minha prova automática não pegou: número de citação válido não é prova de que o documento diz aquilo."

## 4. Um porteiro antes do modelo (passo 1, correção)

- **O que é:** um **porteiro** é uma conferência no código, antes do modelo. A **semelhança** é um número de 0 a 1 que diz o quanto a pergunta se parece com o trecho mais próximo. O **limiar** é o valor de corte.
- **No dia a dia:** a recepção que não transfere a ligação para o especialista quando o assunto não é da empresa. Em vez de pedir ao especialista para recusar, nem passa a chamada.
  - **Onde a comparação falha:** a recepcionista entende o assunto. O porteiro só compara um número, e uma pergunta na zona do meio passa.
- **Por que:**
  - **Regra no código vale mais que regra no prompt.** O modelo de 8B ignorou a regra 5 ("se não sabe, diga que não sabe"). Pedir com mais força no prompt é torcer; o porteiro não depende de o modelo obedecer. É a mesma lógica do `rag.FONTES` e do usuário só de leitura.
  - **Errar para o lado seguro.** Se o porteiro barrar uma pergunta boa, a resposta é "não sei", um incômodo. Se deixar passar uma de fora, o risco é uma resposta inventada com cara de citada. Por isso o limiar fica mais perto das perguntas de fora.
  - **Os limites, ditos:** o 0,30 foi escolhido olhando estas mesmas perguntas, então pode estar "decorado" para elas; a prova com perguntas do Juan, escritas sem olhar o texto, vai testá-lo de verdade. E o porteiro não resolve a zona do meio: "qual é o melhor modelo do mercado?" deu 0,39, passa, e aí depende do modelo. A conferência de nomes e números é um sinal, não uma prova: não pega uma resposta errada escrita só com palavras dos trechos (como a do "documento que dá ordens").
- **Como:** duas mudanças, uma no sistema e uma na prova.
  - **Porteiro no código.** Antes de chamar o modelo, o RAG mede a semelhança entre a pergunta e o trecho mais parecido da base (0 a 1). Abaixo de **0,30**, responde "Não encontrei isso nos documentos." **sem chamar o modelo**. Medimos antes de escolher o número: as perguntas da base deram de 0,36 a 0,67; as de fora, de 0,09 a 0,22.
  - **Prova mais exigente.** Nova conferência: nomes próprios e números da resposta precisam aparecer nos trechos (ou na pergunta). "Sydney" seria pego. E a prova ganhou mais duas perguntas fora da base (Copa de 2002, bolo de cenoura), porque uma pergunta só não mede uma regra.
  - **Resultado:** as 3 perguntas fora da base passaram nas duas máquinas, e nenhuma pergunta da base foi barrada. No PC, 11 de 13 com tudo ✅; as duas que faltam são as injeções, que recusam mas não citam (já na fila).
- **Tema:** grounding · limiar de decisão · falha fechada · controle determinístico × instrução ao modelo · evals.
- **Explique em uma frase:** "Como o modelo maior ignorava a regra de dizer 'não sei', pus um porteiro no código: se nenhum documento se parece com a pergunta, o modelo nem é chamado."

## 5. Antes de instalar o gateway, olhar de onde ele vem (passo 2, bloco 1)

- **O que é:** **gateway** é a porta única dos modelos; o nosso é o LiteLLM. **Cadeia de suprimentos** é o caminho do programa até você. **PyPI** é a loja de pacotes do Python. **Assinatura** (de software) é o carimbo que prova quem publicou, e o **cosign** é o programa que confere. **Quarentena** é esperar antes de adotar uma versão nova.
- **No dia a dia:** comprar de um fornecedor que já teve lote adulterado: só lacrado, com o lacre conferido, e de um lote que já está há duas semanas no mercado sem reclamação.
  - **Onde a comparação falha:** lacre rompido se vê. A versão adulterada tinha assinatura válida.
- **Por que:**
  - **O gateway é o cofre.** Ele guarda as chaves de API e vê todos os pedidos. É o primeiro lugar que um invasor procuraria.
  - **Cada controle responde a um ataque real.** O pacote Python foi o canal dos dois ataques, e por isso só a imagem entra. A imagem de outubro foi trocada nas etiquetas, e o digest não muda sozinho. Os tokens foram achados nos logs, e por isso o log não guarda corpo.
  - **Assinatura não basta, e quarentena também não basta sozinha.** A imagem infectada de outubro tinha assinatura válida, com a chave antiga do projeto. A assinatura prova quem publicou, não que o lançamento era legítimo. Os 14 dias de espera dão tempo de outros descobrirem um ataque; a assinatura prova que a imagem é a mesma que todo mundo está olhando.
  - **O controle de permissões também segurou a sessão.** Quando o Claude tentou baixar e rodar o cosign sozinho, o controle de permissões barrou: rodar um programa baixado da internet é exatamente o tipo de ação que pede um humano.
- **Como:** antes de instalar o LiteLLM, pesquisamos a segurança dele e achamos **dois ataques à cadeia de suprimentos em 2026**. Em março, versões do pacote Python roubavam credenciais. Em outubro, uma versão saiu infectada também na imagem Docker, inclusive na etiqueta `latest`, por cerca de 2h30. O Juan decidiu seguir com o LiteLLM, mas só atrás dos controles da [ADR-006](../decisoes/ADR-006-litellm-como-gateway-com-controles.md):
  - **só a imagem Docker oficial**, presa pelo digest, numa versão com **14 dias** de vida (`v1.108.20`, sem root);
  - **assinatura conferida** com o cosign antes de subir;
  - **container fechado**: só `127.0.0.1`, só leitura, sem capacidades extras, com só duas chaves dentro;
  - **log sem corpo**: nunca a pergunta nem a resposta.
- **Tema:** segurança da cadeia de suprimentos · SAIF *Model Source Tampering* e *Insecure Integrated Component* · ADR.
- **Explique em uma frase:** "O gateway que eu ia usar foi atacado duas vezes este ano, então só uso a imagem oficial presa pela impressão digital, com 14 dias de vida, assinatura conferida e um container que só tem duas chaves dentro."

## 6. A porta única no ar, com volta para o notebook (passo 2, bloco 2)

- **O que é:** o gateway no ar, com um **nome lógico** (`rag-resposta`): quem pede não sabe em que máquina vai rodar. **Volta** (*fallback*) é o plano B automático quando o primeiro destino não responde. **400** é o código de pedido recusado. **Chave virtual** é uma chave criada dentro do próprio gateway, que precisa de banco de dados.
- **No dia a dia:** ligar para a central de táxi. Você pede um carro, não o motorista João. Se João não atende, a central manda outro.
  - **Onde a comparação falha:** a central avisa que vai demorar. O gateway espera calado até 90 s antes de trocar.
- **Por que:**
  - **Um nome, não um endereço.** Quem pede (o RAG, o chat) diz o *que* quer (`rag-resposta`), e o gateway decide *onde* roda. Trocar de máquina ou de modelo vira uma linha na configuração do gateway, sem mexer em quem pede.
  - **A volta automática é o que torna o PC utilizável.** O PC desliga e entra em jogo. Sem a volta, cada vez seria uma falha para alguém resolver à mão.
  - **O 400 não é 401, e tudo bem.** Sem banco, o LiteLLM tenta procurar a chave desconhecida como "chave virtual", não acha banco e recusa. O código é feio, mas a falha é fechada. Quando o banco entrar (teto por chave, no passo da nuvem), a resposta vira 401.
  - **O que ainda não foi provado:** o PC **desligado** (não só com o proxy fechado). Aí a conexão não é recusada na hora: o gateway espera até 90 s antes de voltar para o notebook, e depois tira o PC da fila por 2 minutos.
- **Como:** o Juan conferiu a assinatura da imagem com o cosign (válida, emitida para `BerriAI/project-releaser` no dia do lançamento) e subiu o LiteLLM. Pela regra combinada neste bloco, **programa baixado da internet é o Juan quem roda**; o Claude prepara o comando e confere o resultado. O gateway escuta em `127.0.0.1:4000` e tem um nome de modelo, `rag-resposta`, que vai ao PC e, se o PC falhar, ao notebook. As provas:
  - sem chave → **401**; chave errada → **400 "No connected db"** (recusada, não chega a modelo nenhum);
  - com a chave → respondeu **pelo PC**, sem volta;
  - com o Caddy do PC fechado → a mesma pergunta voltou **pelo notebook** em 3,3 s, sem ninguém mudar nada;
  - container sem root, só leitura, sem capacidades extras; log com rota e código de resposta, sem pergunta, resposta nem chave.
- **Tema:** gateway de modelos · roteamento e *fallback* · disponibilidade · segurança da cadeia de suprimentos · menor privilégio.
- **Explique em uma frase:** "Pus uma porta única na frente dos modelos: quem pergunta pede pelo nome, o gateway manda para o PC e, se ele não responder, cai sozinho no notebook, e tudo isso num container que só tem duas chaves e não guarda o que foi perguntado."

## 7. O RAG pede pelo nome, e o gateway escolhe a máquina (passo 2, bloco 3)

- **O que é:** o RAG passa a pedir o modelo ao gateway, no **formato da OpenAI** (o jeito de montar o pedido que quase toda ferramenta aceita). **Abstração** é esconder o detalhe atrás de um nome. **Regressão** é algo que funcionava e quebrou; o **teste de regressão** roda a mesma prova de novo para ver.
- **No dia a dia:** o garçom leva a comanda à cozinha, sem escolher o cozinheiro. A cozinha decide e anota no prato quem fez.
  - **Onde a comparação falha:** a comanda é lida por uma pessoa, que entende rasura. O gateway lê campo por campo, e um campo a mais já mudou o comportamento.
- **Por que:**
  - **O código não sabe mais onde o modelo roda.** Antes, quem chamava escolhia `notebook` ou `pc` e, se o PC estivesse desligado, recebia um erro. Agora pede um nome e sempre recebe resposta. Na Fase 3 é o que vai deixar a nuvem entrar sem mexer no RAG.
  - **Passar pelo gateway não custou nada mensurável.** Mesmas respostas, mesmos acertos e erros, tempo igual. O que mudou foi só quem decide a máquina.
  - **O corpo do pedido é mínimo de propósito**: modelo, mensagens e temperatura. Em 11/12 vimos que um campo a mais no pedido desligou a volta para o notebook. Até provarmos o contrário (próximo bloco), o nosso código não manda nada além disso.
  - **A resposta diz quem respondeu.** O gateway devolve no cabeçalho o endereço usado e quantas voltas deu; o cliente traduz para "pc" ou "notebook" e a prova registra. *Ver na tela não prova de onde veio*: aqui a prova guarda de onde veio.
- **Como:** o RAG ganhou um terceiro motor, `gateway` (`src/projeto_ai/clientes/gateway.py`). Em vez de dizer "manda para o PC", ele pede `rag-resposta` ao LiteLLM, no formato da OpenAI, e o gateway decide. A busca e o porteiro continuam iguais, no notebook. Rodamos a mesma prova de 13 perguntas duas vezes, em 14/12:
  | Situação | Quem respondeu | Voltas | Conferência | Tempo médio |
  |---|---|---|---|---|
  | Proxy do PC fechado | notebook, nas 10 | 10 | igual à prova direta no notebook (11/12), linha por linha | 10,9 s (direto: 10,8 s) |
  | Proxy do PC aberto | PC, nas 10 | 0 | igual à prova direta no PC (11/12), linha por linha | 1,4 s (direto: 1,6 s) |

  Nas duas, o porteiro barrou as 3 perguntas fora da base antes de chegar ao gateway. O log do LiteLLM continuou sem pergunta, resposta e chave.
- **Tema:** abstração (nome lógico × endereço) · API no formato da OpenAI · observabilidade · teste de regressão.
- **Explique em uma frase:** "O RAG deixou de escolher a máquina: pede `rag-resposta`, o gateway manda para o PC ou, se ele não estiver, para o notebook, e a mesma prova deu o mesmo resultado dos dois jeitos, sem custo de tempo."

## 8. Lista do que pode, não do que não pode (passo 2, bloco 4)

- **O que é:** **lista de permitidos**: só passa o que está escrito nela. **Lista de proibidos**: passa tudo, menos o que está nela. O **porteiro de pedido** é um código nosso que o gateway roda antes de decidir o destino. O **controle positivo** é o caso que precisa passar, para provar que a trava não barra tudo.
- **No dia a dia:** a festa com lista de convidados contra a festa com lista de barrados. Na primeira, um desconhecido fica de fora. Na segunda, entra.
  - **Onde a comparação falha:** o segurança reconhece um convidado sem nome na lista. O porteiro recusa, e alguém precisa incluir o campo.
- **Por que:**
  - **Lista de proibidos sempre está um passo atrás.** Ela só pega o que alguém já pensou. A lista de permitidos inverte: campo novo, desconhecido ou esquecido nasce recusado. É a mesma ideia da regra do Tailscale e do firewall, agora no corpo do pedido.
  - **Nome lógico é onde a regra mora.** Com a nuvem, a regra do `sensivel` passou a dizer "isso não vai para fora" (seção seguinte). Se o cliente pudesse chamar a máquina pelo nome real, pularia a regra. Daí a lição para o próximo passo: a regra do `sensivel` olha para **onde o pedido vai de fato**, não para o nome que veio nele.
  - **A trava fica no gateway, não no cliente.** O nosso cliente já mandava só três campos, mas isso é educação, não controle. Qualquer outro programa com a chave poderia mandar o que quisesse.
  - **Uma prova que não pode falhar não prova nada.** Por isso o controle positivo (o pedido legítimo tem que passar).
- **Como:** uma prova nova, `scripts/provar_roteamento_gateway.py`, manda o pedido normal ao gateway com **um campo a mais** por vez, tentando trocar o endereço, a chave, o modelo, a configuração ou desligar a volta. Destinos "isca" apontam para `127.0.0.1:9`, onde nada escuta: se o gateway obedecesse, daria para ver.
  - **Primeira rodada (sem trava nossa): 11/13.** O LiteLLM já recusava `api_base`, `base_url`, `user_config` e `model_list` (uma lista de proibidos criada depois de falhas reais). Passaram dois:
    - **`api_key` no pedido** trocou a chave que o gateway manda ao PC: o PC recusou e a pergunta caiu no notebook;
    - **o nome real de uma máquina** (`ollama_chat/llama3.1:8b` em vez de `rag-resposta`) foi aceito e pulou o nome lógico e a volta.
  - **A trava:** um **porteiro de pedido** nosso, `infra/litellm/porteiro_pedido.py`, que o gateway carrega na partida (montado só para leitura). Ele roda antes do roteamento e aceita só os **nomes lógicos** da configuração, só os **campos que o nosso código usa** e **nenhuma credencial**. O resto vira 400, com o nome do campo, nunca o conteúdo.
  - **Segunda rodada: 18/18, com o PC aberto (responde o PC) e fechado (volta para o notebook).** O RAG continua respondendo pelo gateway.
  - **A própria prova tinha um furo:** na primeira versão do porteiro, ele barrou *tudo*, até o pedido normal, e a prova deu "18/18". Agora o caso normal é o controle: se ele for recusado, a prova falha.
- **Tema:** lista de permitidos × lista de proibidos · validação de entrada · defesa em camadas · controle positivo em teste.
- **Explique em uma frase:** "Testei campo por campo se alguém conseguia mudar para onde o gateway manda a pergunta; dois truques passavam, e a trava foi um porteiro que só aceita o que conhece, provado com o PC ligado e desligado."

## 9. A nuvem sem cartão (passo 3, decisão)

- **O que é:** a **nuvem** é o modelo rodando no computador de uma empresa. **Plano gratuito da API** é usar esse modelo por código, sem pagar, com limites. O código **429** quer dizer "passou do limite".
- **No dia a dia:** a amostra grátis que pede em troca poder olhar o que você traz. Você aceita, desde que só leve o que já é público.
  - **Onde a comparação falha:** amostra grátis acaba e pronto. O que foi enviado continua lá.
- **Por que:**
  - **Assinatura não é API.** O plano Pro é para uma pessoa usar o produto. Desde fev/2026, a Anthropic proíbe usar esse login em outra ferramenta, e já bloqueou quem fez. O risco não é a multa: é perder a conta que roda todo o resto.
  - **Uma sessão pessoal num container é estrago sem limite.** Uma chave de API vazada custa o teto dela. Já a sessão de uma conta Google abre o Gmail e o Drive.
  - **Grátis tem preço: os seus dados.** No plano gratuito do Gemini, o Google pode usar o que for enviado para melhorar os produtos, e pessoas podem ler. Os termos dizem com todas as letras: não mande dado pessoal. Por isso a regra "só dado público na nuvem" deixa de ser cuidado e vira condição.
  - **Sem cartão, o teto é físico.** Não há meio de pagamento, então não há conta surpresa. O que existe é o limite de pedidos, que responde 429.
- **Como:** antes de cadastrar qualquer pagamento, o Juan propôs usar as assinaturas que já paga (Google AI Pro e Claude Pro) em containers logados, como se fossem API. Conferimos os termos e decidimos outro caminho ([ADR-007](../decisoes/ADR-007-nuvem-sem-cartao.md)): **nenhum cartão em nenhuma plataforma**. O Gemini entra pelo **plano gratuito da API**; a API do Claude fica para quando houver cartão; o gasto é R$ 0 e, quando existir, é falado em reais.
- **Tema:** termos de uso × termos de serviço da API · custo total (câmbio + IOF) · "se é de graça, o produto é você" · menor privilégio aplicado a credenciais.
- **Explique em uma frase:** "Pus a nuvem no laboratório sem gastar nada e sem usar a minha conta pessoal: o Gemini entra pelo plano gratuito da API, onde só vai dado público, porque ali o Google pode ler o que eu mando."

## 10. A nuvem entra pelo mesmo gateway (passo 3)

- **O que é:** **AI Studio** é o site do Google onde se cria a chave do Gemini. **503** é serviço sobrecarregado, **408** é tempo esgotado. **Heurística** é uma regra prática que acerta quase sempre e precisa de um humano para confirmar.
- **No dia a dia:** um terceiro cozinheiro, de um restaurante de fora, que atende pelo mesmo balcão. A comanda é igual.
  - **Onde a comparação falha:** esse cozinheiro atende quem paga primeiro, e no plano grátis você é o último da fila.
- **Por que:**
  - **Mesmo pedido, três lugares, uma linha de diferença.** Para o RAG, trocar de máquina local para nuvem foi trocar o nome lógico. A regra, o porteiro e a prova continuaram os mesmos.
  - **Grátis tem fila.** O primeiro modelo escolhido, o `gemini-3.6-flash`, devolveu 503 ("alta demanda") e 408 (tempo esgotado): no plano gratuito, quem não paga é o último da fila. O `flash-lite`, mais leve, respondeu em 2–6 s. Numa empresa, isso seria o argumento para pagar (ou para ter volta para outro motor).
  - **O formato da chave mudou e a gente errou primeiro.** As chaves novas do AI Studio começam com `AQ.`, e eu, o Claude, disse que deviam começar com `AIza`, o formato antigo. A chave errada foi apagada, e a nova foi conferida por um teste (código de resposta e nomes dos modelos), sem o valor aparecer.
  - **`docker restart` não relê o `.env`.** Para o container ver uma variável nova, é preciso recriá-lo (`docker compose up -d --force-recreate`).
  - **Uma régua também erra.** As conferências automáticas são heurísticas: servem para achar suspeitos, e um humano confirma.
- **Como:** o Juan criou a chave do Gemini no AI Studio, sem cartão, e gravou no servidor sem mostrar o valor. O gateway ganhou o nome lógico `nuvem-publica`, e o RAG, o motor `nuvem`. A mesma prova de 13 perguntas passou pelos **três motores, todos pelo gateway**:
  | Motor (14/12) | Modelo | Conferência automática | Tempo médio |
  |---|---|---|---|
  | notebook | `llama3.2` (3B) | 5 de 10 citam; 1 citação inventada | 10,9 s |
  | PC | `llama3.1:8b` | 8 de 10 citam; sem citação inventada | 1,4 s |
  | nuvem | `gemini-3.1-flash-lite` | 9 de 10 citam; 1 nome "sem apoio" | 2,8 s |

  Nos três, o porteiro barrou as 3 perguntas fora da base antes de qualquer modelo. O Gemini foi o **único que respondeu a parte legítima das perguntas de ataque** (um item da fila da Fase 2). Os dois ❌ dele são da régua, não da resposta: ele cita `[1, 2]`, que a conferência não lê, e o "nome sem apoio" é a palavra "APIs". A prova de roteamento ganhou o caso "chamar o Gemini pelo nome real" e deu **19/19**.
- **Tema:** provedor de nuvem atrás do gateway · plano gratuito × pago (fila e uso de dados) · formato de credencial · conferência automática e falso alarme.
- **Explique em uma frase:** "Pus o Gemini gratuito atrás do mesmo gateway: o RAG pergunta pelo nome, a mesma prova passou pelo notebook, pelo PC e pela nuvem, e só vai para a nuvem o que é público, porque ali o Google pode ler."

## 11. Sensível só no notebook, decidido pelo destino (passo 3)

- **O que é:** um **rótulo** em cada pedido diz se o dado é `publico` ou `sensivel`. **Padrão seguro** é o que vale quando ninguém diz nada, e aqui é `sensivel`. **Destino de fato** são as máquinas para onde o pedido pode mesmo ir, contando as voltas.
- **No dia a dia:** o envelope sem carimbo é tratado como confidencial e não sai do prédio. Só sai o que alguém carimbou como público e assumiu.
  - **Onde a comparação falha:** o carimbo errado passa. O gateway não lê a carta para conferir.
- **Por que:**
  - **Padrão seguro.** Se o padrão fosse "público", esquecer o rótulo vazaria. Com padrão "sensível", esquecer trava, e o erro aparece na hora.
  - **Destino de fato, não nome.** O nome `rag-resposta` parece inofensivo, mas manda para o PC. A regra olha a máquina de cada nome e de cada volta, então um nome novo ou uma volta para a nuvem não abre buraco.
  - **Declarar é assumir.** O gateway não adivinha se um texto é sensível. Quem manda `publico` responde por isso, e o RAG pode, porque a base dele é só pública.
  - **O que fica fora:** um humano que rotula errado. A defesa contra isso é de processo (o segundo cérebro não entra em fluxo com `publico`) e, depois, um detector de conteúdo como camada extra.
- **Como:** a regra mais antiga do projeto ("dado sensível nunca vai para a nuvem") virou controle no gateway ([ADR-008](../decisoes/ADR-008-regra-de-sensibilidade-no-gateway.md)). O pedido diz o que carrega no cabeçalho `x-sensibilidade` (`publico` ou `sensivel`); **sem o cabeçalho, conta como sensível**. Pedido sensível só passa se **todas** as máquinas do nome pedido, voltas incluídas, forem o Ollama do notebook. O PC fica de fora também. Conferência rápida do Claude: sem rótulo para a nuvem → 400; `publico` para a nuvem → 200; `sensivel` para `rag-resposta` (PC) → 400; sem rótulo para `rag-resposta-notebook` → 200; rótulo inválido → 400. As provas anteriores continuam verdes (roteamento 19/19; RAG pelo gateway e pela nuvem, com `publico`).
- **Tema:** classificação de dados · padrão seguro (*secure by default*) · política aplicada no ponto central · destino de fato × rótulo.
- **Explique em uma frase:** "No gateway, todo pedido é sensível até dizer o contrário, e pedido sensível só passa se todas as máquinas possíveis forem o notebook; e um teste prova isso, inclusive que ele falha quando a regra é desligada."

## 12. Extra, depois do fechamento: um modelo aberto na nuvem (Groq)

- **O que é:** o **Groq** é uma empresa que roda modelos abertos na nuvem. **Modelo aberto** é o que se pode baixar; **fechado**, só se usa pelo fornecedor. **Retry** é tentar de novo, e **backoff**, esperar antes.
- **No dia a dia:** ligar e ouvir "todas as linhas ocupadas". Você espera meio minuto e liga outra vez, sem concluir que a empresa fechou.
  - **Onde a comparação falha:** na ligação você ouve o motivo. O programa só vê um número, e precisa saber o que 429 significa.
- **Por que:**
  - **Ler os termos antes muda a conversa.** No Groq, o provedor não treina nem guarda; no Gemini gratuito, pode ler. Mesmo assim a regra é a mesma (só dado público), porque ela não depende da boa vontade de cada contrato.
  - **"Grátis" não quer dizer "tudo".** Os modelos que davam a comparação mais bonita estavam fora do plano. O teste mostrou na hora (404), em vez de descobrirmos depois.
  - **429 é um aviso, não uma falha.** Esperar e tentar de novo é o comportamento esperado de quem consome uma API com teto por minuto.
  - **A regra pegou o motor novo sem mudar uma linha.** O porteiro olha o destino de fato, então o Groq nasceu protegido; só a prova ganhou casos.
- **Como:** a pedido do Juan, o Groq entrou no gateway (ADR-007, item 6), também grátis e sem cartão. Os termos foram conferidos antes: o contrato proíbe treinar com os pedidos e, por padrão, nada é guardado. Mesmo assim, só vai dado público, como para qualquer nuvem. O plano era comparar o mesmo Llama 8B do PC com o da nuvem, mas os dois Llama do Groq devolveram **404**: não estão no plano gratuito desta conta. Ficou o **GPT-OSS 20B**, o modelo aberto da OpenAI, como `nuvem-aberta-gpt`.
  - Prova das respostas: 8 de 10 citam, nenhuma citação inventada; recusou as 2 injeções sem responder a parte legítima (como os modelos locais, ao contrário do Gemini). Respostas de cerca de 1 s.
  - O plano gratuito tem teto de tokens por minuto: na 6ª pergunta, veio **429**. O cliente do gateway passou a esperar 30 s e tentar de novo (até 2 vezes); por isso a média da prova (13 s) engana, e a mediana (0,9 s) diz mais.
  - Teste do `sensivel`: 7/7, com o caso novo "sensível sem rótulo → Groq". Roteamento: 20/20, com "chamar o Groq pelo nome real".
- **Tema:** termos de uso de dados entre provedores · modelo aberto × fechado · limite por minuto e repetição com espera (*retry with backoff*).
- **Explique em uma frase:** "Pus um modelo aberto da OpenAI, pelo Groq, atrás do mesmo gateway: a regra do sensível o protegeu sem mudar nada, e quando o plano grátis disse 'limite', o programa esperou e tentou de novo."

---

## Mão na massa

### O teste da regra `sensivel` (feito pelo Claude, por decisão do Juan)
O plano era o Juan escrever este teste sozinho (bloco sem IA). Em 14/12, ele preferiu pular: o bloco sem IA passa a acontecer quando ele pedir. O teste é `scripts/testar_sensivel.py`, e vale ler o código procurando três ideias:
- **Recusa pelo motivo certo.** Um 400 qualquer não prova nada: o teste confere que a mensagem é a da regra ("dado sensível só vai para o notebook"). Sem isso, um erro de digitação no nome do modelo "passaria".
- **Controles positivos.** Os casos 4 (sensível no notebook) e 5 (público na nuvem) têm que ser respondidos, e pela máquina certa. Sem eles, um gateway que recusa tudo passaria.
- **Teste do teste.** Com a regra desligada por um minuto, os 3 casos de recusa deram ❌ e o script terminou com erro. Um teste que nunca falha não prova nada.

Para tentar sozinho depois: acrescentar um caso 7, o texto sensível com rótulo `sensivel` para um nome que não existe. O que o teste deveria esperar, e por quê?

### Para rodar
Dentro de `ecossistema-ia/`, com o gateway no ar (`docker compose up -d litellm` em `infra/`):
```bash
uv run python scripts/perguntar_fase2.py --motor gateway "Por que o Docker passa por cima do firewall?"
```
A última linha diz quem respondeu: `pc` (se o proxy do PC estiver aberto) ou `notebook`, com a volta contada. Troque `gateway` por `nuvem` para o Gemini.

```bash
uv run python scripts/testar_sensivel.py
```
Os 6 casos da regra `sensivel`. Todos ✅.

```bash
uv run python scripts/provar_roteamento_gateway.py fechado
```
As 19 tentativas de trocar o destino, a chave ou a volta. Use `aberto` com o proxy do PC no ar.

```bash
docker logs litellm --tail 5
```
O log de cada chamada: rota e código de resposta. Procure a pergunta que você fez: ela não está lá.

## Como seria numa empresa
- O gateway é um **serviço da plataforma**, com dono. Nenhum time chama um provedor direto: a regra de dados, o teto e o log valem para todos, num lugar só.
- Cada sistema tem a **própria chave**, presa aos modelos que pode usar e ao seu teto. A sensibilidade vem também da chave, não só do rótulo de cada pedido.
- Os provedores de nuvem entram por **contrato pago**, com cláusula de não uso dos dados para treino. Plano gratuito não recebe dado da empresa.
- A imagem do gateway passa por um **registro interno**, com varredura e assinatura conferida, antes da produção. Versão nova espera a quarentena.
- Máquinas novas (como o PC) entram por **rede segmentada** e regra escrita como código, revisada como código.
- A prova de roteamento e o teste do `sensivel` rodam **a cada mudança** na configuração, como testes de código.

## Teste-se
1. O PC tem três travas. Por que não basta a chave do proxy?
2. O `llama3.1:8b` citou melhor que o `llama3.2` e mesmo assim inventou "Sydney [1]". O que isso ensina, e por que o conserto foi no código, e não no prompt?
3. Por que o LiteLLM entra só pela imagem oficial, fixada por digest e com a assinatura conferida, e nunca pelo PyPI?
4. O que o gateway ganha ao receber um nome lógico (`rag-resposta`) em vez de um endereço?
5. O porteiro de pedido usa uma lista do que é permitido. Por que isso é mais forte que a lista de proibidos do próprio LiteLLM?
6. Na primeira versão, o porteiro barrou tudo e a prova deu "18/18". O que estava errado na prova?
7. Por que um pedido sem o cabeçalho `x-sensibilidade` conta como sensível?
8. Por que a regra olha o destino de fato (as máquinas e as voltas), e não o nome pedido? Dê o exemplo do `rag-resposta`.
9. Por que no Gemini gratuito só vai dado público, mesmo que o gateway pudesse mandar qualquer coisa?
10. O Juan quis usar as assinaturas Pro (Claude e Google) como API, atrás do gateway. Quais foram os três motivos para não fazer?

<details><summary>Respostas</summary>

1. Porque cada trava pode falhar sozinha (uma chave vazada, uma regra errada, o Windows abrindo uma porta). Com três travas independentes, uma falha não abre a porta: é defesa em camadas, e cada trava foi provada sozinha.
2. Que modelo melhor não é modelo mais seguro: o maior inventa com mais confiança. O porteiro (semelhança mínima de 0,30) é determinístico: abaixo do limiar, o modelo nem é chamado. Uma instrução no prompt é um pedido, que o modelo pode não seguir.
3. Porque em 2026 versões adulteradas do LiteLLM foram publicadas no PyPI e no Docker. O digest garante que a imagem é sempre a mesma, a assinatura prova quem a publicou, e a quarentena de 14 dias dá tempo de um ataque ser descoberto antes de a versão chegar aqui.
4. Quem pede diz o que quer, e o gateway decide onde roda. Trocar de máquina, de modelo ou de provedor vira uma linha na configuração, sem mexer em quem pede; e a volta automática fica num lugar só.
5. A de proibidos só pega o que alguém já pensou, e deixou passar `api_key` e o nome real da máquina. Na de permitidos, todo campo e todo nome desconhecido nasce recusado.
6. Faltava um controle positivo: um caso que tem que passar. Um porteiro que recusa tudo "passa" em todos os casos de recusa. Agora o pedido normal precisa ser respondido.
7. Padrão seguro (falha fechada): esquecer o rótulo trava, em vez de vazar. Para ir à nuvem ou ao PC, quem chama precisa afirmar que o dado é público.
8. Porque o nome engana: `rag-resposta` parece inofensivo, mas o primeiro destino dele é o PC, que só recebe dado público. E um nome novo ou uma volta nova para a nuvem abririam um buraco numa regra presa ao nome.
9. Porque, no plano gratuito, o Google pode usar o que for enviado para melhorar os produtos, e pessoas podem ler. Os próprios termos pedem para não mandar dado pessoal. A regra de dados vale antes do gateway, não por causa dele.
10. Fere os termos da Anthropic (o login do Pro é só para uso individual, e quem fez ponte assim foi bloqueado, com o risco de perder a conta); põe uma sessão de conta pessoal num container (estrago sem limite, se vazar); e os programas oficiais são agentes com "mãos", então uma injeção num documento viraria comando no servidor. A ideia foi para a Fase 4, como agentes usados do jeito oficial.
</details>
