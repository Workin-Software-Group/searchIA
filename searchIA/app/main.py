from fastapi import FastAPI
from app.routers import chat, search
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="searchIA",
    description="Assistente de busca inteligente com LangChain",
    version="0.1.0"
)

# O que isso faz
# libera chamadas do frontend para o backend
# evita bloqueio do navegador por política de origem cruzada
# ajuda especialmente no Dio com Flutter Web
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(search.router)

@app.get("/")
def root():
    return {"message": "searchIA está rodando!"}
