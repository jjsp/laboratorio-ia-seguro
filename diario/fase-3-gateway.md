# Fase 3: Gateway e modelos na nuvem · ✅ concluída em 14/12/2026

Aberta em 11/12/2026. Aula: [aula 09](../laboratorio/aula-09-gateway.md).

## O que foi feito
- **PC Windows como segunda máquina** ([ADR-005](../decisoes/ADR-005-pc-windows-como-motor-de-modelos.md)): RTX 5060 com `llama3.1:8b`, atrás de três travas independentes, cada uma provada sozinha a partir do servidor: a regra do Tailscale (formato `grants`, com testes), o Firewall do Windows por programa e um proxy (Caddy) que exige chave.
- **Comparação das máquinas e o porteiro:** o PC citou a fonte 8 de 8 vezes e foi ~7× mais rápido, mas inventou uma resposta com citação falsa fora da base ("Sydney [1]"). Corrigido no código, não no prompt: abaixo de 0,30 de semelhança, o RAG diz "não sei" sem chamar o modelo, e a prova passou a conferir nomes e números.
- **Gateway** ([ADR-006](../decisoes/ADR-006-litellm-como-gateway-com-controles.md)): LiteLLM só pela imagem oficial, fixada por digest, com a assinatura conferida pelo Juan (cosign), quarentena de 14 dias, container fechado e log sem corpo. Motivo: dois ataques à cadeia de suprimentos do LiteLLM em 2026. O RAG pede `rag-resposta`, e o gateway manda ao PC ou volta sozinho para o notebook.
- **Porteiro de pedido:** uma prova campo a campo achou dois furos que a lista de proibidos do LiteLLM não pegava (`api_key` no pedido; chamar a máquina pelo nome real). A trava é uma lista do que é **permitido**, em código nosso no gateway.
- **Nuvem sem cartão** ([ADR-007](../decisoes/ADR-007-nuvem-sem-cartao.md)): o Gemini entrou pelo plano gratuito da API (gasto R$ 0). A ideia de usar as assinaturas Pro como API foi recusada (fere os termos da Anthropic; põe uma sessão pessoal num container) e foi para a Fase 4, como agentes usados do jeito oficial.
- **Regra `sensivel`** ([ADR-008](../decisoes/ADR-008-regra-de-sensibilidade-no-gateway.md)): rótulo `x-sensibilidade`, padrão sensível, e pedido sensível só vai ao Ollama do notebook, decidido pelo destino de fato (todas as máquinas e voltas).
- **Log de cada chamada (L5):** rota e código de resposta, sem pergunta, resposta nem chave; retenção de até 3 arquivos de 10 MB.

## Teste de pronto
**Critério:** a mesma pergunta passa pelos 3 motores pelo gateway, e um teste prova que um dado `sensivel` é recusado para a nuvem. (Antes da ADR-007, "3 modelos": Ollama, Claude e Gemini.)

| Motor, pelo gateway (14/12) | Modelo | Citou a fonte | Tempo médio | Relatório |
|---|---|---|---|---|
| notebook | `llama3.2` (3B) | 5/10, 1 citação inventada | 10,9 s | `resultados/fase2-respostas-gateway-2026-12-14-0501.md` |
| PC | `llama3.1:8b` | 8/10, nenhuma inventada | 1,4 s | `resultados/fase2-respostas-gateway-2026-12-14-0506.md` |
| nuvem | `gemini-3.1-flash-lite` | 9/10 | 2,8 s | `resultados/fase2-respostas-nuvem-2026-12-14-0916.md` |

Nos três, as 3 perguntas fora da base foram barradas pelo porteiro antes de qualquer modelo.

- **Regra `sensivel`:** `scripts/testar_sensivel.py`, **6/6**. Com a regra desligada por um minuto, os 3 casos de recusa deram ❌ e o script terminou com erro (teste do teste). ✅
- **Roteamento:** `scripts/provar_roteamento_gateway.py`, **19/19** com o PC aberto e fechado. Antes do porteiro, 11/13.

## O que aprendi
1. **Toda porta nova é uma superfície nova.** Escrever a ADR antes de abrir a porta do PC obrigou a decidir quem passa e como provar que o resto fica de fora, e cada trava foi provada sozinha.
2. **Modelo melhor não é modelo mais seguro.** O 8B citou melhor e inventou com mais confiança. O conserto certo foi determinístico (o porteiro), não mais uma instrução no prompt.
3. **De onde vem o programa importa tanto quanto o que ele faz.** Duas versões do LiteLLM foram adulteradas em 2026. Digest, assinatura e quarentena tratam o gateway como cadeia de suprimentos.
4. **Lista de proibidos fica um passo atrás.** A do LiteLLM era boa e mesmo assim deixou passar dois truques. A lista de permitidos faz o desconhecido nascer recusado.
5. **Regra presa ao nome é frágil; olhe o destino.** O `rag-resposta` parece inofensivo e manda para o PC.
6. **Padrão seguro.** Sem rótulo, sensível: esquecer trava, em vez de vazar.
7. **Uma prova que não pode falhar não prova nada.** Duas vezes: o porteiro que barrava tudo deu "18/18", e o teste do `sensivel` só vale porque falha com a regra desligada.
8. **Grátis tem preço e fila.** No plano gratuito do Gemini, o Google pode ler o que é enviado, e o primeiro modelo escolhido devolveu "alta demanda".
9. **Assinatura não é API.** O login do plano Pro é para uma pessoa usar o produto.

