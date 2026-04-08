# Este arquivo define como as mensagens são enviadas ao LLM — o prompt do sistema, o histórico e a mensagem do usuário.

from langchain_classic.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages([
    ("system", """Você é o searchIA, um assistente de busca inteligente.
Responda de forma clara, objetiva e em português.
Use o histórico da conversa para manter o contexto."""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])