# A ponte entre a API e o LangChain. Guarda cada mensagem no banco e mantém a chain em memória por sessão.
from app.chains.chat_chain import create_chain
from app.models.conversation import Conversation
from sqlalchemy.orm import Session

chains = {}

def get_chain(session_id: str):
    if session_id not in chains:
        chains[session_id] = create_chain(session_id)
    return chains[session_id]

def chat(message: str, session_id: str, db: Session) -> str:
    chain = get_chain(session_id)

    db.add(Conversation(session_id=session_id, role="user", content=message))
    db.commit()

    response = chain.predict(input=message)

    db.add(Conversation(session_id=session_id, role="assistant", content=response))
    db.commit()

    return response

def get_history(session_id: str, db: Session):
    return db.query(Conversation)\
             .filter(Conversation.session_id == session_id)\
             .order_by(Conversation.created_at)\
             .all()