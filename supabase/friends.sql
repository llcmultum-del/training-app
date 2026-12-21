-- Friends: share a friend link or code; adding someone makes you friends both ways.
create table if not exists public.profiles (
  user_id uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  name text not null default '' check (char_length(name) <= 40),
  friend_code text not null unique
);
create table if not exists public.friends (
  user_id uuid not null references auth.users (id) on delete cascade,
  friend_id uuid not null references auth.users (id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, friend_id),
  check (user_id <> friend_id)
);
alter table public.profiles enable row level security;
alter table public.friends enable row level security;
drop policy if exists "see self and friends" on public.profiles;
drop policy if exists "rename self" on public.profiles;
drop policy if exists "see own friends" on public.friends;
create policy "see self and friends" on public.profiles for select to authenticated
  using (user_id = auth.uid() or exists (select 1 from public.friends f where f.user_id = auth.uid() and f.friend_id = profiles.user_id));
create policy "rename self" on public.profiles for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "see own friends" on public.friends for select to authenticated using (user_id = auth.uid());
revoke all on public.profiles, public.friends from anon, authenticated;
grant select on public.profiles, public.friends to authenticated;
grant update (name) on public.profiles to authenticated;

create or replace function public.ensure_profile(p_name text) returns text
language plpgsql security definer set search_path = public as $$
declare c text; me uuid := auth.uid();
begin
  if me is null then raise exception 'not signed in'; end if;
  select friend_code into c from profiles where user_id = me;
  if c is null then
    loop
      c := (select string_agg(substr('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', floor(random()*32)::int + 1, 1), '') from generate_series(1, 8));
      begin
        insert into profiles (user_id, name, friend_code) values (me, left(coalesce(p_name, ''), 40), c);
        exit;
      exception when unique_violation then
        if exists (select 1 from profiles where user_id = me) then select friend_code into c from profiles where user_id = me; exit; end if;
      end;
    end loop;
  elsif coalesce(p_name, '') <> '' then
    update profiles set name = left(p_name, 40) where user_id = me;
  end if;
  return c;
end $$;

create or replace function public.add_friend(p_code text) returns json
language plpgsql security definer set search_path = public as $$
declare t profiles; me uuid := auth.uid();
begin
  if me is null then raise exception 'not signed in'; end if;
  select * into t from profiles where friend_code = upper(p_code);
  if t.user_id is null then raise exception 'no such code'; end if;
  if t.user_id = me then raise exception 'that is your own code'; end if;
  insert into friends (user_id, friend_id) values (me, t.user_id), (t.user_id, me) on conflict do nothing;
  return json_build_object('id', t.user_id, 'name', t.name);
end $$;

create or replace function public.remove_friend(p_id uuid) returns void
language sql security definer set search_path = public as $$
  delete from friends where (user_id = auth.uid() and friend_id = p_id) or (user_id = p_id and friend_id = auth.uid());
$$;

-- Add a friend straight into a competition you are in. They can leave any time.
create or replace function public.add_to_comp(p_comp text, p_friend uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from comp_members where comp_id = p_comp and user_id = auth.uid()) then raise exception 'not a member'; end if;
  if not exists (select 1 from friends where user_id = auth.uid() and friend_id = p_friend) then raise exception 'not a friend'; end if;
  insert into comp_members (comp_id, user_id, name) values (p_comp, p_friend, coalesce((select name from profiles where user_id = p_friend), ''))
  on conflict do nothing;
end $$;

revoke all on function public.ensure_profile(text), public.add_friend(text), public.remove_friend(uuid), public.add_to_comp(text, uuid) from public, anon;
grant execute on function public.ensure_profile(text), public.add_friend(text), public.remove_friend(uuid), public.add_to_comp(text, uuid) to authenticated;
