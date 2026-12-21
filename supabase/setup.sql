-- Training log: run once in Supabase → SQL Editor → New query → Run.
-- One table holds every record (workouts, weigh-ins, food days, saved foods, settings).
-- Row-level security means each signed-in person can only read and write their own rows.

create table if not exists public.records (
  user_id    uuid        not null default auth.uid() references auth.users (id) on delete cascade,
  coll       text        not null,
  id         text        not null,
  data       jsonb       not null default '{}'::jsonb,
  deleted    boolean     not null default false,
  updated_at timestamptz not null default now(),
  primary key (user_id, coll, id)
);

create index if not exists records_user_updated on public.records (user_id, updated_at);

-- The server stamps the time of every change, so phones can ask for "what changed since…".
create or replace function public.records_touch() returns trigger
language plpgsql as $$
begin
  new.updated_at := clock_timestamp();
  return new;
end $$;

drop trigger if exists records_touch on public.records;
create trigger records_touch before insert or update on public.records
  for each row execute function public.records_touch();

alter table public.records enable row level security;

drop policy if exists "own records" on public.records;
create policy "own records" on public.records
  for all to authenticated
  using (user_id = auth.uid())
  with check (user_id = auth.uid());

grant select, insert, update, delete on public.records to authenticated;
