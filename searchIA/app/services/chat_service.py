from app.chains.chat_chain import create_chain
import json
import re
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


def search_providers(
    message: str,
    session_id: str,
    estado: str | None = None,
    cidade: str | None = None,
) -> dict:
    history = _build_langchain_history(session_id)
    insert_conversation_message(session_id=session_id, role="user", content=message)

    search_context = fetch_search_context(message, estado=estado, cidade=cidade)
    backend_context = search_context.get("context") or (
        "Nao foi possivel consultar dados reais no api_backend agora. "
        "Use essa limitacao com transparencia na resposta."
    )
    providers = search_context.get("providers") or []

    response = chain.invoke(
        {
            "input": (
                f'O contratante pesquisou: "{message}". '
                "Analise os prestadores reais do contexto. Comece com um resumo de "
                "uma frase e depois apresente ate tres recomendacoes, uma por linha, "
                "no formato '- Nome — motivo pela bio, cidade e certificado'. "
                "O motivo deve citar a cidade de atuacao e se ha certificado aprovado "
                "para o servico. Se nao houver certificado, diga isso. Use somente a "
                "bio, os servicos e os certificados do contexto. Se nao houver "
                "prestador compativel, diga isso e nao invente nomes. Linguagem "
                "simples, objetiva e sem tabelas."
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


def generate_request_draft(message: str, categories: list[str]) -> dict:
    category_text = ", ".join(categories) if categories else "nao informado"
    response = chain.invoke(
        {
            "input": (
                "Crie um rascunho de solicitacao de servico para marketplace. "
                f"Pedido do cliente: {message!r}. "
                f"Categorias disponiveis: {category_text}. "
                "Responda somente com JSON valido, sem markdown, no formato: "
                '{"title":"...","description":"...","urgency":"BAIXA|MEDIA|ALTA","category_hint":"..."}'
            ),
            "history": [],
            "backend_context": (
                "Voce ajuda clientes a transformar uma necessidade informal em "
                "titulo curto, descricao clara e urgencia para contratar prestadores."
            ),
        }
    )

    return _parse_request_draft(response.content, message, categories)


def _parse_request_draft(content: str, message: str, categories: list[str]) -> dict:
    raw = (content or "").strip()
    match = re.search(r"\{.*\}", raw, flags=re.S)
    if match:
        raw = match.group(0)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = {}

    title = str(data.get("title") or "").strip()
    description = str(data.get("description") or "").strip()
    urgency = str(data.get("urgency") or "MEDIA").strip().upper()
    category_hint = data.get("category_hint")

    if urgency not in {"BAIXA", "MEDIA", "ALTA"}:
        urgency = "MEDIA"
    if not title:
        title = _fallback_title(message)
    if not description:
        description = _fallback_description(message)
    if not category_hint and categories:
        category_hint = categories[0]

    return {
        "title": title[:80],
        "description": description[:500],
        "urgency": urgency,
        "category_hint": str(category_hint).strip() if category_hint else None,
    }


def _fallback_title(message: str) -> str:
    first = re.split(r"[.!?;]", message.strip())[0].strip()
    words = [word for word in first.split() if word][:7]
    title = " ".join(words) or "Solicitacao de servico"
    return title[:1].upper() + title[1:]


def _fallback_description(message: str) -> str:
    normalized = " ".join(message.strip().split())
    if len(normalized) >= 80:
        return normalized
    return (
        f"{normalized}. Favor avaliar o local, informar materiais necessarios "
        "e combinar o melhor horario para execucao."
    )


def get_history(session_id: str):
    return fetch_conversation_history(session_id)
