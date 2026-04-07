from fastapi import FastAPI
from app.database.session import engine
from app.models import conversation

conversation.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="searchIA",
    description="Assistente de busca inteligente com LangChain",
    version="0.1.0"
)

@app.get("/")
def root():
    return {"message": "searchIA está rodando!"}