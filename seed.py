from datetime import date, timedelta
import db

PATIENTS = [
    {'name': 'John Carter', 'email': 'john@example.com', 'phone': '555-0101',
     'dob': '1985-04-12', 'gender': 'Male', 'address': '12 Maple St, Springfield'},
    {'name': 'Maria Lopez', 'email': 'maria@example.com', 'phone': '555-0102',
     'dob': '1992-09-03', 'gender': 'Female', 'address': '88 Oak Ave, Springfield'},
    {'name': 'Ahmed Hassan', 'email': 'ahmed@example.com', 'phone': '555-0103',
     'dob': '1978-01-25', 'gender': 'Male', 'address': '5 Pine Rd, Springfield'},
    {'name': 'Sarah Kim', 'email': 'sarah@example.com', 'phone': '555-0104',
     'dob': '2000-11-17', 'gender': 'Female', 'address': '221 Elm Ct, Springfield'},
]

DOCTORS = [
    {'name': 'Dr. Emily Wilson', 'email': 'ewilson@clinic.com', 'phone': '555-0201',
     'specialty': 'Cardiology', 'available_days': 'Mon-Wed-Fri'},
    {'name': 'Dr. Robert Chen', 'email': 'rchen@clinic.com', 'phone': '555-0202',
     'specialty': 'Dermatology', 'available_days': 'Mon-Fri'},
    {'name': 'Dr. Aisha Khan', 'email': 'akhan@clinic.com', 'phone': '555-0203',
     'specialty': 'Pediatrics', 'available_days': 'Tue-Thu'},
]


def main():
    if db.get_patients():
        print('Patients already exist, skipping seed.')
    else:
        for p in PATIENTS:
            db.create_patient(p)
        print(f'Seeded {len(PATIENTS)} patients')

    if db.get_doctors():
        print('Doctors already exist, skipping seed.')
    else:
        for d in DOCTORS:
            db.create_doctor(d)
        print(f'Seeded {len(DOCTORS)} doctors')

    if db.get_appointments():
        print('Appointments already exist, skipping seed.')
    else:
        patients = db.get_patients()
        doctors = db.get_doctors()
        slots = [
            {'patient_id': patients[0]['id'], 'doctor_id': doctors[0]['id'],
             'appointment_date': (date.today() + timedelta(days=1)).isoformat(), 'time_slot': '09:00',
             'reason': 'Chest pain checkup', 'status': 'Scheduled'},
            {'patient_id': patients[1]['id'], 'doctor_id': doctors[1]['id'],
             'appointment_date': (date.today() + timedelta(days=2)).isoformat(), 'time_slot': '10:30',
             'reason': 'Skin rash', 'status': 'Scheduled'},
            {'patient_id': patients[2]['id'], 'doctor_id': doctors[2]['id'],
             'appointment_date': (date.today() - timedelta(days=1)).isoformat(), 'time_slot': '14:00',
             'reason': 'Child vaccination', 'status': 'Completed'},
            {'patient_id': patients[3]['id'], 'doctor_id': doctors[0]['id'],
             'appointment_date': (date.today() + timedelta(days=3)).isoformat(), 'time_slot': '11:30',
             'reason': 'Routine follow-up', 'status': 'Scheduled'},
        ]
        for a in slots:
            db.create_appointment(a)
        print(f'Seeded {len(slots)} appointments')

    print('Seeding complete. Counts:',
          len(db.get_patients()), 'patients,',
          len(db.get_doctors()), 'doctors,',
          len(db.get_appointments()), 'appointments.')


if __name__ == '__main__':
    main()