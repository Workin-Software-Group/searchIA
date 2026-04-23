from supabase import Client, create_client

from app.config import settings


_client: Client | None = None


def _normalize_supabase_url(url: str) -> str:
    if ".supabase.co" in url:
        return url

    prefix = "https://supabase.com/project/"
    if url.startswith(prefix):
        project_ref = url.removeprefix(prefix).strip().strip("/")
        if project_ref:
            return f"https://{project_ref}.supabase.co"

    return url


def get_supabase_client() -> Client | None:
    global _client

    if _client is not None:
        return _client

    if not settings.supabase_url or not settings.supabase_key:
        return None

    _client = create_client(
        _normalize_supabase_url(settings.supabase_url),
        settings.supabase_key,
    )
    return _client
