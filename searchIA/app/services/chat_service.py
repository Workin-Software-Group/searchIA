from app.chains.chat_chain import create_chain
from langchain_core.messages import AIMessage, HumanMessage

from app.services.supabase_service import (
    build_search_context,
    fetch_conversation_history,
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

    supabase_context = build_search_context(message)

    response = chain.invoke(
        {
            "input": message,
            "history": history,
            "supabase_context": supabase_context,
        }
    )

    content = response.content

    insert_conversation_message(session_id=session_id, role="assistant", content=content)

    return content


def get_history(session_id: str):
    return fetch_conversation_history(session_id)
