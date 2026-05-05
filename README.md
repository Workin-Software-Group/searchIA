# searchIA

O **searchIA** é um assistente de busca inteligente desenvolvido com **FastAPI**, **LangChain** e **Groq**, criado para consumir dados reais do backend da aplicação e transformar essas informações em respostas naturais, claras e contextualizadas.

Neste projeto, o `searchIA` não acessa o banco de dados diretamente. Toda a comunicação com dados reais, como prestadores, serviços e histórico de conversa, é feita por meio do **api_backend**, que centraliza a regra de negócio e a conexão com o banco. Assim, o `searchIA` atua como uma camada especializada em IA, responsável por interpretar a pergunta do usuário, buscar contexto no backend e gerar uma resposta útil com apoio do modelo de linguagem.

## Principais Recursos

- API HTTP construída com **FastAPI**
- Integração com **LangChain** para orquestração do prompt e histórico da conversa
- Uso do **Groq** com modelo LLM para geração das respostas
- Consumo do **api_backend** como fonte oficial de dados
- Histórico de conversa persistido pelo backend
- Busca contextual de prestadores e serviços
- Arquitetura separada entre IA, backend e banco de dados

## Arquitetura

```text
App Flutter
    -> searchIA API
        -> api_backend
            -> Banco de Dados
        -> Groq / LLM
Fluxo
O usuário envia uma mensagem pelo app.
O searchIA recebe a pergunta.
O searchIA consulta o api_backend para obter dados reais e histórico.
O contexto retornado pelo backend é enviado ao modelo de IA.
A IA gera uma resposta em linguagem natural.
O histórico da conversa é salvo pelo api_backend.
Tecnologias
FastAPI: criação da API do assistente
LangChain: montagem do prompt e uso do histórico
Groq: execução do modelo de linguagem
Pydantic Settings: configuração via variáveis de ambiente
api_backend: fonte oficial de dados e persistência
