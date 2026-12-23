# Aula 07 · Da avaliação à ação: tratando riscos de verdade

**Nível:** Intermediário · **Antes desta:** [aula 06](aula-06-saif-seguranca-de-ia.md) · **Depois:** [aula 08](aula-08-rag-local.md)

**Objetivo da aula:** saber o que fazer depois que uma avaliação encontra um risco: as 4 formas de tratá-lo, como escolher e como registrar. Os exemplos são dois casos reais resolvidos em 01/12/2026.

**Contexto:** a [aula 06](aula-06-saif-seguranca-de-ia.md) terminou com uma lista de lacunas (problemas em aberto, numerados L1, L2…). Uma lista parada não protege nada. Esta aula mostra o passo seguinte, com o Tabnine (L2) e com o uso do Claude Code no segundo cérebro (L3). Os dois foram tratados de formas **diferentes**, e o porquê é o centro da aula.

No restaurante da aula 00: a vistoria achou dois problemas na cozinha. Um se resolve jogando o utensílio fora. O outro se resolve com cuidado, porque sem ele não há prato.

---

## 1. As 4 formas de tratar um risco

- **O que é:** a gestão de risco (no SAIF, na ISO 27001, num banco) usa quatro respostas.

  | Resposta | O que é |
  |---|---|
  | **Eliminar** | Tirar a fonte do risco |
  | **Mitigar** | Diminuir a chance ou o estrago |
  | **Transferir** | Passar o prejuízo para outro |
  | **Aceitar** | Conviver com o risco, de propósito |

  O risco que sobra depois do tratamento é o **risco residual**. Ele nunca é zero. A pergunta é se ele é aceitável pelo benefício.
- **No dia a dia:** a moto. Eliminar é não andar. Mitigar é usar capacete. Transferir é fazer seguro. Aceitar é andar de capacete sabendo do que sobra.
  - **Onde a comparação falha:** o seguro paga a moto. Um dado vazado nenhum pagamento traz de volta.
- **Por que:** sem escolher, o risco é aceito sem ninguém ter decidido.
- **Como:** os dois casos abaixo, um eliminado e um aceito.
- **Tema:** gestão de risco · governança.
- **Explique em uma frase:** "Para cada risco há quatro saídas: eliminar, reduzir, transferir ou aceitar; o que importa é escolher de propósito e escrever por quê."

## 2. Caso L2: o Tabnine (resposta: eliminar)

- **O que é:** o Tabnine era um autocompletar instalado no VS Code. Para sugerir, ele lê o que está aberto no editor.
- **No dia a dia:** um ajudante que lê por cima do seu ombro e às vezes telefona para fora para pedir opinião. Você já tem outro que faz o mesmo sem telefonar. Dispensa o primeiro.
  - **Onde a comparação falha:** o telefonema você ouve. O envio de um programa não aparece na tela.
- **Por que:** eliminar, e não aceitar, por dois motivos.
  - O **benefício tem substituto**: o Continue ligado ao modelo local faz o mesmo trabalho. (Na época achávamos que já funcionava. Não funcionava: seção 3.1.)
  - O **risco era invisível**: ele lê tudo o que está aberto, inclusive um extrato ou o diário, sem pedir licença.

  Quando um benefício tem substituto sem o risco, eliminar sai de graça.
- **Como:**
  1. Conferimos a configuração no servidor: não havia modo local ligado. Valia o padrão, que manda trechos do que se digita para modelos na nuvem.
  2. Desinstalamos do VS Code do servidor (`code --uninstall-extension`).
  3. Você conferiu e desinstalou também no Windows.
  4. Atualizamos o inventário e a avaliação.

  Conferir antes de remover é decidir com fatos. Se o Tabnine estivesse em modo só local, a resposta poderia ter sido "aceitar".
- **Tema:** SAIF · *Insecure Integrated Component* (componente instalado que abre um caminho) · *Sensitive Data Disclosure* (vazamento de dado sensível).
- **Explique em uma frase:** "Removi uma extensão que podia mandar o que eu digito para a nuvem, porque eu já tinha uma substituta que roda só na máquina."

## 3. A lição escondida no L2: onde uma extensão roda

- **O que é:** você usa o VS Code do Windows conectado ao servidor (**Remote-SSH**: o editor está no seu PC, os arquivos no servidor). Nesse modo, as extensões ficam em **dois lugares**:
  - no **servidor**, as que mexem com arquivos e terminal;
  - no **Windows**, as de interface e algumas de IA.
- **No dia a dia:** olhar um documento do cofre do banco numa tela na sua casa. Trancar o cofre não adianta se alguém olha a sua tela.
  - **Onde a comparação falha:** na janela de casa dá para fechar a cortina. Uma extensão esquecida não se vê.
