# Aula 01 · A bancada: a base do código

**Objetivo da aula:** entender as ferramentas que sustentam todo o código do projeto e por que cada uma foi escolhida.

**Contexto:** tudo começou com um pedido simples: "conectar o Python ao PostgreSQL e gravar uma frase". Esse pedido pequeno trouxe junto as decisões que todo projeto de código precisa tomar cedo: como instalar bibliotecas, onde guardar senhas, como organizar as pastas e como versionar.

---

## 1. uv: o gerenciador do projeto Python

- **O que fizemos:** instalamos o `uv` (em `~/.local/bin/uv`) e criamos o projeto com ele. As bibliotecas entram com `uv add psycopg2-binary` e os scripts rodam com `uv run python ...`.
- **Por que:** um projeto Python precisa de três coisas: a versão certa do Python, as bibliotecas certas e **isolamento** de outros projetos. Sem isolamento, atualizar uma biblioteca para um projeto quebra outro. O `uv` faz tudo isso, e é muito rápido.
  - `pyproject.toml` = a **lista do que o projeto precisa** (ex.: Python 3.14 ou mais novo, `psycopg2-binary`, `python-dotenv`).
  - `uv.lock` = a **foto exata** das versões instaladas. Com ele, o projeto se reconstrói igualzinho em outra máquina.
  - `.venv/` = a **caixa isolada** onde as bibliotecas ficam. Não vai para o git, porque o `uv sync` recria a caixa a partir do lock.
- **Tema:** engenharia de software · reprodutibilidade.
- **Explique em uma frase:** "O uv cria uma caixa isolada para o projeto e anota as versões exatas de tudo, então o código roda igual hoje, amanhã e em outra máquina."

## 2. A estrutura de pastas: `src/` e `scripts/`

- **O que fizemos:**
  ```
  ecossistema-ia/
  ├── src/projeto_ai/   ← código reutilizável (config.py, db.py, ollama.py)
  └── scripts/          ← programas que você executa (teste_banco.py, comparar_modelos.py)
  ```
  No `pyproject.toml` entrou um `[build-system]` com `uv_build`, para o pacote `projeto_ai` ser "instalado" na caixa e importável de qualquer script.
- **Por que:** separar **peças** (o que se reaproveita) de **programas** (o que se roda). A conexão com o banco é escrita uma vez, em `db.py`, e todos os scripts usam a mesma. Se algo mudar (outro servidor, outra senha), muda num lugar só.
- **Tema:** arquitetura de software · princípio DRY ("não se repita").
- **Explique em uma frase:** "Código que se repete vira peça em `src/`, e os scripts só montam as peças."

## 3. PostgreSQL e psycopg2: o banco de dados

- **O que fizemos:** o script `scripts/teste_banco.py` conecta no banco `projeto_ai` com o usuário `juan`, cria a tabela `referencias` (id, frase, data), grava uma frase e lista as linhas.
- **Por que:**
  - O **PostgreSQL** é o banco onde o projeto guarda dados de forma organizada e durável.
  - O **psycopg2** é o "tradutor" entre o Python e o PostgreSQL (um *driver*).
  - O teste com uma tabela simples prova que o caminho inteiro funciona (Python → driver → banco → de volta) **antes** de colocar coisas complexas em cima.
  - É o mesmo banco que vai guardar os vetores do RAG na Fase 2, graças ao **pgvector** (aula 02).
- **Tema:** dados · banco relacional.
- **Explique em uma frase:** "Antes de construir em cima, provei com uma tabela de teste que o Python conversa com o banco."

## 4. Segredos fora do código: o arquivo `.env`

- **O que fizemos:** a senha do banco saiu do código e foi para `ecossistema-ia/.env`.
  - O `config.py` lê o `.env` com a biblioteca `python-dotenv`.
  - Se a senha faltar, o programa para com uma mensagem clara, em vez de tentar conectar sem ela.
  - O `.env` está no `.gitignore` e tem permissão `600` (só o seu usuário lê).
  - O `.env.example` mostra **quais** variáveis existem, sem os valores secretos.
- **Por que:**
  - Código é feito para ser **compartilhado** (git, backup, ajuda de IA, colegas). Senha é feita para **não** ser.
  - Uma senha que entra no git fica no histórico **para sempre**, mesmo que você a apague depois.
  - Separar também permite ter configurações diferentes (teste, produção) com o mesmo código.
- **Tema:** segurança · gestão de segredos.
- **Explique em uma frase:** "O código diz *como* conectar; o `.env`, que nunca vai para o git, diz *com qual senha*."

## 5. Um ponto único de conexão: `get_connection()`

- **O que fizemos:** criamos `projeto_ai.db.get_connection()`, e a regra no `CLAUDE.md` é que toda conexão ao banco passe por ela.
- **Por que:** um só lugar sabe como conectar. Fica fácil trocar o banco, adicionar uma regra (ex.: conexão só de leitura) ou achar um problema.
- **Tema:** arquitetura · ponto único de controle (a mesma ideia do gateway da Fase 3, só que menor).
- **Explique em uma frase:** "Todo o código pede a conexão numa única porta, então a regra de acesso fica num lugar só."

## 6. Git local, sem remoto

- **O que fizemos:** o projeto é versionado com git e **não tem remoto** (GitHub etc.), por decisão sua. O backup é um arquivo cifrado enviado ao Drive uma vez por mês.
- **Por que:**
  - O **git** guarda o histórico: dá para ver o que mudou, quando e por quê, e voltar atrás.
  - **Sem remoto**, porque a pasta irmã, o segundo cérebro, tem dados pessoais e financeiros. Não mandar para um serviço de terceiros elimina o risco de vazar por um repositório configurado errado.
  - Cada commit nosso leva **só os arquivos da tarefa**, para o histórico contar uma história limpa.
- **Tema:** versionamento · proteção de dados.
- **Explique em uma frase:** "Tenho o histórico completo do projeto sem que nada saia da máquina, com backup cifrado à parte."

## 7. `CLAUDE.md`: instruções para o assistente de IA

- **O que fizemos:** o `CLAUDE.md` na raiz lista as convenções do projeto: onde fica o código, como conectar ao banco, que segredos só ficam no `.env`, que serviços escutam só em `127.0.0.1` e que dado pessoal só passa por modelo local.
- **Por que:** a IA que programa com você começa cada conversa **sem memória**. O `CLAUDE.md` é lido automaticamente e dá a ela o contexto e as regras. É a mesma ideia da aula 04: **contexto é instrução**.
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
Com a senha vazia, o programa deve parar com a mensagem de senha em falta. Esse é o comportamento que você quer: falhar cedo e com clareza.

## Como seria numa empresa
- Os segredos ficam num **cofre** (AWS Secrets Manager, HashiCorp Vault), não num arquivo. Cada sistema recebe só o segredo de que precisa.
- O banco tem **um usuário por aplicação**, com a permissão mínima (ex.: o RAG só lê).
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
