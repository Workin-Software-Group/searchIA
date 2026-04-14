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


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.split())


def _extract_filters(message: str) -> dict[str, Any]:
    normalized = _normalize_whitespace(message.lower())

    rating_match = re.search(r"(\d(?:[.,]\d)?)\s*(?:estrelas?|star|de nota)", normalized)
    category = next((item for item in KNOWN_CATEGORIES if item in normalized), None)

    name_match = re.search(
        r"(?:prestador(?:a)?|profissional|fornecedor)(?: chamado| chamada| com nome)?\s+([a-z]+(?:\s+[a-z]+){0,2})",
        normalized,
        re.IGNORECASE,
    )

    return {
        "nome": name_match.group(1).strip() if name_match else None,
        "categoria": category,
        "avaliacao_minima": float(rating_match.group(1).replace(",", ".")) if rating_match else None,
    }


def _safe_execute(query) -> list[dict[str, Any]]:
    try:
        response = query.execute()
    except Exception:
        return []
    return response.data or []


def fetch_categories() -> list[dict[str, Any]]:
    client = get_supabase_client()
    if client is None:
        return []

    query = client.table("categorias").select("*").order("nome")
    return _safe_execute(query)


def fetch_services_by_category(category: str | None = None) -> list[dict[str, Any]]:
    client = get_supabase_client()
    if client is None:
        return []

    query = client.table("servicos").select("*")
    if category:
        query = query.eq("categoria", category)

    query = query.limit(10)
    return _safe_execute(query)


def fetch_prestadores(
    nome: str | None = None,
    categoria: str | None = None,
    avaliacao_minima: float | None = None,
) -> list[dict[str, Any]]:
    client = get_supabase_client()
    if client is None:
        return []

    query = client.table("prestadores").select("*")

    if nome:
        query = query.ilike("nome", f"%{nome}%")
    if categoria:
        query = query.eq("categoria", categoria)
    if avaliacao_minima is not None:
        query = query.gte("avaliacao", avaliacao_minima)

    query = query.limit(10)
    return _safe_execute(query)


def build_search_context(message: str) -> str:
    filters = _extract_filters(message)
    prestadores = fetch_prestadores(
        nome=filters["nome"],
        categoria=filters["categoria"],
        avaliacao_minima=filters["avaliacao_minima"],
    )
    categorias = fetch_categories()
    servicos = fetch_services_by_category(filters["categoria"])

    if not any([prestadores, categorias, servicos]):
        return (
            "Nenhum dado do Supabase foi encontrado para esta consulta, ou a conexao "
            "com o Supabase ainda nao foi configurada."
        )

    lines = ["Resumo de dados reais do Supabase:"]

    if filters["nome"] or filters["categoria"] or filters["avaliacao_minima"] is not None:
        lines.append(
            "Filtros aplicados: "
            f"nome={filters['nome'] or 'nenhum'}, "
            f"categoria={filters['categoria'] or 'nenhuma'}, "
            f"avaliacao_minima={filters['avaliacao_minima'] if filters['avaliacao_minima'] is not None else 'nenhuma'}."
        )

    if categorias:
        nomes_categorias = ", ".join(
            str(item.get("nome", item.get("categoria", "sem nome"))) for item in categorias[:10]
        )
        lines.append(f"Categorias disponiveis: {nomes_categorias}.")

    if servicos:
        resumo_servicos = "; ".join(
            f"{item.get('nome', 'Servico sem nome')} ({item.get('categoria', 'sem categoria')})"
            for item in servicos[:5]
        )
        lines.append(f"Servicos relacionados: {resumo_servicos}.")

    if prestadores:
        resumo_prestadores = "; ".join(
            f"{item.get('nome', 'Prestador sem nome')} - categoria {item.get('categoria', 'nao informada')} - avaliacao {item.get('avaliacao', 'n/a')}"
            for item in prestadores[:5]
        )
        lines.append(f"Prestadores encontrados: {resumo_prestadores}.")

    return "\n".join(lines)
