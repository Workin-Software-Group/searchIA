from __future__ import annotations

import re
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


def fetch_prestadores(
    nome: str | None = None,
    categoria: str | None = None,
    avaliacao_minima: float | None = None,
    palavras_chave: list[str] | None = None,
) -> list[dict[str, Any]]:
    client = get_supabase_client()
    if client is None:
        return []

    query = client.table("prestadores").select("*")

    if nome:
        query = query.ilike("nome", f"%{nome}%")
    elif palavras_chave:
        search_clauses = [f"nome.ilike.%{term}%" for term in palavras_chave]
        if not categoria:
            search_clauses.extend(f"categoria.ilike.%{term}%" for term in palavras_chave)
        query = query.or_(",".join(search_clauses))

    if categoria:
        query = query.ilike("categoria", f"%{categoria}%")
    if avaliacao_minima is not None:
        query = query.gte("avaliacao", avaliacao_minima)

    query = query.order("avaliacao", desc=True).limit(10)
    return _safe_execute(query)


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

    lines = ["Resultados reais consultados diretamente na tabela de prestadores:"]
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
            f"categoria={item.get('categoria', 'nao informada')}",
            f"avaliacao={item.get('avaliacao', 'n/a')}",
        ]

        for field in ("cidade", "estado", "telefone", "descricao", "servico"):
            value = item.get(field)
            if value:
                detalhes.append(f"{field}={value}")

        lines.append(f"{index}. " + ", ".join(detalhes))

    return "\n".join(lines)
