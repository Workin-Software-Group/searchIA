# searchIA

Assistente de busca inteligente construído com **FastAPI** + **LangChain**.

## Tecnologias

- **FastAPI** — framework web para a camada de API
- **LangChain** — orquestração de LLMs e memória de conversa
- **Pydantic** — validação de dados e configuração
- **SQLAlchemy** — ORM para persistência do histórico
- **OpenAI / Anthropic** — modelo de linguagem (LLM)

## Arquitetura

```
searchIA/
├── .env                    # variáveis de ambiente (chaves de API, banco etc.)
├── requirements.txt        # dependências do projeto
└── app/
    ├── main.py             # inicializa o FastAPI e registra os routers
    ├── config.py           # lê o .env com Pydantic Settings
    ├── routers/
    │   └── chat.py         # rotas: POST /chat, GET /history
    ├── schemas/
    │   └── chat.py         # modelos Pydantic: ChatInput, ChatResponse
    ├── services/
    │   └── chat_service.py # ponte entre a API e o LangChain
    ├── chains/
    │   ├── chat_chain.py   # chain, memory e configuração do LLM
    │   └── prompts.py      # templates de prompt
    ├── models/
    │   └── conversation.py # modelo SQLAlchemy para histórico
    └── database/
        └── session.py      # conexão e sessão com o banco de dados
```

## Fluxo de uma requisição

```
Cliente → FastAPI (router) → Service → LangChain (chain + memory) → LLM
                                    ↓
                              Banco de dados (histórico)
```

## Como rodar (próximos passos)

### 1. Criar e ativar o ambiente virtual

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux / Mac
```

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar o `.env`

```env
OPENAI_API_KEY=sua-chave-aqui
DATABASE_URL=sqlite:///./searchIA.db
```

### 4. Rodar o servidor

```bash
uvicorn app.main:app --reload
```

A API estará disponível em `http://localhost:8000`.  
Documentação automática em `http://localhost:8000/docs`.

## Status do projeto

- [x] Estrutura de pastas criada
- [ ] Dependências instaladas
- [ ] Configuração do ambiente (`.env`)
- [ ] Rotas da API implementadas
- [ ] LangChain integrado
- [ ] Banco de dados configurado
- [ ] Testes