- **Por que:** uma extensão no Windows pode **ler os arquivos do servidor** que você abre. O **perímetro** (o limite do que você protege) é todo lugar por onde o dado passa: o seu PC, o editor, as extensões, o celular.
- **Como:** removemos dos dois lados.
- **Tema:** superfície de ataque · cliente × servidor (quem pede × quem guarda).
- **Explique em uma frase:** "O dado do servidor também passa pelo meu PC quando eu o abro, então a segurança tem de valer nos dois lados."

### 3.1 A continuação: havia um segundo autocompletar na nuvem (L10)

Em 03/12/2026, o autocompletar local não respondia. Investigando, vimos que quem tinha completado o `calcular_pace` era o **GitHub Copilot**, que vem junto com o VS Code e estava ligado à sua conta. A avaliação de 01/12 não o achou porque olhou só as extensões **instaladas**, e ele vem embutido no editor.

Desligamos as sugestões do Copilot no VS Code do servidor e o pusemos no inventário. Depois instalamos o Continue no servidor, refizemos o teste e conferimos **os dois lados**: o pedido apareceu no log do Ollama, e nenhum pedido de autocompletar apareceu no do Copilot.

**O risco real:** por padrão, o Copilot não sugere em Markdown nem em texto simples, que são a maior parte do segundo cérebro. Scripts e outros formatos ficavam expostos. Os logs consultados não dizem quais arquivos foram enviados.

O teste respondeu "a sugestão aparece?", mas a pergunta era "a sugestão vem **da minha máquina**?". Um controle só conta como feito quando há prova dele.

"Achei que a IA rodava na minha máquina porque a resposta aparecia na tela; o log mostrou que vinha da nuvem, e hoje confiro a origem, não só o resultado."

## 4. Caso L3: o Claude Code no segundo cérebro (resposta: aceitar com controles)

- **O que é:** o Claude Code roda na nuvem da Anthropic. Quando uma sessão de Finanças lê um extrato, o conteúdo vai para lá para ser processado. Isso contrariava, ao pé da letra, a regra "dado sensível só local".
- **No dia a dia:** o contador. Ele vê os seus extratos. Você não faz a contabilidade sozinho, então combina o que ele pode ver e o que fica de fora.
  - **Onde a comparação falha:** o contador tem sigilo profissional e é uma pessoa que você conhece. Aqui o que protege são os termos da conta e os seus controles.
- **Por que:** aceitar, e não eliminar como no Tabnine.
  - **Não há substituto à altura:** os modelos que cabem na placa (3–4B) não leem extratos, não projetam o fluxo de caixa nem escrevem como as sessões fazem. Eliminar o risco seria eliminar o sistema.
  - **O benefício é central:** é o que faz o segundo cérebro funcionar.
- **Como:** você teve três opções: aceitar com controles; aceitar, mas levar os registros mais íntimos para o modelo local; ou tudo local. Escolheu a primeira, registrada na [ADR-003](../decisoes/ADR-003-claude-code-no-segundo-cerebro.md). Os controles (o "capacete"):
  - treino desligado na conta Claude;
  - número completo de cartão, conta, CPF ou senha nunca em arquivos ou mensagens (só os 4 últimos dígitos);
  - nada publicado ou enviado a outro serviço sem pedido explícito;
  - a regra "só local" vale **sem exceção** para o que é **automatizado** (RAG, API, gateway, MCP).
- **Tema:** aceitação de risco · risco residual · LGPD.
- **Explique em uma frase:** "Aceitei que um assistente na nuvem leia meus dados pessoais, porque nada local faz esse trabalho, e reduzi o risco com controles escritos."

## 5. A dúvida que apareceu: "desligar o treino me faz perder o aprendizado?"

- **O que é:** um modelo pode "saber" algo de dois jeitos (volte à [aula 03](aula-03-o-llm-por-dentro.md)).

  | | **Pelos parâmetros (treino)** | **Pelo contexto (o que ele lê agora)** |
  |---|---|---|
  | Como entra | A empresa treina o modelo com muitos textos, e o conhecimento vira números dentro dele | O texto vai junto com a pergunta, a cada conversa |
  | Quem controla | A empresa que cria o modelo | Você |
  | Quanto demora | Meses, até o próximo modelo | Na hora |
  | No nosso projeto | A opção "usar meus chats para melhorar o Claude" | A memória (`MEMORY.md`), o `CLAUDE.md`, o PAINEL, os diários e o laboratório |

- **No dia a dia:** um médico. O que ele estudou na faculdade é o treino. A sua ficha, que ele lê antes da consulta, é o contexto. Proibir que o seu caso vire exemplo em aula não apaga a ficha.
  - **Onde a comparação falha:** o médico lembra de você entre as consultas. O modelo depende da ficha toda vez.
