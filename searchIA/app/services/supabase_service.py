from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from app.database.supabase_client import get_supabase_client

KNOWN_CATEGORIES = [
    "eletricista",
    "encanador",
    "diarista",
    "pintor",
    "jardineiro",
    "faxineira",
    "mecanico",
    "pedreiro",
    "montador",
    "tecnico",
]

STOPWORDS = {
    "a",
    "as",
    "com",
    "da",
    "de",
    "do",
    "e",
    "em",
    "mais",
    "na",
    "no",
    "nota",
    "o",
    "os",
    "para",
    "por",
    "prestador",
    "prestadora",
    "prestadores",
    "preciso",
    "procurando",
    "profissional",
    "quero",
    "servico",
    "servicos",
    "star",
    "um",
    "uma",
}

PRESTADORES_SELECT = """
id,
usuario_id,
descricao,
avaliacao,
total_avaliacoes,
usuarios!inner(
    id,
    nome,
    email,
    telefone,
    tipo_usuario,
    enderecos(cidade, estado, cep, latitude, longitude)
),
servicos(
    id,
    titulo,
    descricao,
    preco_base,
    categorias(id, nome)
)
"""


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.split())


def _extract_keywords(message: str) -> list[str]:
    terms = re.findall(r"[a-zà-ú]+", message.lower())
    keywords: list[str] = []

    for term in terms:
        if len(term) < 3 or term in STOPWORDS or term in KNOWN_CATEGORIES:
            continue
        if term not in keywords:
            keywords.append(term)

    return keywords[:3]


def _extract_filters(message: str) -> dict[str, Any]:
    normalized = _normalize_whitespace(message.lower())

    rating_match = re.search(r"(\d(?:[.,]\d)?)\s*(?:estrelas?|star|de nota)", normalized)
    category = next((item for item in KNOWN_CATEGORIES if item in normalized), None)

    name_match = re.search(
        r"(?:prestador(?:a)?|profissional|fornecedor)(?: chamado| chamada| com nome)?\s+([a-zà-ú]+(?:\s+[a-zà-ú]+){0,2})",
        normalized,
        re.IGNORECASE,
    )

    return {
        "nome": name_match.group(1).strip() if name_match else None,
        "categoria": category,
        "avaliacao_minima": float(rating_match.group(1).replace(",", ".")) if rating_match else None,
        "palavras_chave": _extract_keywords(normalized),
    }


def _safe_execute(query) -> list[dict[str, Any]]:
    try:
        response = query.execute()
    except Exception:
        return []
    return response.data or []


def _ensure_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if value is None:
        return []
    return [value]


def _normalize_prestador(item: dict[str, Any]) -> dict[str, Any]:
    usuario = item.get("usuarios") or {}
    enderecos = _ensure_list(usuario.get("enderecos"))
    endereco = enderecos[0] if enderecos else {}
    servicos = _ensure_list(item.get("servicos"))

    categorias = []
    servicos_formatados = []

    for servico in servicos:
        categoria = servico.get("categorias") or {}
        categoria_nome = categoria.get("nome")
        if categoria_nome and categoria_nome not in categorias:
            categorias.append(categoria_nome)

        servicos_formatados.append(
            {
                "id": servico.get("id"),
                "titulo": servico.get("titulo"),
                "descricao": servico.get("descricao"),
                "preco_base": servico.get("preco_base"),
                "categoria": categoria_nome,
            }
        )

    return {
        "id": item.get("id"),
        "usuario_id": item.get("usuario_id"),
        "nome": usuario.get("nome"),
        "email": usuario.get("email"),
        "telefone": usuario.get("telefone"),
        "tipo_usuario": usuario.get("tipo_usuario"),
        "descricao": item.get("descricao"),
        "avaliacao": item.get("avaliacao"),
        "total_avaliacoes": item.get("total_avaliacoes"),
        "cidade": endereco.get("cidade"),
        "estado": endereco.get("estado"),
        "cep": endereco.get("cep"),
        "categorias": categorias,
        "servicos": servicos_formatados,
    }


