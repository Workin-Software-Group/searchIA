from sqlalchemy.orm import Session

from app.chains.chat_chain import create_chain
from app.models.conversation import Conversation
from app.services.supabase_service import build_search_context

chain = create_chain()


def chat(message: str, session_id: str, db: Session) -> str:
    db.add(Conversation(session_id=session_id, role="user", content=message))
    db.commit()

    supabase_context = build_search_context(message)

    response = chain.invoke(
        {
            "input": message,
            "supabase_context": supabase_context,
        },
        config={"configurable": {"session_id": session_id}},
    )

    content = response.content

    db.add(Conversation(session_id=session_id, role="assistant", content=content))
    db.commit()

    return content


def get_history(session_id: str, db: Session):
    return (
        db.query(Conversation)
        .filter(Conversation.session_id == session_id)
        .order_by(Conversation.created_at)
        .all()
    )
