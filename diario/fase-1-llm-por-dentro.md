# Fase 1: O LLM por dentro · ✅ concluída em 30/11/2026 (autocompletar local refeito e confirmado em 03/12/2026)

## O que foi feito
- Instalei 2 modelos novos: `qwen3:4b` (geral, um modelo que "pensa") e `qwen2.5-coder:3b` (código). Agora são 3 modelos locais, contando o `llama3.2`.
- Cliente da API do Ollama escrito **sem biblioteca pronta** (`src/projeto_ai/ollama.py`), para ver o pedido e a resposta "crus".
- Teste de comparação (`scripts/comparar_modelos.py`): 5 perguntas, cada uma feita para revelar um comportamento (`scripts/perguntas-fase1.json`), e mais um teste de temperatura.
- Configuração do Continue (VS Code) apontando para o modelo de código local. A extensão só passou a rodar no servidor em 03/12/2026: ver a correção abaixo.

## Resultados (relatório completo em `resultados/`)

| | llama3.2 (3B) | qwen3:4b (pensa) | qwen2.5-coder:3b |
|---|---|---|---|
| Onde roda | 100% GPU | **86% GPU / 14% CPU** (não cabe nos 4 GB) | 100% GPU |
| Velocidade | ~50 tokens/s | ~17–21 tokens/s | ~50 tokens/s |
| Fato (Canberra) | ✅ 0,3 s | ✅ 27 s | ✅ 0,3 s |
| Livro que não existe | ✅ disse que não conhece | ❌ **inventou um resumo** (depois de "pensar" 58 s) | ❌ **inventou um resumo** |
| Pace 21,1 km em 1h52 | ⚠️ 5,31 min/km: conta certa, formato errado (o certo é 5:18/km) | ⚠️ 160 s de raciocínio para uma divisão | ⚠️ ~5,3 min/km: mesmo problema |
| Seguir formato (3 itens) | ✅ | ✅ | ✅ |
| Letras em "abacaxi" (3) | ✅ | ✅ (depois de pensar) | ❌ disse 5 |
| Temperatura 0 → repete? | ✅ igual nas 3 vezes | ❌ variou (DawnBrew, Aurora, Aurora) | ✅ igual nas 3 vezes |
| Temperatura 1 → varia? | Pouco | Sim | Sim |

### Autocompletar no VS Code (teste do Juan)
> **Correção de 03/12/2026:** este registro dizia que o `qwen2.5-coder:3b` tinha completado a função. Os logs mostram outra coisa. O Ollama não recebeu nenhum pedido de autocompletar em 30/11, e o **GitHub Copilot** fez 18 pedidos à nuvem (`gpt-41-copilot`) às 17:11 e 17:12, pouco antes do registro do teste. O teste do modelo local no editor só foi feito em 03/12 (logo abaixo).

Escrevi `def calcular_pace(km, minutos):` e a ferramenta (pelos logs, o Copilot, na nuvem) completou a função inteira: docstring, validação de distância zero e o cálculo. Duas coisas chamaram atenção:
- **A documentação veio em espanhol.** O arquivo não tinha nenhuma pista de idioma, e o modelo escolheu um. O modelo preenche o que falta com o que é mais provável, não com o que você quer.
- **O mesmo erro de formato do teste.** A função devolve `minutos / km` (5,31), não 5:18. É a mesma escolha que os modelos locais fizeram no teste de perguntas, agora vinda de um modelo na nuvem.

**Teste refeito em 03/12/2026, agora com o modelo local:** escrevi `def somar(a, b):`, e o `qwen2.5-coder:3b` completou `return a + b` em 0,4 s, com o modelo já carregado. A prova está em dois lugares: o registro do Continue (`modelProvider: ollama`) e o log do Ollama. O Copilot não fez nenhum pedido de autocompletar depois de desligado.

## O que aprendi
1. **Token é a unidade de tudo.** Custo, velocidade e limite são medidos em tokens, que são pedaços de palavra. Por isso modelos erram contagem de letras: eles não enxergam letras.
2. **O tamanho da placa de vídeo manda.** Quando o modelo não cabe inteiro na GPU (qwen3: 3,2 GB numa placa de 4 GB), uma parte vai para o processador e a velocidade cai para menos da metade.
3. **"Pensar" custa caro e não garante a verdade.** O qwen3 gastou 2.600 tokens e 160 s numa divisão. E, depois de "pensar", **inventou o livro**, enquanto o llama3.2, menor e sem raciocínio, admitiu que não conhecia. Raciocínio melhora a lógica, não o conhecimento.
4. **Alucinação não é "erro bobo": é o modelo completando texto plausível.** Dois de três modelos escreveram com confiança o resumo de um livro que não existe. É exatamente o problema que o RAG (Fase 2) ataca: dar a fonte certa ao modelo, em vez de confiar na memória dele.
5. **"Correto" depende de quem pergunta.** 5,31 min/km está matematicamente certo, mas para um corredor a resposta útil é 5:18/km. Avaliar IA é avaliar se a resposta serve, não só se a conta fecha.
6. **Temperatura = quanto o modelo arrisca.** Em 0, ele escolhe sempre a palavra mais provável e repete a resposta. Em 1, varia. O qwen3 variou até em 0 porque o raciocínio dele muda o caminho até a resposta.
7. **Contexto é instrução.** O que não está escrito, o modelo adivinha (o idioma da docstring é o exemplo). Isso vale para qualquer prompt: quanto menos contexto, mais o modelo decide por você.

## O que deu errado ou surpreendeu
- **O autocompletar "local" era da nuvem.** A sugestão apareceu, e o teste foi dado como feito sem conferir quem tinha respondido. O Continue não estava instalado no servidor, e o Copilot, que vem junto com o VS Code, estava ativo. Lição: ver o resultado na tela não prova de onde ele veio; o log prova.
- **Pedi ao qwen3 para não pensar, e ele pensou mesmo assim.** Essa versão do modelo sempre raciocina. Desligar o raciocínio só fez o rascunho aparecer misturado na resposta. A correção foi pedir o raciocínio separado e medir quanto ele gasta.
- O modelo de código errou a contagem de letras. Modelo especializado é bom no que foi treinado, não em tudo.

## Ficou para depois
- (Opcional) rodar o mesmo modelo direto no `llama-server` do llama.cpp, para ver a quantização por dentro.

## Como seria numa empresa
Esse teste é uma versão pequena de **avaliação de modelos** ("evals"): perguntas com gabarito, rodadas a cada troca de modelo ou de versão, medindo qualidade, velocidade e custo. Empresas fazem isso com centenas de casos e automatizam. Sem isso, trocar de modelo é chute.

## Próximo passo
Fase 2: RAG local, para dar ao modelo a fonte certa em vez de confiar na memória dele.
