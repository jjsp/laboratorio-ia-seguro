# Aula 01 · A bancada: a base do código

**Nível:** Iniciante · **Antes desta:** [aula 04](aula-04-melhorar-o-retorno.md) · **Depois:** [aula 02](aula-02-seguranca-primeiro.md)

**Objetivo da aula:** entender as ferramentas que sustentam todo o código do projeto e por que cada uma foi escolhida.

**Contexto:** tudo começou com um pedido simples: "conectar o Python ao PostgreSQL e gravar uma frase". (**Python** é a linguagem em que escrevemos os programas; **PostgreSQL** é o banco de dados.) Esse pedido trouxe junto as decisões que todo projeto de código toma cedo: como instalar bibliotecas, onde guardar senhas, como organizar as pastas e como guardar o histórico.

No restaurante da aula 00, esta aula é a **bancada** da cozinha: onde ficam os utensílios, a chave da despensa e o caderno de anotações.

---

## 1. uv: o gerenciador do projeto Python

- **O que é:** o `uv` é o programa que cuida das peças de um projeto Python.
  - **Bibliotecas:** código pronto que você instala em vez de escrever (aula 03). Entram com `uv add`.
  - **Ambiente isolado:** uma pasta (`.venv/`) com as bibliotecas só deste projeto. Não vai para o git (seção 6), porque o `uv sync` a recria.
  - `pyproject.toml`: a **lista do que o projeto precisa** (Python 3.14 ou mais novo, `psycopg2-binary`, `python-dotenv`).
  - `uv.lock`: a **foto exata** das versões instaladas. Com ele, o projeto se reconstrói igual em outra máquina.
- **No dia a dia:** uma receita e sua lista de compras. O `pyproject.toml` diz "farinha e ovos". O `uv.lock` é a nota do mercado, com marca e tamanho de cada item. O ambiente isolado é a gaveta separada para os ingredientes de quem tem alergia: um prato não contamina o outro.
  - **Onde a comparação falha:** com a mesma nota do mercado o bolo ainda pode sair diferente. Com o mesmo `uv.lock`, as bibliotecas são idênticas.
- **Por que:** um projeto Python precisa da versão certa do Python, das bibliotecas certas e de isolamento. Sem isolamento, atualizar uma biblioteca para um projeto quebra outro. O `uv` faz tudo isso, e rápido.
- **Como:** instalamos o `uv` em `~/.local/bin/uv` e criamos o projeto com ele. As bibliotecas entram com `uv add psycopg2-binary` e os programas rodam com `uv run python ...`.
- **Tema:** engenharia de software · reprodutibilidade.
- **Explique em uma frase:** "O uv cria uma caixa isolada para o projeto e anota as versões exatas, então o código roda igual hoje, amanhã e em outra máquina."

## 2. A estrutura de pastas: `src/` e `scripts/`

- **O que é:** duas pastas com papéis diferentes.
  - `src/`: **peças** que se reaproveitam.
  - `scripts/`: **programas** que você executa.

  ```
  ecossistema-ia/
  ├── src/projeto_ai/   ← código reutilizável
  │   ├── base/         ← config.py, db.py
  │   ├── clientes/     ← ollama.py, gateway.py
  │   ├── ferramentas/  ← mcp_rag.py
  │   └── rag/          ← busca.py, cerebro.py
  └── scripts/          ← teste_banco.py, comparar_modelos.py
  ```
- **No dia a dia:** na cozinha, o molho-base fica pronto na geladeira (peça), e cada prato o usa (programa). Se o molho muda, todos os pratos mudam juntos.
  - **Onde a comparação falha:** o molho acaba. A peça de código serve quantas vezes for preciso.
- **Por que:** a conexão com o banco é escrita uma vez, em `db.py`, e todos os scripts usam a mesma. Se o servidor ou a senha mudar, muda num lugar só.
- **Como:** no começo os arquivos ficavam soltos em `src/projeto_ai/`; a divisão em subpastas (os **subpacotes**) veio na Fase 5 (aula 11, seção 0). No `pyproject.toml` entrou um bloco `[build-system]` com `uv_build`, para o **pacote** `projeto_ai` (o conjunto das peças) ficar instalado no ambiente e poder ser usado por qualquer script.
- **Tema:** arquitetura de software · princípio DRY ("não se repita").
- **Explique em uma frase:** "Código que se repete vira peça em `src/`, e os scripts só montam as peças."

