from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


TIMEOUT_SECONDS = 10.0


def _base_url() -> str:
    return settings.backend_api_url.rstrip("/")


def _headers() -> dict[str, str]:
    if not settings.backend_api_key:
        return {}
    return {"X-SearchIA-Key": settings.backend_api_key}


def _safe_request(method: str, path: str, **kwargs: Any) -> Any:
    try:
        with httpx.Client(timeout=TIMEOUT_SECONDS) as client:
            response = client.request(
                method,
                f"{_base_url()}{path}",
                headers=_headers(),
                **kwargs,
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError:
        return None


def fetch_conversation_history(session_id: str) -> list[dict[str, Any]]:
    data = _safe_request("GET", f"/ia/conversations/{session_id}")
    return data if isinstance(data, list) else []


def insert_conversation_message(session_id: str, role: str, content: str) -> None:
    _safe_request(
        "POST",
        f"/ia/conversations/{session_id}/messages",
        json={"role": role, "content": content},
    )


def build_search_context(message: str) -> str:
    data = fetch_search_context(message)
    if isinstance(data, dict) and data.get("context"):
        return str(data["context"])

    return (
        "Nao foi possivel consultar dados reais no api_backend agora. "
        "Use essa limitacao com transparencia na resposta."
    )


def fetch_search_context(
    message: str,
    estado: str | None = None,
    cidade: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"message": message}
    if estado:
        payload["estado"] = estado
    if cidade:
        payload["cidade"] = cidade
    data = _safe_request("POST", "/ia/search-context", json=payload)
    return data if isinstance(data, dict) else {}
