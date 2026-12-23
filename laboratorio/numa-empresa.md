# Como isto rodaria numa empresa

**Nível:** Avançado · **Antes desta:** aula 11 · **Depois:** revisão pela trilha

**Objetivo da aula:** explicar o que muda quando o laboratório de uma pessoa passa a atender mil.

A cena é o restaurante da [aula 00](aula-00-o-mapa.md). Até aqui ele é uma casa pequena, com um dono que faz tudo. Agora vira uma rede com mil clientes por dia. Cozinhar continua igual. Muda o que o dono resolvia de cabeça.

## 1. Quem responde quando quebra

- **O que é:** três combinados. **Dono:** cada peça tem um responsável e um substituto. **Plantão:** alguém fica de prontidão e é chamado por um alerta. **SLA:** o acordo de quanto tempo o sistema pode ficar fora.
- **No dia a dia:** a geladeira do restaurante para de madrugada. Na casa pequena o dono descobre de manhã. Na rede, um alarme toca, há um nome na escala e um prazo para consertar.
  - **Onde a comparação falha:** geladeira parada se vê e se cheira. Sistema de IA pode responder errado com toda a aparência de saudável.
- **Por que:** aqui, se o backup falha às 6h, a falha espera no `backup.log` até alguém abrir. Com mil pessoas, esperar é parar o trabalho delas.
- **Como:** temos as peças de baixo: as decisões escritas (ADRs), as provas das 5:30 e o log do backup. Faltam o alerta e o substituto. Exemplo de SLA: "no ar 99,9% do mês" deixa cerca de 43 minutos de parada.
- **Tema:** operação · confiabilidade.
- **Explique em uma frase:** "Numa empresa, toda peça tem dono, alerta e prazo para voltar."

## 2. A fila no fogão: modelos e gateway

- **O que é:** duas peças. Os **modelos** passam a ser nuvem paga com contrato, ou servidores próprios com várias placas de vídeo. O **gateway** ganha duas ou mais cópias, uma chave por sistema e um teto de gasto por time. Cuidar desse gasto se chama **FinOps**.
- **No dia a dia:** um fogão atende a casa. Para mil pratos são vários fogões, um atendente que distribui os pedidos e uma comanda com o nome de quem pediu.
  - **Onde a comparação falha:** um fogão a mais custa uma vez. Na nuvem paga, cada prato tem preço.
- **Por que:** no nosso teste, o agente levou cerca de 89 segundos numa resposta. Dez pessoas na mesma placa: a última espera perto de 15 minutos. E sem chave própria ninguém sabe quem gastou.
- **Como:** o nosso LiteLLM já é a porta única, com porteiro, rótulo de sensibilidade e teto de saída. Faltam a segunda cópia, a chave por sistema e o contrato que proíbe treinar com os dados.
- **Tema:** escala · FinOps.
- **Explique em uma frase:** "Para mil pessoas, o gateway precisa de cópia, chave por sistema e teto por time."

## 3. Cada um abre a sua gaveta: busca e agentes

- **O que é:** permissão por pessoa. Na **busca**, o RAG só entrega trechos de documentos que aquela pessoa já podia abrir. Nos **agentes**, cada um tem identidade própria, usa ferramentas de um catálogo aprovado e pede aprovação humana para alterar dado.
- **No dia a dia:** o garçom vê o cardápio e as mesas. O gerente abre o caixa. Ninguém pega a chave do cofre só porque pediu com educação.
  - **Onde a comparação falha:** um funcionário estranha um bilhete mandando abrir o cofre. O modelo pode obedecer a uma ordem escondida num documento (**injeção**).
- **Por que:** um estagiário pergunta "qual o salário do diretor?" e a busca acha a planilha. Sem permissão na busca, o RAG vaza para dentro da própria empresa.
- **Como:** já usamos usuário de banco só de leitura, servidor MCP com uma ferramenta e agente com limite de voltas. Temos um dono só, então não há permissão por pessoa.
- **Tema:** controle de acesso · segurança de agentes.
- **Explique em uma frase:** "A IA só mostra e só faz o que aquela pessoa já poderia ver e fazer."

## 4. Crachá e cofre: acesso e segredos

