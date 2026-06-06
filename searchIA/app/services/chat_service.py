from app.chains.chat_chain import create_chain
from langchain_core.messages import AIMessage, HumanMessage

from app.services.backend_service import (
    build_search_context,
    fetch_conversation_history,
    fetch_search_context,
    insert_conversation_message,
)

chain = create_chain()


def _build_langchain_history(session_id: str) -> list[HumanMessage | AIMessage]:
    history = []

    for item in fetch_conversation_history(session_id):
        role = item.get("role")
        content = item.get("content")
        if not content:
            continue

        if role == "assistant":
            history.append(AIMessage(content=content))
        else:
            history.append(HumanMessage(content=content))

    return history


def chat(message: str, session_id: str) -> str:
    history = _build_langchain_history(session_id)
    insert_conversation_message(session_id=session_id, role="user", content=message)

    backend_context = build_search_context(message)

    response = chain.invoke(
        {
            "input": message,
            "history": history,
            "backend_context": backend_context,
        }
    )

    content = response.content

    insert_conversation_message(session_id=session_id, role="assistant", content=content)

    return content


def search_providers(message: str, session_id: str) -> dict:
    history = _build_langchain_history(session_id)
    insert_conversation_message(session_id=session_id, role="user", content=message)

    search_context = fetch_search_context(message)
    backend_context = search_context.get("context") or (
        "Nao foi possivel consultar dados reais no api_backend agora. "
        "Use essa limitacao com transparencia na resposta."
    )
    providers = search_context.get("providers") or []

    response = chain.invoke(
        {
            "input": (
                f'O contratante pesquisou: "{message}". '
                "Analise os prestadores reais do contexto e explique de forma curta "
                "quais combinam melhor com a necessidade dele."
            ),
            "history": history,
            "backend_context": backend_context,
        }
    )

    content = response.content
    insert_conversation_message(session_id=session_id, role="assistant", content=content)

    return {
        "response": content,
        "session_id": session_id,
        "providers": providers if isinstance(providers, list) else [],
    }


def get_history(session_id: str):
    return fetch_conversation_history(session_id)
