# Aula 00 · O mapa: o que é um "ecossistema de IA"

**Objetivo da aula:** saber nomear as peças de um sistema de IA e dizer onde cada coisa que fizemos se encaixa.

---

## A pergunta de partida
Quando alguém diz "usar IA", quase sempre está falando de **uma** peça: o modelo (o ChatGPT, o Claude, o Gemini).
Mas um sistema de IA de verdade, numa empresa ou na sua casa, tem várias camadas em volta do modelo. **O modelo é o motor, não o carro.**

## As camadas (de baixo para cima)

```
 7. Observação ........ log de cada chamada, custo, avaliação contínua          (Fase 5)
 6. Agentes ........... o modelo usa ferramentas (buscar, calcular, agir) — MCP  (Fase 4)
 5. Gateway ........... uma porta única para vários modelos, com regras e teto   (Fase 3)
 4. Conhecimento ...... RAG: documentos → vetores → busca → resposta com fonte   (Fase 2)
 3. Interface ......... onde a pessoa conversa: Open WebUI, VS Code, scripts     (Fases 0–1)
 2. Modelos ........... os LLMs em si: llama3.2, qwen3, qwen2.5-coder, Claude…   (Fase 1)
 1. Fundação .......... máquina, rede, segurança, banco de dados, código         (Fase 0 e antes)
```

### Cada camada, em uma linha
1. **Fundação:** onde tudo roda e quem consegue chegar lá. Se essa camada falhar, nada em cima é seguro.
2. **Modelos:** o "cérebro" que gera texto. Uns rodam na sua máquina (locais), outros na nuvem (Claude, Gemini).
3. **Interface:** a porta de entrada para as pessoas usarem os modelos.
4. **Conhecimento (RAG):** o modelo não sabe tudo e às vezes inventa. O RAG dá a ele o documento certo na hora de responder.
5. **Gateway:** quando há vários modelos, uma peça central decide para onde cada pedido vai, controla o gasto e aplica as regras (ex.: dado sensível não sai da máquina).
6. **Agentes:** o modelo deixa de só responder e passa a **usar ferramentas**: buscar num banco, rodar uma conta, chamar um sistema.
7. **Observação:** sem medir, você não sabe se melhorou, quanto custou ou o que deu errado.

## Onde estamos

| Camada | Situação em 01/12/2026 |
|---|---|
| 1 · Fundação | ✅ Segura: serviços só na máquina, acesso de fora só pelo Tailscale, banco com pgvector pronto |
| 2 · Modelos | ✅ 3 modelos locais instalados e comparados com um teste próprio |
| 3 · Interface | ✅ Open WebUI (chat) e VS Code com autocompletar local |
| 4 · Conhecimento | ⏭️ Próxima fase (Fase 2) |
| 5 · Gateway | Fase 3 |
| 6 · Agentes | Fase 4 |
| 7 · Observação | Fase 5 (o teste da Fase 1 já é uma semente disso) |

## Por que construir na ordem de baixo para cima
- **Segurança antes de funcionalidade.** Colocar documentos num RAG antes de fechar a rede seria expor esses documentos.
- **Entender o motor antes de turbinar.** Sem saber como um modelo erra (Fase 1), você não sabe se o RAG (Fase 2) melhorou alguma coisa.
- **Uma camada por vez** cabe no bloco de estudo e deixa cada fase com um "pronto" claro.

## Explique em uma frase
> "Um sistema de IA não é só o modelo: é a fundação segura, os modelos, a interface, a base de conhecimento, um gateway que controla custo e regras, os agentes que usam ferramentas e a observação que mede tudo. Estou construindo uma camada por vez."

---

## Como seria numa empresa
As mesmas 7 camadas aparecem em qualquer empresa que leva IA a sério. A diferença é que cada camada tem um time ou um fornecedor:
- fundação = time de infra e segurança;
- gateway = time de plataforma;
- observação = MLOps / LLMOps.

Em Product Ops, o seu papel é **enxergar o mapa inteiro** e saber perguntar "quem cuida desta camada?" quando algo dá errado.

## Teste-se
1. Por que dizemos que "o modelo é o motor, não o carro"?
2. Em qual camada entra a regra "dado sensível não sai da máquina"?
3. Por que a segurança veio antes do RAG?

<details><summary>Respostas</summary>

1. Porque um sistema de IA útil precisa de várias peças em volta do modelo: segurança, interface, conhecimento, controle de custo, ferramentas e medição.
2. No **gateway** (camada 5), que decide para onde cada pedido vai. Na Fase 3 ele vai recusar mandar dado `sensivel` para a nuvem.
3. Porque o RAG coloca documentos ao alcance do modelo. Se a rede estivesse aberta, esses documentos ficariam ao alcance de qualquer aparelho do wi-fi.
</details>