- **O que é:** **SSO** é um login só para todos os sistemas, ligado ao cargo. O **cofre de segredos** guarda senhas e chaves, troca de tempos em tempos e registra quem leu.
- **No dia a dia:** o crachá da firma abre as portas do seu cargo. Na saída, o crachá é desligado e todas fecham juntas. A chave do cofre fica com o banco, com livro de retirada.
  - **Onde a comparação falha:** crachá perdido se percebe. Senha copiada continua funcionando sem ninguém notar.
- **Por que:** com senha em cada sistema, quem sai da empresa continua entrando no que foi esquecido.
- **Como:** aqui os serviços só atendem a própria máquina, o acesso de fora é pela rede privada e os segredos ficam em `.env` fora do git. Para uma pessoa basta.
- **Tema:** gestão de identidade.
- **Explique em uma frase:** "Um login por pessoa e os segredos num cofre que registra quem abriu."

## 5. Provar antes de servir: observação e mudanças

- **O que é:** **observação** é ver o que o sistema fez: painel, alerta e avaliação com perguntas de usuários reais. **Mudança controlada** é revisão por outra pessoa, um **ambiente de teste** (cópia onde errar não machuca) e volta rápida à versão anterior.
- **No dia a dia:** prato novo é provado na cozinha antes de ir ao cardápio. Se o salão reclamar, a receita antiga volta no mesmo dia.
  - **Onde a comparação falha:** a receita dá o mesmo prato. O modelo pode responder diferente à mesma pergunta.
- **Por que:** quem escreve não enxerga o próprio erro. E ninguém lê mil rastros por dia: a máquina avisa e a pessoa investiga.
- **Como:** temos o painel Langfuse só com metadados, as provas diárias e os testes. Faltam o alerta, o segundo revisor e o ambiente de teste.
- **Tema:** LLMOps · gestão de mudanças.
- **Explique em uma frase:** "Toda mudança passa por outra pessoa e por um teste, e tem caminho de volta."

## 6. Incêndio e LGPD: backup e dados pessoais

- **O que é:** duas obrigações. O **backup** segue a regra 3-2-1, com cópia em outra cidade e ensaio de restauração com prazo. Os **dados pessoais** seguem a **LGPD**: um responsável nomeado, um motivo legal para guardar e atendimento a quem pede para ser apagado.
- **No dia a dia:** a cópia do caderno de receitas fica em outro bairro. A ficha do cliente com alergias só é guardada com motivo, e sai quando ele pede.
  - **Onde a comparação falha:** ficha de papel se rasga. Dado de cliente se espalha por log, índice e backup, e precisa sair de todos.
- **Por que:** um incêndio leva os dois discos da mesma máquina. E um cliente que pergunta "o que vocês têm sobre mim?" precisa de resposta, sob pena de multa.
- **Como:** temos backup cifrado diário com restauração conferida, dado sensível só em modelo local e logs apagados em 90 dias. Falta a cópia fora da máquina.
- **Tema:** recuperação de desastres · privacidade.
- **Explique em uma frase:** "Cópia longe, restauração ensaiada e saber onde está cada dado de cada pessoa."

## Resumo

| Aqui | Numa empresa |
|---|---|
| Uma pessoa lembra | Dono, plantão e SLA |
| Um gateway | Cópias, chaves e teto por time |
| Um dono vê tudo | Permissão por pessoa e por agente |
| `.env` | SSO e cofre |
| Testes antes do commit | Revisão, ambiente de teste e volta |
| Cópia na mesma máquina | Cópia em outra cidade e LGPD |

Três coisas continuam iguais: classificar o dado antes de escolher o modelo, dar o mínimo de permissão e provar com número.

## Teste-se

1. Por que "está no ar" não basta num sistema de IA?
2. Dez pessoas, uma placa, 89 segundos por resposta: quanto espera a última?
3. Como um RAG vaza dado sem ninguém invadir nada?
4. O que acontece com os acessos de quem sai da empresa, com e sem SSO?
5. Por que o backup na mesma máquina não basta?

<details><summary>Respostas</summary>

1. Ele pode responder errado e parecer saudável. Por isso há avaliação além do alerta.
2. Perto de 15 minutos (10 × 89 s).
3. Entregando a quem pergunta um trecho de documento que a pessoa não podia abrir.
4. Com SSO fecham juntos. Sem ele, fica aberto o que foi esquecido.
5. Incêndio, roubo ou pico de energia levam os dois discos.

</details>
