-- Competitions: friends invite each other with a short code.
create table if not exists public.comps (
  id text primary key check (id ~ '^[A-Za-z0-9]{8,16}$'),
  kind text not null check (kind in ('weight','cal','strength')),
  name text not null check (char_length(name) between 1 and 60),
  start_date date not null,
  end_date date not null check (end_date >= start_date),
  owner uuid not null default auth.uid() references auth.users (id) on delete cascade,
  owner_name text not null default '',
  created_at timestamptz not null default now()
);
create table if not exists public.comp_members (
  comp_id text not null references public.comps (id) on delete cascade,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  name text not null default '' check (char_length(name) <= 40),
  score numeric,
  detail jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now(),
  primary key (comp_id, user_id)
);
create or replace function public.is_comp_member(c text) returns boolean
  language sql security definer stable set search_path = public as
  $$ select exists (select 1 from public.comp_members where comp_id = c and user_id = auth.uid()) $$;
revoke all on function public.is_comp_member(text) from public;
grant execute on function public.is_comp_member(text) to authenticated;

alter table public.comps enable row level security;
alter table public.comp_members enable row level security;
drop policy if exists "read comps" on public.comps;
drop policy if exists "create comps" on public.comps;
drop policy if exists "owner edits comps" on public.comps;
drop policy if exists "owner deletes comps" on public.comps;
-- Anyone signed in can look up a competition by its invite code (name, type, dates only).
create policy "read comps" on public.comps for select to authenticated using (true);
create policy "create comps" on public.comps for insert to authenticated with check (owner = auth.uid());
create policy "owner edits comps" on public.comps for update to authenticated using (owner = auth.uid()) with check (owner = auth.uid());
create policy "owner deletes comps" on public.comps for delete to authenticated using (owner = auth.uid());

drop policy if exists "members read board" on public.comp_members;
drop policy if exists "join self" on public.comp_members;
drop policy if exists "update own score" on public.comp_members;
drop policy if exists "leave" on public.comp_members;
create policy "members read board" on public.comp_members for select to authenticated using (public.is_comp_member(comp_id));
create policy "join self" on public.comp_members for insert to authenticated with check (user_id = auth.uid());
create policy "update own score" on public.comp_members for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "leave" on public.comp_members for delete to authenticated using (user_id = auth.uid());
grant select, insert, update, delete on public.comps, public.comp_members to authenticated;
