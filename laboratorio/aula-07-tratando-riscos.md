# Aula 07 · Da avaliação à ação: tratando riscos de verdade

**Objetivo da aula:** saber o que fazer depois que uma avaliação encontra um risco: as 4 formas de tratá-lo, como escolher entre elas e como registrar a escolha. Os exemplos são os dois casos reais que resolvemos em 01/12/2026.

**Contexto:** a [aula 06](aula-06-saif-seguranca-de-ia.md) terminou com uma lista de lacunas. Uma lista de riscos parada não protege nada. Esta aula mostra o passo seguinte, com o Tabnine (lacuna L2) e com o uso do Claude Code no segundo cérebro (lacuna L3). Os dois foram tratados de formas **diferentes**, e entender o porquê é o centro da aula.

---

## 1. As 4 formas de tratar um risco

Toda gestão de risco (SAIF, ISO 27001, um banco) usa as mesmas 4 respostas:

| Resposta | O que é | Exemplo do dia a dia |
|---|---|---|
| **Eliminar** (evitar) | Tirar a fonte do risco | Não andar de moto |
| **Mitigar** (reduzir) | Diminuir a chance ou o estrago | Usar capacete |
| **Transferir** | Passar o prejuízo para outro | Fazer seguro |
| **Aceitar** | Conviver com o risco, de forma consciente | Andar de moto com capacete, sabendo do risco que sobra |

O risco que sobra depois do tratamento tem nome: **risco residual**. Ele nunca é zero. A pergunta certa é: "o risco residual é aceitável pelo benefício?"

- **Tema:** gestão de risco · governança.
- **Explique em uma frase:** "Para cada risco há quatro saídas: eliminar, reduzir, transferir ou aceitar; o que importa é escolher de propósito e escrever por quê."

## 2. Caso L2: o Tabnine (resposta: eliminar)

- **O que fizemos:**
  1. Conferimos a configuração do Tabnine no servidor: não havia nenhum modo local ligado. Valia o padrão, que manda trechos do que se digita para modelos na nuvem.
  2. Desinstalamos o Tabnine do VS Code do servidor (`code --uninstall-extension`).
  3. Você conferiu e desinstalou também no Windows.
  4. Atualizamos o inventário e a avaliação.
- **Por que eliminar, e não aceitar:**
  - O **benefício tem substituto**: o Continue, ligado ao modelo local, faz o mesmo trabalho. (Na época, achávamos que ele já funcionava. Não funcionava: veja a seção 3.1.)
  - O **risco era invisível**: um autocompletar lê tudo o que está aberto no editor, inclusive um extrato ou o diário, sem pedir licença.
  - **Quando um benefício tem substituto sem risco, eliminar sai de graça.**
- **Por que conferir antes de remover:** decidir com fatos, não com suposição. Se o Tabnine estivesse em modo só local, a resposta poderia ter sido "aceitar".
- **Tema:** SAIF · *Insecure Integrated Component* · *Sensitive Data Disclosure*.
- **Explique em uma frase:** "Removi uma extensão que podia mandar o que eu digito para a nuvem, porque eu já tinha uma substituta que roda só na máquina."

## 3. A lição escondida no L2: onde uma extensão roda

- **O que descobrimos:** você usa o VS Code do Windows conectado ao servidor (Remote-SSH). Nesse modo, as extensões ficam em **dois lugares**:
  - **no servidor** (as que mexem com arquivos e terminal);
  - **no Windows** (as de interface e algumas de IA).
  Uma extensão instalada no Windows pode **ler os arquivos do servidor** que você abre. Por isso não bastava remover do servidor.
- **Por que importa:** o perímetro de segurança não é "o servidor". É **todo lugar por onde o dado passa**: o seu PC, o editor, as extensões, o celular.
- **Tema:** superfície de ataque · cliente × servidor.
- **Explique em uma frase:** "O dado do servidor também passa pelo meu PC quando eu o abro, então a segurança tem de valer nos dois lados."

### 3.1 A continuação: havia um segundo autocompletar na nuvem (L10)