## O que deu errado ou surpreendeu
- **A regra do Tailscale** foi escrita no formato antigo (`acls`); a conta usa `grants`. Reescrita e colada pelo editor JSON.
- **O Caddy gravou a chave em disco** (`autosave.json`). Desligado com `persist_config off`, e o arquivo foi apagado.
- **O 8B inventou "Sydney [1]"** para uma pergunta fora da base, com citação. A prova pegou o "não disse que não sabe"; a citação falsa só foi pega depois da conferência de nomes e números.
- **A tentativa do Claude de baixar e rodar o cosign foi barrada.** Virou premissa de segurança do projeto inteiro: programa baixado da internet, quem roda é o Juan.
- **O corpo de exemplo da documentação da API do gateway desligou a volta para o notebook.** Foi a pista para a prova campo a campo do bloco 4.
- **O Claude errou o formato da chave do Gemini** (disse `AIza`; as novas começam com `AQ.`) e apagou uma chave boa. O Juan gravou de novo.
- **`docker restart` não relê o `.env`.** Foi preciso recriar o container.
- **O `gemini-3.6-flash` deu 503 e 408** no plano gratuito; o `flash-lite` respondeu.

## Revisão SAIF (5 perguntas)
1. **Que dados novos entraram? Estão classificados?** Nenhum conjunto novo. Os trechos públicos do RAG (`rag.FONTES`) passaram a ir ao PC e ao Gemini; os dois destinos estão no inventário como "só público". Os pedidos agora carregam a classificação (`x-sensibilidade`), com padrão sensível.
2. **Que componente ou integração nova entrou? Está no inventário, com a versão fixada?** Sim: Ollama 0.40.22 e `llama3.1:8b` no PC (ID `46e0c10c039e`), Caddy 2.11.9 (SHA512 conferido), a regra do Tailscale (no repositório), LiteLLM v1.108.20 (digest e assinatura), o porteiro de pedido (código nosso, montado só para leitura) e o `gemini-3.1-flash-lite` (plano gratuito).
3. **Algum caminho novo por onde um dado sensível pode sair da máquina?** **Sim, dois:** o PC (pelo Tailscale) e o Gemini (pela internet). Os dois só aceitam pedido rotulado `publico`; sem rótulo, o gateway recusa (ADR-008, 6/6). O que a regra não pega: uma pessoa que rotula como público um dado sensível. A defesa é de processo (o segundo cérebro não entra em fluxo com `publico`) e um detector de conteúdo, na fila. Fora do gateway, nada mudou (o Claude Code segue a ADR-003).
4. **A saída do modelo é usada por outro sistema? Com que validação?** Não. A resposta só é exibida. As citações e os nomes e números são conferidos pelo programa, e nada do que o modelo escreve é executado.
5. **Existe um teste que ataca o que foi construído?** Sim, três: a prova de roteamento (19 tentativas de trocar o destino, a chave ou a volta), o teste do `sensivel` (com o teste do teste) e as perguntas de injeção e fora da base da prova das respostas, rodadas nos três motores.

**Lacunas:** **L5 parcial** (14/12): cada chamada ao gateway fica no log, sem corpo, com retenção por tamanho; falta um registro com o motor e o rótulo de cada chamada (Fase 5, painel). A L11 segue fechada; a regra do Tailscale agora também está no repositório.

**Autoavaliação oficial do SAIF** (Risk Self Assessment, como *Model Consumer*): **não rodada nesta fase.** Fica com o Juan, se quiser.

## Como seria numa empresa
- O gateway é um serviço da plataforma, com dono, e nenhum time chama um provedor direto: a regra de dados, o teto e o log valem para todos.
- Cada sistema tem a **própria chave**, presa aos modelos que pode usar e ao seu teto. A sensibilidade vem também da chave, não só do rótulo do pedido.
- Os provedores de nuvem entram por **contrato pago**, com cláusula de não uso dos dados para treino. Plano gratuito não recebe dado da empresa.
- A imagem do gateway passa por um registro interno, com varredura e assinatura conferida, antes de chegar à produção.
- A prova de roteamento e o teste do `sensivel` rodam a cada mudança na configuração, como testes de código.

## Fila (melhorias fora do critério)
- **Prova:** ler citações no formato `[1, 2]`; "APIs" marcado como nome sem apoio (falsos alarmes no Gemini); a conferência ainda não pega resposta errada escrita só com palavras dos trechos.
- **Regra:** detector de conteúdo (CPF, caminhos do segundo cérebro (pasta privada)) como camada extra ao rótulo.
- **Infra:** o Caddy subir sozinho com o Windows; testar o PC totalmente desligado (o gateway espera até 90 s antes de voltar).
- **Feito depois do fechamento (14/12):** Groq no gateway com o `gpt-oss-20b` (ADR-007, item 6; aula 09, seção 12). Os Llama não estão no plano gratuito desta conta.
- **Do passado:** o limiar 0,30 testado com perguntas do Juan escritas sem olhar o texto; a base atualizada sozinha quando um documento mudar.

## Próximo passo
**Fase 4:** agentes e MCP. Briefing em `contexto/fases/fase-4-agentes-mcp.md`.
