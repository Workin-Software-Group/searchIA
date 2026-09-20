from langchain_groq import ChatGroq
from app.chains.prompts import prompt
from app.config import settings

def create_chain():
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=settings.groq_api_key,
        temperature=0.7
    )

    return prompt | llm
