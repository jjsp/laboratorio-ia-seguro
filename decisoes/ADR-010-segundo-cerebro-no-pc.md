# ADR-010: o segundo cérebro pode usar o PC, com as mesmas três travas

- **Data:** 2026-12-16
- **Status:** **aceita (Juan, 16/12/2026)**. Rascunho do Claude, a pedido do Juan. Em vigor desde 16/12/2026: revisão do Windows feita pelo Juan e v1.1 da função instalada.
- **Fase:** 4, depois do critério de pronto. Revê o item 6 da [ADR-005](ADR-005-pc-windows-como-motor-de-modelos.md) ("só dado público no PC"), usando o gatilho que ela mesma deixou: travas provadas, Windows revisado e uma ADR nova. Mantém a [ADR-003](ADR-003-claude-code-no-segundo-cerebro.md) (dado sensível só em modelo local) e a [ADR-008](ADR-008-regra-de-sensibilidade-no-gateway.md) (o gateway segue mandando dado sensível só para o notebook).

## Contexto
A medição de 16/12 (diário da Fase 4; aula 10, seção 7) comparou 7 configurações em 6 perguntas sobre o segundo cérebro. O `llama3.1:8b` deu respostas visivelmente melhores que o `llama3.2` (3B), mas no notebook ele roda metade na CPU: 35 a 90 s por resposta. No PC (RTX 5060, 8 GB), ele cabe inteiro na placa.

O PC é local (não é nuvem): o dado não sai de casa e trafega cifrado pelo Tailscale. A ADR-005 o tratou como **menos confiável** que o notebook por ser a máquina de uso diário, com mais programas. Por isso ela vetou dado pessoal até o Windows ser revisado.

## Decisão
1. **Só a função "Segundo cérebro (local)" do Open WebUI usa o PC para dado sensível.** O gateway não muda: a regra `sensivel` da ADR-008 continua recusando o PC para todos os outros clientes.
2. **As três travas da ADR-005 ficam como estão.** O pedido vai do servidor ao Caddy do PC (o IP do PC no Tailscale), com a chave `OLLAMA_PC_KEY`, passando pela regra do Tailscale e pelo Firewall do Windows. Nenhuma porta nova e nenhuma regra relaxada.
3. **A busca continua no servidor.** A busca, os embeddings e o banco (`rag_cerebro`) seguem no notebook. Ao PC vão só a pergunta e os trechos escolhidos, nada da base inteira.
4. **Destinos fixos no código.** A função conhece exatamente dois endereços, os dois em constantes e sem campo editável na tela: o PC (pelo Caddy) e o notebook (`127.0.0.1:11434`). Nenhum outro destino é aceito.
5. **O PC falhou, o notebook responde.** A função espera a conexão com o PC por até 3 s. Se ele estiver desligado, em jogo ou sem resposta, ela responde pelo notebook com o `llama3.2`. Ninguém precisa avisar o sistema.
6. **O log mostra quem respondeu.** Cada consulta registra a máquina (`pc` ou `notebook`), o modelo e o tempo. O Caddy continua registrando só quem chamou, quando e a resposta, nunca o corpo do pedido.
7. **A chave do PC entra no container do Open WebUI.** É o custo da decisão: o container passa a guardar `OLLAMA_PC_KEY`. Ela vem do `infra/.env` (permissão 600), como a senha do `rag_cerebro`.
8. **Prova antes de valer.** O `provar_cerebro.py` ganha casos para:
   - a função só falar com os dois destinos fixos;
   - com o PC ligado, a resposta vir do PC (pelo log da função e pelo log do Caddy);
   - com o PC fora, a resposta vir do notebook;
   - o gateway continuar recusando dado sensível para o PC (o `testar_sensivel.py` segue 6/6).

   E o teste do teste.

## Condições (o gatilho da ADR-005), antes de valer
- [x] **Travas provadas:** foram provadas uma a uma na Fase 3 (diário da Fase 3). Basta repetir, a partir do servidor, o `curl` sem a chave (precisa dar 401).
- [x] **Windows revisado pelo Juan (16/12/2026, informado por ele; o Claude não tem como conferir o PC):**
  - Windows Update em dia;
  - Defender (ou outro antivírus) ativo;
  - lista de programas instalados revisada, com atenção a acesso remoto (AnyDesk, TeamViewer etc.) e ao que não é reconhecido;
  - o Ollama sem `OLLAMA_DEBUG`, porque no modo de depuração o log do Ollama pode trazer o conteúdo dos pedidos.
- [x] **Aceite do Juan** nesta ADR (16/12/2026).

## Alternativas consideradas
- **Mudar a regra `sensivel` do gateway para aceitar o PC:** descartada por ora. Ela abriria o PC a todo cliente do gateway, e só a função precisa dele.
- **Rodar o 8B no notebook:** funciona e cumpre as regras de hoje, mas leva de 35 a 90 s por resposta. Fica como volta possível.
- **Não usar o PC:** é o caminho seguro. Nesse caso, o ganho vem só da mudança no título da anotação.

## Consequências
- ✅ Respostas melhores no segundo cérebro, em poucos segundos, sem o dado sair de casa.
- ✅ A regra do gateway e as três travas não mudam.
- ⚠️ O dado pessoal passa a ser processado na máquina menos protegida. Os controles: as travas, a revisão do Windows, o log e a volta para o notebook.
- ⚠️ A chave do PC passa a estar em dois lugares no servidor (o `.env` do ecossistema e o container do Open WebUI).
- 🔁 **Rever** quando instalar no PC um programa de acesso remoto, se o PC passar a ser usado por outra pessoa, ou se alguma trava falhar numa prova.
- 🏢 **Em escala (empresa):** é a classificação de dados aplicada a quem processa. A máquina só recebe dado sensível depois de passar por *hardening* e auditoria, e o roteamento por sensibilidade fica no código, não na boa vontade de quem chama.

## Evidência (16/12/2026)
- `provar_cerebro.py` 11/11. O Caddy recusou o pedido sem chave (401).
- Pergunta real no Open WebUI. O log da função registra `maquina: pc`, `llama3.1:8b`, `http://<ip-do-pc-no-tailscale>:<porta>` e 4,3 s; no notebook, o mesmo modelo levava de 35 a 90 s. As tarefas automáticas (título, etiquetas e sugestões) também foram para o PC. No mesmo minuto, o Ollama do notebook recebeu só o `/api/embed`, nenhum `/api/chat`.
