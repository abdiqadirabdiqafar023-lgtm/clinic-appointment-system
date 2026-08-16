-- Run this in Supabase Dashboard > SQL Editor (https://supabase.com/dashboard)
-- Paste the whole file and click RUN.

create table if not exists public.patients (
  id bigint generated always as identity primary key,
  name text not null,
  email text not null unique,
  phone text not null,
  dob date not null,
  gender text not null,
  address text,
  created_at timestamptz not null default now()
);

create table if not exists public.doctors (
  id bigint generated always as identity primary key,
  name text not null,
  phone text not null,
  specialty text not null,
  available_days text not null default 'Mon-Fri',
  created_at timestamptz not null default now()
);

create table if not exists public.appointments (
  id bigint generated always as identity primary key,
  patient_id bigint not null references public.patients(id) on delete cascade,
  doctor_id bigint not null references public.doctors(id) on delete cascade,
  appointment_date date not null,
  time_slot text not null,
  reason text,
  status text not null default 'Scheduled',
  created_at timestamptz not null default now()
);

create index if not exists idx_appointments_doctor
  on public.appointments (doctor_id, appointment_date, time_slot);
create index if not exists idx_appointments_date
  on public.appointments (appointment_date);

-- Allow the anon key (used by this Flask app) to read/write all three tables.
alter table public.patients enable row level security;
alter table public.doctors enable row level security;
alter table public.appointments enable row level security;

drop policy if exists "anon all patients" on public.patients;
create policy "anon all patients" on public.patients
  for all to anon using (true) with check (true);

drop policy if exists "anon all doctors" on public.doctors;
create policy "anon all doctors" on public.doctors
  for all to anon using (true) with check (true);

drop policy if exists "anon all appointments" on public.appointments;
create policy "anon all appointments" on public.appointments
  for all to anon using (true) with check (true);

-- Migration for existing databases: doctor email is no longer collected.
-- (Safe to run even if the column was already nullable.)
do $$
begin
  if exists (
    select 1 from information_schema.columns
    where table_schema = 'public' and table_name = 'doctors' and column_name = 'email'
  ) then
    alter table public.doctors alter column email drop not null;
  end if;
end $$;