## 3. PostgreSQL e psycopg2: o banco de dados

- **O que é:**
  - **PostgreSQL:** o banco de dados, onde o projeto guarda informação de forma organizada e durável. A informação fica em **tabelas**, com linhas e colunas.
  - **psycopg2:** o **driver**, o tradutor entre o Python e o PostgreSQL.
- **No dia a dia:** o banco é o arquivo de fichas do restaurante, com gavetas etiquetadas. O driver é o intérprete entre o cozinheiro, que fala uma língua, e o arquivista, que fala outra.
  - **Onde a comparação falha:** um arquivista acha uma ficha mesmo com o nome meio errado. O banco só devolve o que o pedido descreve.
- **Por que:** um teste com uma tabela simples prova que o caminho inteiro funciona (Python → driver → banco → volta) **antes** de colocar coisas complexas em cima.
- **Como:** o `scripts/teste_banco.py` conecta no banco `projeto_ai` com o usuário `juan`, cria a tabela `referencias` (id, frase, data), grava uma frase e lista as linhas. É o mesmo banco que guarda os números do RAG desde a Fase 2, com o complemento **pgvector** (aula 04).
- **Tema:** dados · banco relacional.
- **Explique em uma frase:** "Antes de construir em cima, provei com uma tabela de teste que o Python conversa com o banco."

## 4. Segredos fora do código: o arquivo `.env`

- **O que é:** um **segredo** é uma senha ou chave. O `.env` é um arquivo de texto, só na sua máquina, onde os segredos ficam. O `.env.example` mostra **quais** nomes existem, sem os valores.
- **No dia a dia:** a receita da casa pode ser copiada e emprestada. A chave do cofre não vai colada na capa. O `.env.example` é a etiqueta "aqui vai a chave do cofre", sem a chave.
  - **Onde a comparação falha:** chave perdida se troca a fechadura e pronto. Senha que entrou no histórico do git continua lá para quem tiver o histórico.
- **Por que:**
  - Código é feito para ser **compartilhado** (git, backup, ajuda de IA, colegas). Senha não.
  - Uma senha que entra no git fica no histórico, mesmo que você a apague depois.
  - Com a configuração separada, o mesmo código roda com valores de teste ou de uso real.
- **Como:** a senha do banco saiu do código e foi para `ecossistema-ia/.env`.
  - O `config.py` lê o arquivo com a biblioteca `python-dotenv`.
  - Se a senha faltar, o programa para com uma mensagem clara, em vez de tentar conectar sem ela.
  - O `.env` está no `.gitignore` (a lista do que o git ignora) e tem permissão `600` (só o seu usuário lê).
- **Tema:** segurança · gestão de segredos.
- **Explique em uma frase:** "O código diz *como* conectar; o `.env`, que nunca vai para o git, diz *com qual senha*."

## 5. Um ponto único de conexão: `get_connection()`

- **O que é:** uma **função** (um trecho de código com nome, que se chama quando precisa) que abre a conexão com o banco. Todo o projeto passa por ela.
- **No dia a dia:** o prédio com uma portaria só. Quem entra passa por ali, e uma regra nova se aplica a todos no mesmo dia.
  - **Onde a comparação falha:** a portaria impede quem tenta pular o muro. A função só vale para o código que a usa; por isso a regra está escrita no `CLAUDE.md`.
- **Por que:** um só lugar sabe como conectar. Fica fácil trocar o banco, criar uma regra (por exemplo, conexão só de leitura) ou achar um problema.
- **Como:** criamos `projeto_ai.base.db.get_connection()`, e o `CLAUDE.md` manda usar sempre.
- **Tema:** arquitetura · ponto único de controle (a ideia do gateway da Fase 3, em tamanho menor).
- **Explique em uma frase:** "Todo o código pede a conexão numa única porta, então a regra de acesso fica num lugar só."

## 6. Git local, sem remoto

