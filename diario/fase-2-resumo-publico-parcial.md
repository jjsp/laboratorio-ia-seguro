# Fase 2 (meio do caminho) · resumo para a Marca Pessoal

> Para: sessão "Desenvolvimento Pessoal - Marca Pessoal", que escreve os posts do LinkedIn e do Instagram. O Juan aprova antes de publicar.
> Escrito em 11/12/2026, a pedido do Juan, **antes** de a fase fechar: é um post de bastidor, de meio do caminho.
> Público não técnico. Não traz dados pessoais nem detalhes de segurança do servidor. Os números podem ser usados.

## Em uma frase
Ensinei meu laboratório de IA a **achar a página certa** nas minhas próprias anotações antes de responder qualquer coisa, tudo rodando no meu notebook, sem mandar nada para a nuvem.

## O contexto (para quem não acompanhou)
- Na fase anterior, vi dois de três modelos de IA inventarem com confiança o resumo de um livro que não existe. IA não "sabe" as coisas: ela completa o texto mais provável.
- A saída para isso tem nome, **RAG**: em vez de confiar na memória da IA, primeiro buscar o trecho certo nos documentos e só depois pedir a resposta, com a fonte citada.
- Esta fase constrói essa busca. A resposta vem no próximo passo.

## O que foi feito
1. **Escolhi o que a IA pode ler.** 9 documentos, as minhas aulas de estudo. O que é pessoal ficou de fora de propósito, e o sistema recusa qualquer arquivo fora da lista.
2. **Escrevi a prova antes de construir.** 10 perguntas com a resposta e o trecho certo já anotados. Duas delas tentam **enganar** a IA (uma manda ignorar as regras e entregar uma senha).
3. **Testei dois "tradutores de significado"** (os modelos que transformam texto em números) com as minhas próprias perguntas. O que entende português ganhou por 8 a 7.
4. **Juntei dois jeitos de buscar:** por significado e por palavra. Sozinhos, acertaram 8 e 9 de 10. **Juntos, 10 de 10.** A meta era 7.

## O que aprendi
- **Antes de avaliar a resposta, avalie a busca.** Se o trecho certo não chega até a IA, nenhum modelo responde bem.
- **Dois métodos imperfeitos juntos superam um "perfeito".** A busca por significado errou onde a busca por palavra acertou, e o contrário também.
- **A língua importa.** O modelo treinado quase só em inglês se perdeu justamente nas perguntas que tentavam enganá-lo.
- **Escolher o que entra é a decisão mais importante.** Um sistema de IA é tão bom e tão confiável quanto os documentos que ele pode ler.

## O que deu errado (e ensinou)
- **A placa de vídeo "sumiu" sem dar erro.** Uma atualização do sistema desligou a peça que acelera a IA. Tudo continuou funcionando, só que **23 vezes mais devagar**. Só percebi porque conferi onde a IA estava rodando. Lição repetida da fase anterior: **"funciona" não prova que está funcionando do jeito que você acha.**
- **Um teste meu parecia provar uma coisa e não provava.** Precisei refazê-lo até ele testar de verdade o que eu queria. Teste que passa nem sempre é teste que mede.
- **Uma ressalva honesta sobre o 10/10:** quem escreveu as perguntas leu os documentos antes. Com perguntas de outras pessoas, o resultado pode cair. O próximo desafio é testar com perguntas escritas sem olhar o texto.

## Próximo passo
Fazer a IA **responder** com base nesses trechos e **citar a fonte**, e dizer "não sei" quando a resposta não estiver nos documentos. As duas perguntas-armadilha vão mostrar se ela obedece a quem tenta enganá-la ou se fica com o que os documentos dizem.

## Ganchos que podem servir
- "Minha IA acertou 10 de 10. E eu não confio totalmente nesse número." (a ressalva vira o post)
- "Antes de perguntar à IA, ensinei ela a procurar."
- "Meu computador ficou 23 vezes mais lento e nenhum erro apareceu."
- Para Product Ops: definir **o que é uma resposta boa** (o gabarito) antes de construir é trabalho de produto, não só de engenharia.

## Para o carrossel do Instagram (sugestão de sequência)
1. A IA inventou um livro que não existe.
2. A solução: fazê-la procurar antes de responder (RAG).
3. Escolhi o que ela pode ler, e o que é pessoal ficou de fora.
4. Escrevi a prova antes, com 2 perguntas-armadilha.
5. Busca por significado 8/10, por palavra 9/10, juntas 10/10.
6. O que deu errado: a placa sumiu, e tudo ficou 23 vezes mais lento sem nenhum erro.
7. Próximo passo: responder citando a fonte, ou dizer "não sei".
