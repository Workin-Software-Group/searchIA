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
    -> api_backend (rotas /api/v1/assistant/*)
    -> searchIA API (porta 8001)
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
|   |   |-- chat.py
|   |   `-- search.py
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

Copie `.env.example` para `.env` na raiz de `searchIA/`:

```env
GROQ_API_KEY=sua-chave-groq
BACKEND_API_URL=http://localhost:8000/api/v1
BACKEND_API_KEY=mesma-chave-do-SEARCHIA_API_KEY-no-api-backend
```

Quando `BACKEND_API_KEY` e `SEARCHIA_API_KEY` (api_backend) estao configurados com o mesmo valor, o header `X-SearchIA-Key` protege as rotas `/api/v1/ia/*`.

## Integracao com api_backend

O searchIA nao acessa banco diretamente. Ele consome:

- `POST /api/v1/ia/search-context`
- `GET /api/v1/ia/conversations/{session_id}`
- `POST /api/v1/ia/conversations/{session_id}/messages`

## Execucao

```powershell
# Local
uvicorn app.main:app --reload --port 8000

# Docker (expoe 8001 no host)
docker compose up
```

## Endpoints

Base URL: `http://localhost:8001` (sem prefixo `/api/v1`).

### `POST /chat/`

Envia uma mensagem para o modelo. A API:

- carrega contexto real vindo do api_backend
- carrega o historico real da sessao no api_backend
- salva a mensagem do usuario no api_backend
- salva a resposta do assistente no api_backend

**Request:** `{ "message": "string", "session_id": "string" }`

**Response:** `{ "response": "string", "session_id": "string" }`

### `POST /search/providers`

Busca prestadores reais no api_backend e pede ao LLM que explique quais se encaixam melhor na necessidade do usuario.

**Request:** `{ "message": "string", "session_id": "string" }`

**Response:** `{ "response": "string", "session_id": "string", "providers": [...] }`

Usado pelo app mobile na Home e na tela de Busca.

### `POST /chat/request-drafts`

Gera rascunho estruturado de solicitacao de servico.

**Request:** `{ "message": "string", "categories": ["string", ...] }`

**Response:** `{ "title": "string", "description": "string", "urgency": "BAIXA|MEDIA|ALTA", "category_hint": "string|null" }`

Nao persiste historico de conversa.

### `GET /chat/history/{session_id}`

Retorna o historico da sessao consumido do api_backend (maximo 30 mensagens).

## Observacoes

- Modelo: Groq `openai/gpt-oss-20b` (temperature 0.7).
- Se o api_backend nao estiver disponivel, a busca nao retorna dados reais de prestadores.
- O api_backend configura `SEARCHIA_BASE_URL` apontando para esta API. O app mobile nao acessa o searchIA diretamente.