- **O que descobrimos (03/12/2026):** o autocompletar local não respondia. Ao investigar, vimos que quem tinha completado o `calcular_pace` era o **GitHub Copilot**, que vem junto com o VS Code e estava ligado à sua conta. A avaliação do dia 01/12 não o encontrou porque olhou só a lista de extensões **instaladas**, e ele vem embutido no editor.
- **O que fizemos:** desligamos as sugestões do Copilot nas configurações do VS Code no servidor e o pusemos no inventário. Depois instalamos o Continue no servidor, refizemos o teste e conferimos **os dois lados**: o pedido apareceu no log do Ollama, e nenhum pedido de autocompletar apareceu no do Copilot.
- **Qual era o risco real:** por padrão, o Copilot não sugere em Markdown nem em texto simples, que são a maior parte do segundo cérebro. Scripts e outros formatos ficavam expostos. Os logs consultados não dizem quais arquivos foram enviados.
- **Por que importa:** o teste respondeu "a sugestão aparece?", mas a pergunta era "a sugestão vem **da minha máquina**?". Um controle só conta como feito quando existe evidência dele.
- **Tema:** SAIF · *Insecure Integrated Component* · evidência e observabilidade.
- **Explique em uma frase:** "Achei que a IA rodava na minha máquina porque a resposta aparecia na tela; o log mostrou que vinha da nuvem, e hoje confiro a origem, não só o resultado."

## 4. Caso L3: o Claude Code no segundo cérebro (resposta: aceitar com controles)

- **O que é o risco:** o Claude Code roda na nuvem da Anthropic. Quando uma sessão de Finanças lê um extrato, o conteúdo vai para lá para ser processado. Isso contrariava, ao pé da letra, a regra "dado sensível só local".
- **As opções que você teve:**
  1. aceitar com controles;
  2. aceitar, mas separar os registros mais íntimos para o modelo local;
  3. tudo só local.
- **O que você escolheu:** a opção 1, registrada na [ADR-003](../decisoes/ADR-003-claude-code-no-segundo-cerebro.md).
- **Por que aceitar, e não eliminar como no Tabnine:**
  - **Não há substituto à altura:** os modelos que cabem na placa (3–4B) não leem extratos, não projetam o fluxo de caixa nem escrevem como as sessões fazem. Eliminar o risco seria eliminar o sistema.
  - **O benefício é central:** é o que faz o segundo cérebro funcionar.
- **Os controles (o "capacete"):**
  - treino desligado na conta Claude;
  - número completo de cartão, conta, CPF ou senha nunca em arquivos ou mensagens (só os 4 últimos dígitos);
  - nada publicado ou enviado a outro serviço sem pedido explícito;
  - a regra "só local" continua valendo **sem exceção** para tudo o que é **automatizado** (RAG, API, gateway, MCP).
- **Tema:** aceitação de risco · risco residual · LGPD.
- **Explique em uma frase:** "Aceitei conscientemente que um assistente na nuvem leia meus dados pessoais, porque nada local faz esse trabalho, e reduzi o risco com controles escritos."

## 5. A dúvida que apareceu: "desligar o treino me faz perder o aprendizado?"

Foi a sua pergunta, e ela toca no coração de como um LLM funciona (volte à [aula 03](aula-03-o-llm-por-dentro.md)).

Um modelo pode "saber" algo de dois jeitos:

| | **Pelos parâmetros (treino)** | **Pelo contexto (o que ele lê agora)** |
|---|---|---|
| Como entra | A empresa treina o modelo com muitos textos, e o conhecimento vira números dentro dele | O texto é colocado junto com a pergunta, a cada conversa |
| Quem controla | A empresa que cria o modelo | Você |
| Quanto demora | Meses, até o próximo modelo | Na hora |
| No nosso projeto | A opção "usar meus chats para melhorar o Claude" | A memória (`MEMORY.md`), o `CLAUDE.md`, o PAINEL, os diários e o laboratório |

O que faz o Claude "lembrar" de você entre as sessões é a **segunda coluna**: arquivos que ele lê no início de cada conversa. Desligar o treino mexe só na **primeira coluna**. A única diferença é que as suas conversas deixam de alimentar um modelo **público**, que outras pessoas vão usar.

