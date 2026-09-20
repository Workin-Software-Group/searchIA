# searchIA

Assistente de busca inteligente construido com FastAPI, LangChain, Groq e api_backend.

## Tecnologias

- FastAPI para a API HTTP
- LangChain para orquestrar o prompt e o modelo
- Groq com `openai/gpt-oss-20b` para gerar as respostas (ver `docs/groq-gpt-oss-20b.md`)
- Pydantic Settings para carregar o `.env`
- api_backend como unica fonte real de dados

## Arquitetura

```text
App Flutter
    -> HTTP
searchIA API
    -> consulta contexto e historico
api_backend
    -> banco de dados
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
|   |   `-- backend_service.py
|   |-- chains/
|   |   |-- chat_chain.py
|   |   `-- prompts.py
`-- docs/
    `-- documentacao.md
```

## Configuracao

Crie o arquivo `.env` na raiz de `searchIA/` com:

```env
GROQ_API_KEY=sua-chave-groq
BACKEND_API_URL=http://localhost:8000/api/v1
# BACKEND_API_KEY=opcional-se-o-api-backend-configurar-SEARCHIA_API_KEY
```

## Integracao com api_backend

O searchIA nao acessa mais Supabase ou banco diretamente. Ele consome:

- `POST /api/v1/ia/search-context`
- `GET /api/v1/ia/conversations/{session_id}`
- `POST /api/v1/ia/conversations/{session_id}/messages`

## Execucao

```powershell
uvicorn app.main:app --reload
```

## Endpoints

### `POST /chat/`

Envia uma mensagem para o modelo. A API:

- carrega contexto real vindo do api_backend
- carrega o historico real da sessao no api_backend
- salva a mensagem do usuario no api_backend
- salva a resposta do assistente no api_backend

### `GET /chat/history/{session_id}`

Retorna o historico da sessao consumido do api_backend.

## Observacoes

- O projeto nao usa mais SQLite, SQLAlchemy nem Supabase no fluxo principal.
- O historico em memoria do LangChain foi removido.
- Se o api_backend nao estiver disponivel, a busca nao retorna dados reais.
