from supabase import Client, create_client

from app.config import settings


_client: Client | None = None


def get_supabase_client() -> Client | None:
    global _client

    if _client is not None:
        return _client

    if not settings.supabase_url or not settings.supabase_key:
        return None

    _client = create_client(settings.supabase_url, settings.supabase_key)
    return _client