- **Por que:** a sua pergunta toca no centro de como um LLM funciona, e a resposta decide se o controle custa alguma coisa.
- **Como:** o que faz o Claude "lembrar" de você entre sessões é a **segunda coluna**: arquivos lidos no início da conversa. Desligar o treino mexe só na primeira: as suas conversas deixam de alimentar um modelo **público**, que outras pessoas vão usar. É a mesma ideia do RAG e do `CLAUDE.md`: **contexto ensina o modelo sem treiná-lo** ([aula 04](aula-04-melhorar-o-retorno.md)).
- **Tema:** treino × contexto · privacidade.
- **Explique em uma frase:** "O assistente aprende comigo pelos arquivos que lê a cada conversa, não pelo treino; desligar o treino protege meus dados sem tirar a memória dele."

## 6. Escrever a regra do tamanho certo

- **O que é:** ajustar o texto da regra para ela descrever o que de fato se faz. Ficou assim:
  - **automações** (código que roda sozinho): só local, sem exceção;
  - **uso interativo** (você conversando com o assistente): risco aceito, com os controles da ADR-003.
- **No dia a dia:** a casa onde "ninguém come no sofá" e todo mundo come. Melhor "no sofá só com prato; bebida na mesa", que dá para cumprir.
  - **Onde a comparação falha:** no sofá o pior é uma mancha. A regra aqui protege dado pessoal, por isso a parte automática não tem exceção.
- **Por que:** uma regra que se descumpre todo dia ensina que regras não valem. Melhor uma **menor e verdadeira** que uma **grande e ignorada**.
- **Como:** o `CLAUDE.md` dizia "dado sensível só por modelo local", e na prática não valia para as sessões do Claude Code. Separamos as duas situações.
- **Tema:** governança · política de uso de IA.
- **Explique em uma frase:** "Ajustei a regra ao que acontece: rígida para o que roda sozinho, com controles para o que faço conversando."

## 7. Por que registrar até o risco aceito

- **O que é:** escrever a decisão numa ADR (aula 02), com data, motivo, controles e o **gatilho de revisão** (o que faz rever: "quando houver um modelo local capaz").
- **No dia a dia:** a garagem sem alarme. Escrito "sem alarme até trocar o portão", é um plano. Sem anotação, é esquecimento.
  - **Onde a comparação falha:** o portão velho você vê todo dia. Um risco aceito some de vista, e só o gatilho o traz de volta.
- **Por que:**
  - Risco aceito **sem registro** parece descuido. Com registro, é decisão.
  - Daqui a um ano, a resposta para "por que o assistente lê os meus extratos?" está escrita.
  - O gatilho impede que "aceito por agora" vire "aceito para sempre".
- **Como:** a decisão do L3 virou a ADR-003.
- **Tema:** governança · rastreabilidade.
- **Explique em uma frase:** "Aceitar um risco é uma decisão, e decisão se escreve: o motivo, os controles e quando rever."

---

## Mão na massa
1. Na conta Claude (claude.ai → Configurações → Privacidade), confira que o uso das conversas para treino continua desligado. É um controle do L3, e configuração de conta pode mudar.
2. Pegue a lacuna **L4** (backup temporário com conversas) e classifique: eliminar, mitigar, transferir ou aceitar? Justifique em uma frase e compare com o que foi feito, na avaliação.
3. Escolha um aplicativo do celular com acesso a dados pessoais e responda: para onde vão os dados? Tem substituto? Qual das 4 respostas você daria?

## Como seria numa empresa
- Os riscos ficam num **registro de riscos** (*risk register*), com dono, resposta escolhida, risco residual e data de revisão. A nossa avaliação é uma versão pequena.
- **Aceitar um risco** pede assinatura de quem tem autoridade (aqui, você). Em banco, é comum um comitê de risco.
- Ferramentas de IA para funcionários (como o Tabnine ou o Copilot) passam por **revisão de fornecedor**: para onde vai o código, quanto tempo fica guardado (a **retenção**), se é usado em treino.
- O dilema do L3 (ferramenta na nuvem × dado sensível) as empresas resolvem com **contratos** que proíbem treino e fixam a retenção. É um jeito de **transferir** parte do risco.

## Teste-se
1. Quais são as 4 formas de tratar um risco?
2. Por que o Tabnine foi eliminado e o Claude Code foi aceito?
3. Por que remover o Tabnine só do servidor não bastava?
4. Desligar o treino na conta Claude apaga a memória do assistente? Por quê?
5. Por que escrever uma ADR para um risco que você decidiu aceitar?
6. O que é risco residual?

<details><summary>Respostas</summary>

1. Eliminar, mitigar, transferir e aceitar.
2. O Tabnine tinha um substituto sem o risco (o Continue, local). O Claude Code não tem substituto local à altura e é central para o sistema, então foi aceito com controles.
3. Porque no Remote-SSH algumas extensões rodam no Windows e leem os arquivos do servidor que você abre.
4. Não. A memória vem de arquivos que ele lê a cada conversa (contexto). O treino só muda os parâmetros de modelos futuros.
5. Para mostrar que foi uma decisão consciente, guardar o motivo e os controles, e definir quando rever.
6. O risco que sobra depois do tratamento. Ele nunca é zero; a pergunta é se é aceitável pelo benefício.
</details>