Repare que é a mesma ideia do RAG e do `CLAUDE.md`: **contexto é a forma de ensinar o modelo sem treiná-lo** ([aula 04](aula-04-melhorar-o-retorno.md)).

- **Tema:** LLM · treino × contexto · privacidade.
- **Explique em uma frase:** "O assistente aprende comigo pelos arquivos que ele lê a cada conversa, não pelo treino; desligar o treino protege meus dados sem tirar a memória dele."

## 6. Escrever a regra do tamanho certo

- **O que fizemos:** a regra do `CLAUDE.md` dizia "dado sensível só por modelo local". Na prática, ela não valia para as sessões do Claude Code. Ajustamos para separar:
  - **automações** (código que roda sozinho): só local, sem exceção;
  - **uso interativo** (você conversando com o assistente): risco aceito, com os controles da ADR-003.
- **Por que:** uma regra que todo mundo descumpre todo dia ensina que regras não valem. É melhor uma regra **menor e verdadeira** do que uma **grande e ignorada**.
- **Tema:** governança · política de uso de IA.
- **Explique em uma frase:** "Ajustei a regra ao que acontece de verdade: rígida para o que roda sozinho, com controles para o que eu faço conversando."

## 7. Por que registrar até o risco aceito

- **O que fizemos:** a decisão do L3 virou uma ADR, com a data, o motivo, os controles e o gatilho para rever ("quando houver um modelo local capaz").
- **Por que:**
  - Risco aceito **sem registro** parece descuido. **Com registro**, é uma decisão.
  - Daqui a um ano, a resposta para "por que o assistente lê os meus extratos?" está escrita.
  - O gatilho de revisão impede que "aceito por agora" vire "aceito para sempre".
- **Tema:** governança · rastreabilidade.
- **Explique em uma frase:** "Aceitar um risco é uma decisão, e decisão se escreve: o motivo, os controles e quando rever."

---

## Mão na massa
1. Na conta Claude (claude.ai → Configurações → Privacidade), desligue o uso das conversas para treino. Este é o controle que falta no L3.
2. Pegue a lacuna **L4** (backup temporário com conversas) e classifique: eliminar, mitigar, transferir ou aceitar? Justifique em uma frase.
3. Escolha um aplicativo do seu celular que tem acesso a dados pessoais e responda às perguntas da aula 06: para onde vão os dados? Tem substituto? Qual das 4 respostas você daria?

## Como seria numa empresa
- Os riscos ficam num **registro de riscos** (*risk register*), com dono, resposta escolhida, risco residual e data de revisão. A nossa avaliação é uma versão pequena disso.
- **Aceitar um risco** exige assinatura de quem tem autoridade (aqui, você). Em banco, é comum um comitê de risco.
- Ferramentas de IA para funcionários (como o Tabnine ou o Copilot) passam por **revisão de fornecedor** antes de liberar: para onde vai o código, quanto tempo ele fica guardado, se é usado em treino.
- O dilema do L3 (ferramenta na nuvem × dado sensível) é o que empresas resolvem com **contratos empresariais** que proíbem treino e fixam a retenção. É um exemplo de **transferir** parte do risco por contrato.

## Teste-se
1. Quais são as 4 formas de tratar um risco?
2. Por que o Tabnine foi eliminado e o Claude Code foi aceito?
3. Por que remover o Tabnine só do servidor não bastava?
4. Desligar o treino na conta Claude apaga a memória do assistente? Por quê?
5. Por que escrever uma ADR para um risco que você decidiu aceitar?
6. O que é risco residual?

<details><summary>Respostas</summary>

1. Eliminar, mitigar, transferir e aceitar.
2. O Tabnine tinha um substituto sem risco (o Continue, local). O Claude Code não tem um substituto local à altura e é central para o sistema, então foi aceito com controles.
3. Porque no Remote-SSH algumas extensões rodam no Windows e leem os arquivos do servidor que você abre.
4. Não. A memória vem de arquivos que ele lê a cada conversa (contexto). O treino só muda os parâmetros de modelos futuros.
5. Para mostrar que foi uma decisão consciente, guardar o motivo e os controles, e definir quando rever.
6. O risco que sobra depois do tratamento. Ele nunca é zero; a pergunta é se ele é aceitável pelo benefício.
</details>
