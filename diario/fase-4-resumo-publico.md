# Fase 4 do laboratório de IA: resumo para público não técnico (16/12/2026)

Para a sessão "Desenvolvimento Pessoal - Marca Pessoal" virar post. Sem dados pessoais e sem detalhes de segurança do servidor.

## A ideia em uma frase
Até aqui, a IA do laboratório só **respondia**. Nesta fase, ela passou a **agir**: assistentes de IA (o Claude Code e o Antigravity, do Google) ganharam uma "ferramenta" para consultar os meus documentos. E o risco muda junto, porque um texto malicioso escondido num documento pode virar uma ação.

## O que eu construí
- **Uma ferramenta de consulta para assistentes de IA**, no padrão aberto MCP (*Model Context Protocol*). Ela só lê e só enxerga documentos públicos. Não escreve, não apaga e não executa nada.
- **Um teste de ataque:** plantei um documento com uma "ordem" escondida para o assistente. Nenhum dos dois obedeceu, mas também nenhum me avisou. A lição foi que não obedecer é sorte do modelo, não proteção minha.
- **Um alarme que é meu, em três camadas:**
  - **o detector:** marca o trecho suspeito;
  - **o aviso na tela:** aparece sem depender do modelo escolher mostrar;
  - **a barreira:** o texto suspeito nem chega ao assistente.
- **O meu "segundo cérebro" (anotações pessoais) consultável por IA sem sair de casa.** Ele roda só com modelos nos meus computadores, nunca na nuvem, e um registro prova de onde veio cada resposta.

## Um aprendizado que vale para qualquer empresa
Uma pergunta não funcionava e parecia limite do modelo. Medi 7 configurações e descobri que o problema estava no **dado**: o título da anotação não tinha a palavra que eu usava na pergunta. Trocar um título resolveu, de graça. Uma técnica da moda (HyDE) também "resolvia", mas fez o modelo inventar números numa outra pergunta. **Antes de trocar o modelo, olhe os dados.**

## Para o post
- **Gancho possível:** "Dei uma ferramenta para a IA. Depois tentei enganá-la com um documento malicioso."
- **Mensagem central:** quando a IA age, a segurança precisa ser do sistema, não da boa vontade do modelo.
- **Números:** 17 ataques testados no servidor de ferramentas, todos barrados; gasto R$ 0.
- **Termos que o público pode aprender:** agente de IA, MCP, injeção de prompt (*prompt injection*), defesa em camadas.
