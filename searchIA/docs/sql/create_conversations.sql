create table if not exists public.conversations (
    id uuid primary key default gen_random_uuid(),
    session_id varchar not null,
    role varchar not null check (role in ('user', 'assistant')),
    content text not null,
    created_at timestamp with time zone not null default now()
);

create index if not exists conversations_session_id_idx
    on public.conversations (session_id, created_at);
