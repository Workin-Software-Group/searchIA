# searchIA

Assistente de busca inteligente construido com FastAPI, LangChain, Groq e Supabase.

## Tecnologias

- FastAPI para a API HTTP
- LangChain para orquestrar o prompt e o modelo
- Groq com Llama 3.1 8B Instant para gerar as respostas
- Pydantic Settings para carregar o `.env`
- Supabase como unica fonte real de dados

## Arquitetura

```text
App Flutter
    -> HTTP
searchIA API
    -> consulta prestadores e historico
Supabase
    -> contexto para o LLM
Groq API
```

## Estrutura

```text
searchIA/
|-- .env
|-- requirements.txt
|-- app/
|   |-- main.py
|   |-- config.py
|   |-- routers/
|   |   `-- chat.py
|   |-- schemas/
|   |   `-- chat.py
|   |-- services/
|   |   |-- chat_service.py
|   |   `-- supabase_service.py
|   |-- chains/
|   |   |-- chat_chain.py
|   |   `-- prompts.py
|   `-- database/
|       `-- supabase_client.py
`-- docs/
    `-- documentacao.md
```

## Configuracao

Crie o arquivo `.env` na raiz de `searchIA/` com:

```env
GROQ_API_KEY=sua-chave-groq
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua-chave-supabase
```

## Tabelas esperadas no Supabase

### `prestadores`

Campos usados pela busca:

- `nome`
- `categoria`
- `avaliacao`

Campos opcionais exibidos no contexto:

- `cidade`
- `estado`
- `telefone`
- `descricao`
- `servico`

### `conversations`

Campos usados pelo chat:

- `session_id`
- `role`
- `content`
- `created_at`

## Execucao

```powershell
uvicorn app.main:app --reload
```

## Endpoints

### `POST /chat/`

Envia uma mensagem para o modelo. A API:

- busca prestadores reais direto no Supabase
- carrega o historico real da sessao no Supabase
- salva a mensagem do usuario no Supabase
- salva a resposta do assistente no Supabase

### `GET /chat/history/{session_id}`

Retorna o historico da sessao direto da tabela `conversations` do Supabase.

## Observacoes

- O projeto nao usa mais SQLite nem SQLAlchemy no fluxo principal.
- O historico em memoria do LangChain foi removido.
- Se o Supabase nao estiver configurado ou as tabelas nao existirem, a busca nao retorna dados reais.
