# ADR-002: SAIF do Google como referência de segurança

- **Data:** 2026-12-01
- **Status:** aceita

## Contexto
A Fase 0 fechou uma exposição real ([ADR-001](ADR-001-acesso-so-via-tailscale.md)), mas cada decisão de segurança foi tomada caso a caso. As próximas fases trazem riscos que a segurança tradicional não cobre sozinha: documentos dentro do prompt (RAG), chamadas à nuvem (gateway) e modelos que usam ferramentas (agentes).
Faltava um **mapa comum** para perguntar "que riscos esta mudança cria?" sempre do mesmo jeito.

## Decisão
1. O **SAIF** (*Secure AI Framework*, Google) é a referência de segurança de **todo o `projeto-ai`**, para o que existe e para o que vier. O resumo aplicado está em [`seguranca/SAIF.md`](../seguranca/SAIF.md).
2. Atuamos como **consumidores de modelo**. Se um dia houver fine-tuning, os riscos de criador passam a valer.
3. **Ao começar cada fase**, marcar os riscos SAIF que ela toca, e os controles entram no "construir".
4. **Ao fechar cada fase**, a revisão SAIF (5 perguntas da seção 6 do `SAIF.md`) faz parte do "pronto quando", e o inventário é atualizado.
5. Agentes (Fase 4 em diante) seguem os 3 controles do SAIF para agentes: permissão mínima, aprovação do usuário para ações que alteram dados, e registro de cada ação.

## Por que o SAIF
- É **específico de IA**: tem riscos como prompt injection, vazamento de dado sensível e ações indevidas de agentes, que frameworks gerais de segurança não detalham.
- Separa **criador** e **consumidor** de modelo, o que deixa claro o que é responsabilidade nossa.
- Tem **ferramentas de autoavaliação** gratuitas, inclusive uma para agentes.
- Conversa com a trilha de estudo (Google Gen AI Leader) e com outras referências: o OWASP Top 10 for LLM, já citado no PLANO, continua como lista complementar de ataques.

## Consequências
- ✅ Toda fase passa pelo mesmo checklist de risco, e o aprendizado de segurança vira parte do laboratório.
- ✅ A avaliação de 01/12 já mostrou 9 lacunas, com dono e prazo.
- ⚠️ Mais um passo ao fechar cada fase (cerca de 1 bloco de 25 min).
- ⚠️ O SAIF é conceitual: diz **o que** proteger, não **como** configurar cada ferramenta. O "como" continua nas ADRs.
- 🏢 **Em escala (empresa):** o SAIF vira a base da política de uso de IA, do processo de aprovação de novos casos de uso e da revisão de fornecedores.
