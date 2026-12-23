# Fase 5 do laboratório de IA: resumo para público não técnico (22/12/2026)

Para a sessão "Desenvolvimento Pessoal - Marca Pessoal" virar post. Sem dados pessoais e sem detalhes de segurança do servidor.

## A ideia em uma frase
A Fase 5 foi sobre saber o que a IA fez e provar que o sistema continua de pé: ver cada chamada, testar sozinho todo dia e ter uma cópia de segurança que de fato volta.

## O que eu construí
- **Um painel que registra cada chamada à IA:** quanto tempo levou, quantos *tokens* (pedaços de texto) gastou, se deu erro. Ele guarda só esses números, nunca o texto das conversas.
- **Meu primeiro agente escrito do zero:** um programa em Python que decide sozinho se precisa abrir um arquivo para responder. Ele só lê, e cada passo aparece no painel.
- **Rotinas automáticas:** os testes rodam toda madrugada, os registros antigos são apagados depois de 90 dias e a cópia de segurança é feita cifrada.
- **Uma página "Como isto rodaria numa empresa":** o que muda quando saímos de uma pessoa usando para mil pessoas usando.

## Três aprendizados que valem para qualquer empresa
1. **"Aceito" não é "gravado".** O painel respondia "recebi" e jogava tudo fora. Só abrir o painel e olhar mostrou o problema.
2. **Modelo pequeno inventa quando não lê o arquivo.** Perguntei sobre valores de contas e ele respondeu com números bonitos que não existiam.
3. **Cópia de segurança só vale se for restaurada.** Eu restaurei tudo e comparei com o original: sem nenhuma diferença. A primeira versão do backup, aliás, não copiava nada em um caso específico. O teste achou.

## Para o post
- **Gancho possível:** "Meu painel dizia que estava tudo gravado. Estava vazio."
- **Mensagem central:** confiar na resposta de um sistema é diferente de conferir o que ele fez.
- **Números:** 57 testes automáticos, 12 aulas escritas, gasto R$ 0.
- **Termos que o público pode aprender:** observabilidade, agente de IA, cópia de segurança restaurada, "funciona" não é "está seguro".
