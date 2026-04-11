# searchIA

Assistente de busca inteligente construído com **FastAPI** + **LangChain** + **Groq (Llama 3)**.

---

## Tecnologias

- **FastAPI** — framework web para a camada de API
- **LangChain** — orquestração de LLMs e memória de conversa
- **Groq + Llama 3.1 8B** — modelo de linguagem gratuito e rápido
- **Pydantic Settings** — validação de dados e leitura do `.env`
- **SQLAlchemy** — ORM para persistência do histórico
- **SQLite** — banco de dados local (histórico de conversas)

---

## Arquitetura

```
App Flutter (campo de busca)
        ↓ HTTP
searchIA API (FastAPI + LangChain)
        ↓
Groq API (Llama 3.1 8B Instant)
        ↓
SQLite (histórico de conversa)
```

---

## Estrutura de pastas

```
searchIA/
├── .env                        # variáveis de ambiente (não versionar!)
├── requirements.txt            # dependências Python
└── app/
    ├── main.py                 # inicializa o FastAPI e registra routers
    ├── config.py               # lê o .env com Pydantic Settings
    ├── routers/
    │   └── chat.py             # rotas POST /chat e GET /history
    ├── schemas/
    │   └── chat.py             # modelos Pydantic de entrada e saída
    ├── services/
    │   └── chat_service.py     # ponte entre API e LangChain
    ├── chains/
    │   ├── chat_chain.py       # chain, memória e LLM
    │   └── prompts.py          # templates de prompt
    ├── models/
    │   └── conversation.py     # modelo SQLAlchemy (tabela conversations)
    └── database/
        └── session.py          # conexão e sessão com o banco
```

---

## Pré-requisitos

- Python 3.10+
- Conta gratuita no [Groq](https://console.groq.com) para obter a chave de API

---

## Instalação

### 1. Clone o projeto e entre na pasta

```powershell
cd searchIA
```

### 2. Crie e ative o ambiente virtual

```powershell
python -m venv venv
venv\Scripts\Activate.ps1   # Windows
source venv/bin/activate     # Linux / Mac
```

### 3. Instale as dependências

```powershell
pip install -r requirements.txt
```

### 4. Configure o `.env`

Crie o arquivo `.env` na raiz do projeto:

```env
GROQ_API_KEY=sua-chave-aqui
DATABASE_URL=sqlite:///./searchIA.db
```

> Obtenha sua chave gratuita em [console.groq.com](https://console.groq.com) → API Keys → Create API Key

---

## Como rodar

### Rodar localmente

```powershell
uvicorn app.main:app --reload
```

### Rodar acessível na rede local (para Flutter)

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

A API estará disponível em:

| Endereço     | URL                          |
| ------------ | ---------------------------- |
| Local        | `http://localhost:8000`      |
| Rede local   | `http://SEU_IP:8000`         |
| Documentação | `http://localhost:8000/docs` |

> Para descobrir seu IP rode `ipconfig` no terminal e procure **Endereço IPv4**

---

## Endpoints

### `POST /chat/`

Envia uma mensagem para a IA e recebe uma resposta.

**Body:**

```json
{
  "message": "Preciso de um eletricista",
  "session_id": "usuario_123"
}
```

**Resposta:**

```json
{
  "response": "Com base nos prestadores disponíveis, recomendo...",
  "session_id": "usuario_123"
}
```

### `GET /chat/history/{session_id}`

Retorna o histórico de mensagens de uma sessão.

**Resposta:**

```json
[
  {
    "role": "user",
    "content": "Preciso de um eletricista",
    "created_at": "2025-04-11T22:30:00"
  },
  {
    "role": "assistant",
    "content": "Com base nos prestadores...",
    "created_at": "2025-04-11T22:30:02"
  }
]
```

---

## Limites do plano gratuito (Groq)

| Modelo               | Requisições/min | Requisições/dia | Tokens/min |
| -------------------- | --------------- | --------------- | ---------- |
| llama-3.1-8b-instant | 30              | 14.400          | 131.072    |

Monitore o uso em [console.groq.com](https://console.groq.com) → Métricas.

Se o limite for atingido, a API retorna erro `429` e volta a funcionar automaticamente após o período de reset (1 minuto ou meia-noite UTC).

---

## Integração com Flutter

Adicione o pacote `dio` no `pubspec.yaml`:

```yaml
dependencies:
  dio: ^5.4.0
```

Crie o serviço `lib/services/ai_service.dart`:

```dart
import 'package:dio/dio.dart';

class AiService {
  final Dio _dio = Dio();
  final String _baseUrl = 'http://SEU_IP:8000';

  Future<String> search(String message, {String sessionId = 'default'}) async {
    try {
      final response = await _dio.post(
        '$_baseUrl/chat/',
        data: {
          'message': message,
          'session_id': sessionId,
        },
      );
      return response.data['response'] ?? 'Sem resposta';
    } catch (e) {
      return 'Erro ao conectar com a IA: $e';
    }
  }
}
```

> Substitua `SEU_IP` pelo IP da sua máquina obtido com `ipconfig`

---

## Próximos passos

- [ ] Conectar Supabase no lugar do SQLite
- [ ] LangChain buscar dados reais das tabelas do Supabase
- [ ] Deploy da API no Railway ou Render
- [ ] Flutter apontando para URL de produção
- [ ] Autenticação de usuários
- [ ] Testes automatizados