def _matches_filters(
    prestador: dict[str, Any],
    nome: str | None,
    categoria: str | None,
    avaliacao_minima: float | None,
    palavras_chave: list[str] | None,
) -> bool:
    nome_prestador = (prestador.get("nome") or "").lower()
    descricao = (prestador.get("descricao") or "").lower()
    cidade = (prestador.get("cidade") or "").lower()
    estado = (prestador.get("estado") or "").lower()
    categorias = [str(item).lower() for item in prestador.get("categorias", [])]
    servicos = prestador.get("servicos", [])
    servicos_texto = " ".join(
        " ".join(
            filter(
                None,
                [
                    str(servico.get("titulo") or "").lower(),
                    str(servico.get("descricao") or "").lower(),
                    str(servico.get("categoria") or "").lower(),
                ],
            )
        )
        for servico in servicos
    )

    texto_busca = " ".join(
        filter(None, [nome_prestador, descricao, cidade, estado, " ".join(categorias), servicos_texto])
    )

    if nome and nome.lower() not in nome_prestador:
        return False
    if categoria and categoria.lower() not in " ".join(categorias):
        return False
    if avaliacao_minima is not None:
        avaliacao = prestador.get("avaliacao")
        if avaliacao is None or float(avaliacao) < avaliacao_minima:
            return False
    if palavras_chave and not all(keyword.lower() in texto_busca for keyword in palavras_chave):
        return False

    return True


def insert_conversation_message(session_id: str, role: str, content: str) -> None:
    client = get_supabase_client()
    if client is None:
        return

    payload = {
        "session_id": session_id,
        "role": role,
        "content": content,
        "created_at": datetime.utcnow().isoformat(),
    }
    _safe_execute(client.table("conversations").insert(payload))


def fetch_conversation_history(session_id: str) -> list[dict[str, Any]]:
    client = get_supabase_client()
    if client is None:
        return []

    query = (
        client.table("conversations")
        .select("role, content, created_at")
        .eq("session_id", session_id)
        .order("created_at")
    )
    return _safe_execute(query)


def fetch_prestadores(
    nome: str | None = None,
    categoria: str | None = None,
    avaliacao_minima: float | None = None,
    palavras_chave: list[str] | None = None,
) -> list[dict[str, Any]]:
    client = get_supabase_client()
    if client is None:
        return []

    query = client.table("prestadores").select(PRESTADORES_SELECT).order("avaliacao", desc=True).limit(100)
    data = _safe_execute(query)
    prestadores = [_normalize_prestador(item) for item in data]
    filtrados = [
        item
        for item in prestadores
        if _matches_filters(item, nome, categoria, avaliacao_minima, palavras_chave)
    ]
    return filtrados[:10]


def build_search_context(message: str) -> str:
    filters = _extract_filters(message)
    prestadores = fetch_prestadores(
        nome=filters["nome"],
        categoria=filters["categoria"],
        avaliacao_minima=filters["avaliacao_minima"],
        palavras_chave=filters["palavras_chave"],
    )

    if not prestadores:
        return (
            "Nenhum prestador foi encontrado diretamente no banco para esta consulta, "
            "ou a conexao com o Supabase ainda nao foi configurada."
        )

    lines = ["Resultados reais consultados diretamente no Supabase:"]
    lines.append(
        "Filtros aplicados: "
        f"nome={filters['nome'] or 'nenhum'}, "
        f"categoria={filters['categoria'] or 'nenhuma'}, "
        f"avaliacao_minima={filters['avaliacao_minima'] if filters['avaliacao_minima'] is not None else 'nenhuma'}, "
        f"palavras_chave={', '.join(filters['palavras_chave']) if filters['palavras_chave'] else 'nenhuma'}."
    )

    for index, item in enumerate(prestadores[:5], start=1):
        detalhes = [
            f"nome={item.get('nome', 'Prestador sem nome')}",
            f"categorias={', '.join(item.get('categorias', [])) or 'nao informadas'}",
            f"avaliacao={item.get('avaliacao', 'n/a')}",
        ]

        for field in ("cidade", "estado", "telefone", "descricao"):
            value = item.get(field)
            if value:
                detalhes.append(f"{field}={value}")

        servicos = item.get("servicos", [])
        if servicos:
            resumo_servicos = "; ".join(
                filter(
                    None,
                    [
                        " - ".join(
                            filter(
                                None,
                                [
                                    servico.get("titulo"),
                                    servico.get("categoria"),
                                    f"preco_base={servico['preco_base']}"
                                    if servico.get("preco_base") is not None
                                    else None,
                                ],
                            )
                        )
                        for servico in servicos[:3]
                    ],
                )
            )
            if resumo_servicos:
                detalhes.append(f"servicos={resumo_servicos}")

        lines.append(f"{index}. " + ", ".join(detalhes))

    return "\n".join(lines)
