-- Run this entire file in Supabase SQL Editor

create table users (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  invite_code text unique default substring(gen_random_uuid()::text, 1, 8),
  rival_id uuid references users(id),
  rival_type text default 'bot',        -- 'bot' or 'real'
  personality text default 'carl',
  level int default 1,
  xp int default 0,
  monthly_mode text default 'balance',
  dnd boolean default false,
  created_at timestamptz default now()
);

create table daily_scores (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references users(id) on delete cascade,
  date date not null,
  habits_done int default 0,
  habits_total int default 5,
  tasks_done int default 0,
  tasks_total int default 0,
  score_pct float default 0,
  xp_earned int default 0,
  tasks_list text[] default '{}',
  habits_map jsonb default '{}',
  closed boolean default false,
  unique(user_id, date)
);

create table rivalry (
  id uuid primary key default gen_random_uuid(),
  user1_id uuid references users(id) on delete cascade,
  user2_id uuid references users(id) on delete cascade,
  wins_user1 int default 0,
  wins_user2 int default 0,
  draws int default 0,
  updated_at timestamptz default now(),
  unique(user1_id, user2_id)
);

-- Enable realtime on daily_scores so rival updates show live
alter publication supabase_realtime add table daily_scores;
alter publication supabase_realtime add table users;

-- Row-level security: users can only read/write their own rows
alter table users enable row level security;
alter table daily_scores enable row level security;
alter table rivalry enable row level security;

-- Policies: open read for rivalry (both players need to see each other)
create policy "users can read all" on users for select using (true);
create policy "users can insert own" on users for insert with check (true);
create policy "users can update own" on users for update using (true);

create policy "scores readable by owner and rival" on daily_scores for select using (true);
create policy "scores insertable by owner" on daily_scores for insert with check (true);
create policy "scores updatable by owner" on daily_scores for update using (true);

create policy "rivalry readable" on rivalry for select using (true);
create policy "rivalry writable" on rivalry for all using (true);
