-- Run this once in Supabase: SQL Editor > New query > paste > Run
create table if not exists profiles (
  code        text primary key,
  appliances  jsonb not null default '[]',
  history     jsonb not null default '[]',
  rate        numeric not null default 15.3,
  updated_at  timestamptz not null default now()
);

alter table profiles enable row level security;

-- Class-project policy: the public (anon) key may read/write profiles.
-- No personal data is stored, only appliance usage and bill history.
create policy "anon read"   on profiles for select using (true);
create policy "anon insert" on profiles for insert with check (true);
create policy "anon update" on profiles for update using (true);