- **O que é:**
  - **Git:** guarda o histórico do projeto. Dá para ver o que mudou, quando e por quê, e voltar atrás.
  - **Commit:** um ponto salvo nesse histórico, com uma mensagem.
  - **Remoto:** uma cópia do histórico em um serviço na internet, como o GitHub.
- **No dia a dia:** um diário de obra guardado em casa. Cada anotação diz o que foi feito. Sem cópia no cartório (o remoto), ninguém de fora lê, e a segurança do diário é problema seu.
  - **Onde a comparação falha:** no diário você só lê o passado. No git você consegue voltar o projeto a ele.
- **Por que:**
  - Sem remoto porque a pasta irmã, o segundo cérebro, tem dados pessoais e financeiros. Não mandar para terceiros elimina o risco de vazar por um repositório mal configurado.
  - Cada commit leva **só os arquivos da tarefa**, para o histórico contar uma história limpa.
- **Como:** o projeto é versionado com git e **não tem remoto**, por decisão sua. O backup é um arquivo cifrado (ilegível sem a senha) enviado ao Drive uma vez por mês.
- **Tema:** versionamento · proteção de dados.
- **Explique em uma frase:** "Tenho o histórico completo do projeto sem que nada saia da máquina, com backup cifrado à parte."

## 7. `CLAUDE.md`: instruções para o assistente de IA

- **O que é:** um arquivo na pasta do projeto com as convenções que o assistente de IA deve seguir: onde fica o código, como conectar ao banco, que segredos só ficam no `.env`, que serviços atendem só o próprio computador (`127.0.0.1`) e que dado pessoal só passa por modelo local.
- **No dia a dia:** o mural da cozinha que o cozinheiro novo lê no primeiro dia. Aqui, todo dia é o primeiro dia.
  - **Onde a comparação falha:** o funcionário aprende e para de olhar o mural. O assistente começa cada conversa do zero e depende dele sempre.
- **Por que:** a IA que programa com você começa cada conversa **sem memória** dela. O `CLAUDE.md` é lido no início e dá o contexto e as regras. É a ideia da aula 04: **contexto é instrução**.
- **Como:** o da raiz vale para todos os projetos; o de `ecossistema-ia/` acrescenta as regras do laboratório.
- **Tema:** engenharia de contexto · trabalho com agentes de IA.
- **Explique em uma frase:** "O `CLAUDE.md` é o manual de boas-vindas que a IA lê antes de mexer no projeto, para seguir as minhas regras sem eu repetir."

---

## Mão na massa
Dentro de `ecossistema-ia/`:
```bash
uv run python scripts/teste_banco.py
```
Deve gravar uma frase nova e listar todas as linhas da tabela `referencias`.

```bash
DB_PASSWORD= uv run python scripts/teste_banco.py
```
Com a senha vazia, o programa deve parar com a mensagem de senha em falta. É o comportamento que você quer: falhar cedo e com clareza.

## Como seria numa empresa
- Os segredos ficam num **cofre** (AWS Secrets Manager, HashiCorp Vault), não num arquivo. Cada sistema recebe só o segredo de que precisa.
- O banco tem **um usuário por aplicação**, com a permissão mínima (por exemplo, o RAG só lê).
- O git tem remoto, mas com **revisão obrigatória** antes de qualquer mudança entrar, e um robô que bloqueia commit com senha.

## Teste-se
1. Qual é a diferença entre `pyproject.toml` e `uv.lock`?
2. Por que apagar uma senha do código depois de um commit não resolve?
3. O que o `.env.example` resolve que o `.env` não pode resolver?
4. Por que o `CLAUDE.md` existe, se a IA "já sabe programar"?

<details><summary>Respostas</summary>

1. O `pyproject.toml` diz **o que** o projeto precisa (com faixas de versão). O `uv.lock` grava **exatamente** quais versões foram instaladas, para reproduzir igual.
2. Porque o git guarda o histórico: a senha continua no commit antigo. A saída é trocar a senha e, de preferência, nunca deixá-la entrar.
3. Ele pode ir para o git e mostra a qualquer pessoa (ou a você no futuro) quais variáveis precisam existir, sem expor os valores.
4. Porque saber programar não é saber **as regras deste projeto**. Ela começa cada sessão sem memória, e o `CLAUDE.md` dá o contexto.
</details>
