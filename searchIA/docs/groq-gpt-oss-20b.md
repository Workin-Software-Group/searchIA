# Modelo Groq: `openai/gpt-oss-20b`

Modelo usado pelo **searchIA** para busca de prestadores, chat e geração de rascunhos de solicitação.

Substitui o `llama-3.1-8b-instant`, descontinuado pela Groq em **16/08/2026**.

## Resumo

| Item | Valor |
|------|-------|
| **Model ID** | `openai/gpt-oss-20b` |
| **Provedor** | Groq (plano Free) |
| **Custo no Free** | R$ 0 — sem cobrança por token |
| **Uso atual do Workin** | Teste interno, baixo volume |
| **Chave de API** | A mesma `GROQ_API_KEY` do `.env` — não precisa criar chave nova |

## Limites do plano Free (Groq)

Limites por **organização** (conta Groq), não por usuário do app.

| Métrica | Limite | Significado prático |
|---------|--------|---------------------|
| **RPM** | 30 | Até 30 buscas por minuto |
| **RPD** | 1.000 | Até 1.000 buscas por dia |
| **TPM** | 8.000 | Até 8.000 tokens processados por minuto |
| **TPD** | 200.000 | Até 200.000 tokens por dia |

Fonte: [Groq Rate Limits](https://console.groq.com/docs/rate-limits)

## Estimativa de tokens por busca

Cada `POST /search/providers` envia contexto do backend + mensagem do usuário e recebe texto + sugestões.

| Cenário | Tokens aproximados por busca |
|---------|------------------------------|
| Mensagem curta ("eletricista") | 800 – 1.500 |
| Mensagem detalhada | 1.500 – 3.000 |
| Com histórico de sessão | 2.000 – 4.000 |

O GPT-OSS 20B é maior que o Llama 8B antigo, então tende a consumir um pouco mais de tokens por resposta.

## Uso diário no cenário atual (teste interno)

Com poucas ou nenhuma busca em alguns dias, o consumo fica muito abaixo dos limites.

| Buscas/dia | Tokens estimados (média 2.000/busca) | % do limite diário (200k tokens) |
|------------|--------------------------------------|----------------------------------|
| 5 | ~10.000 | 5% |
| 20 | ~40.000 | 20% |
| 50 | ~100.000 | 50% |
| 100 | ~200.000 | 100% (limite de tokens) |

Para o estágio atual (validação interna, sem produção), o plano Free é suficiente.

## Quando o limite estoura

A Groq retorna **HTTP 429** (`Too Many Requests`). O searchIA repassa como erro 500 e o app mostra mensagem genérica de falha na IA.

Headers úteis na resposta (quando disponíveis):

- `x-ratelimit-remaining-requests` — requisições restantes no dia
- `x-ratelimit-remaining-tokens` — tokens restantes no minuto
- `retry-after` — segundos para tentar de novo

## Plano Developer (pago) — só se precisar no futuro

Se migrar para o plano pago, há cobrança por uso:

| Tipo | Preço |
|------|-------|
| Input | US$ 0,075 / 1M tokens |
| Output | US$ 0,30 / 1M tokens |

Com o volume de teste atual, o custo seria centavos de dólar por mês. Não é necessário para validação interna.

## Configuração no searchIA

Modelo definido em `app/chains/chat_chain.py`:

```python
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=settings.groq_api_key,
    temperature=0.7,
)
```

Variável no `.env`:

```env
GROQ_API_KEY=gsk_...   # mesma chave — funciona com qualquer modelo da conta
```

Após alterar o modelo, recriar o container:

```powershell
cd C:\TCC\seachIA\searchIA
docker compose up -d --build
```

## Precisa criar chave nova?

**Não.** A `GROQ_API_KEY` é da conta/organização Groq e vale para todos os modelos disponíveis no seu plano. Basta trocar o `model` no código e reiniciar o serviço.

Só crie nova chave se:

- a atual foi revogada ou vazou;
- quiser separar ambientes (ex.: dev vs produção futura).

## Referências

- [GPT-OSS 20B — Groq Docs](https://console.groq.com/docs/model/openai/gpt-oss-20b)
- [Model Deprecations](https://console.groq.com/docs/deprecations)
- [Rate Limits](https://console.groq.com/docs/rate-limits)
