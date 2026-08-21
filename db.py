import os
import re
import uuid
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

URL = os.getenv('SUPABASE_URL')
KEY = os.getenv('SUPABASE_ANON_KEY')

if not URL or not KEY:
    raise RuntimeError('SUPABASE_URL and SUPABASE_ANON_KEY must be set in .env')

supabase = create_client(URL, KEY)


def _placeholder_email(name):
    slug = re.sub(r'[^a-z0-9]+', '-', (name or 'doctor').lower()).strip('-')
    return f"{slug}-{uuid.uuid4().hex[:6]}@clinic.local"


# ------------------------ PATIENTS ------------------------
def get_patients():
    return supabase.table('patients').select('*').order('name').execute().data


def get_patient(pid):
    data = supabase.table('patients').select('*').eq('id', pid).execute().data
    return data[0] if data else None


def find_patient_by_email(email):
    data = supabase.table('patients').select('*').eq('email', email).execute().data
    return data[0] if data else None


def create_patient(data):
    return supabase.table('patients').insert(data).execute().data


def update_patient(pid, data):
    supabase.table('patients').update(data).eq('id', pid).execute()


def delete_patient(pid):
    supabase.table('patients').delete().eq('id', pid).execute()


# ------------------------ DOCTORS ------------------------
def get_doctors():
    return supabase.table('doctors').select('*').order('specialty').order('name').execute().data


def get_doctor(did):
    data = supabase.table('doctors').select('*').eq('id', did).execute().data
    return data[0] if data else None


def create_doctor(data):
    try:
        return supabase.table('doctors').insert(data).execute().data
    except Exception as e:
        msg = str(e)
        if 'email' in msg and ('23502' in msg or 'not-null' in msg):
            data = {**data, 'email': _placeholder_email(data.get('name'))}
            return supabase.table('doctors').insert(data).execute().data
        raise


def update_doctor(did, data):
    supabase.table('doctors').update(data).eq('id', did).execute()


def delete_doctor(did):
    supabase.table('doctors').delete().eq('id', did).execute()


# --------------------- APPOINTMENTS ----------------------
def _attach(appointments):
    patients = {p['id']: p for p in get_patients()}
    doctors = {d['id']: d for d in get_doctors()}
    for row in appointments:
        row['patient'] = patients.get(row['patient_id'])
        row['doctor'] = doctors.get(row['doctor_id'])
    return appointments


def get_appointments():
    rows = supabase.table('appointments').select('*').execute().data
    rows = _attach(rows)
    rows.sort(key=lambda a: (a.get('appointment_date') or '', a.get('time_slot') or ''), reverse=True)
    return rows


def get_appointment(aid):
    data = supabase.table('appointments').select('*').eq('id', aid).execute().data
    if not data:
        return None
    row = _attach(data)[0]
    return row


def find_conflict(doctor_id, appointment_date, time_slot):
    data = (supabase.table('appointments')
            .select('*')
            .eq('doctor_id', doctor_id)
            .eq('appointment_date', appointment_date)
            .eq('time_slot', time_slot)
            .execute().data)
    return data[0] if data else None


def create_appointment(data):
    return supabase.table('appointments').insert(data).execute().data


def update_appointment(aid, data):
    supabase.table('appointments').update(data).eq('id', aid).execute()


def delete_appointment(aid):
    supabase.table('appointments').delete().eq('id', aid).execute()


# ------------------------ STATS ------------------------
def get_stats():
    patients = get_patients()
    doctors = get_doctors()
    appointments = get_appointments()
    return {
        'patients': len(patients),
        'doctors': len(doctors),
        'appointments': len(appointments),
        'pending': sum(1 for a in appointments if a.get('status') == 'Scheduled'),
    }