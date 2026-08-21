import os
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, abort
import db

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'clinic-dev-secret')

TIME_SLOTS = ['09:00', '09:30', '10:00', '10:30', '11:00', '11:30',
              '14:00', '14:30', '15:00', '15:30', '16:00', '16:30']
STATUSES = ['Scheduled', 'Completed', 'Cancelled', 'No Show']


def parse_date(value):
    try:
        return datetime.strptime(value, '%Y-%m-%d').date().isoformat()
    except (ValueError, TypeError):
        return None


@app.context_processor
def inject_globals():
    return dict(TIME_SLOTS=TIME_SLOTS, STATUSES=STATUSES)


@app.route('/')
def dashboard():
    stats = db.get_stats()
    recent = db.get_appointments()[:5]
    return render_template('dashboard.html', stats=stats, recent=recent)


# ------------------------ PATIENTS ------------------------
@app.route('/patients')
def patients():
    query = request.args.get('q', '')
    rows = db.get_patients()
    if query:
        q = query.lower()
        rows = [p for p in rows
                if q in p['name'].lower() or q in (p.get('email') or '').lower()]
    return render_template('patients/list.html', patients=rows, query=query)


@app.route('/patients/create', methods=['GET', 'POST'])
def patient_create():
    if request.method == 'POST':
        if db.find_patient_by_email(request.form['email']):
            flash('Email already registered.', 'error')
            return redirect(url_for('patient_create'))
        db.create_patient({
            'name': request.form['name'],
            'email': request.form['email'],
            'phone': request.form['phone'],
            'dob': request.form['dob'],
            'gender': request.form['gender'],
            'address': request.form['address'],
        })
        flash('Patient created.', 'success')
        return redirect(url_for('patients'))
    return render_template('patients/form.html', patient=None)


@app.route('/patients/<int:patient_id>/edit', methods=['GET', 'POST'])
def patient_edit(patient_id):
    patient = db.get_patient(patient_id)
    if patient is None:
        abort(404)
    if request.method == 'POST':
        db.update_patient(patient_id, {
            'name': request.form['name'],
            'email': request.form['email'],
            'phone': request.form['phone'],
            'dob': request.form['dob'],
            'gender': request.form['gender'],
            'address': request.form['address'],
        })
        flash('Patient updated.', 'success')
        return redirect(url_for('patients'))
    return render_template('patients/form.html', patient=patient)


@app.route('/patients/<int:patient_id>/delete', methods=['POST'])
def patient_delete(patient_id):
    if db.get_patient(patient_id) is None:
        abort(404)
    db.delete_patient(patient_id)
    flash('Patient deleted.', 'success')
    return redirect(url_for('patients'))


# ------------------------ DOCTORS ------------------------
@app.route('/doctors')
def doctors():
    query = request.args.get('q', '')
    rows = db.get_doctors()
    if query:
        q = query.lower()
        rows = [d for d in rows
                if q in d['name'].lower() or q in (d.get('specialty') or '').lower()]
    return render_template('doctors/list.html', doctors=rows, query=query)


@app.route('/doctors/create', methods=['GET', 'POST'])
def doctor_create():
    if request.method == 'POST':
        try:
            db.create_doctor({
                'name': request.form['name'],
                'phone': request.form['phone'],
                'specialty': request.form['specialty'],
                'available_days': request.form['available_days'],
            })
        except Exception as e:
            flash(f'Could not save doctor: {e}', 'error')
            return redirect(url_for('doctor_create'))
        flash('Doctor created.', 'success')
        return redirect(url_for('doctors'))
    return render_template('doctors/form.html', doctor=None)


@app.route('/doctors/<int:doctor_id>/edit', methods=['GET', 'POST'])
def doctor_edit(doctor_id):
    doctor = db.get_doctor(doctor_id)
    if doctor is None:
        abort(404)
    if request.method == 'POST':
        try:
            db.update_doctor(doctor_id, {
                'name': request.form['name'],
                'phone': request.form['phone'],
                'specialty': request.form['specialty'],
                'available_days': request.form['available_days'],
            })
        except Exception as e:
            flash(f'Could not update doctor: {e}', 'error')
            return redirect(url_for('doctor_edit', doctor_id=doctor_id))
        flash('Doctor updated.', 'success')
        return redirect(url_for('doctors'))
    return render_template('doctors/form.html', doctor=doctor)


@app.route('/doctors/<int:doctor_id>/delete', methods=['POST'])
def doctor_delete(doctor_id):
    if db.get_doctor(doctor_id) is None:
        abort(404)
    db.delete_doctor(doctor_id)
    flash('Doctor deleted.', 'success')
    return redirect(url_for('doctors'))


# -------------------- APPOINTMENTS --------------------
@app.route('/appointments')
def appointments():
    query = request.args.get('q', '')
    rows = db.get_appointments()
    if query:
        q = query.lower()
        rows = [a for a in rows
                if a['patient'] and (q in a['patient']['name'].lower()
                                     or q in (a['patient'].get('email') or '').lower())]
    return render_template('appointments/list.html', appointments=rows, query=query)


@app.route('/appointments/create', methods=['GET', 'POST'])
def appointment_create():
    if request.method == 'POST':
        conflict = db.find_conflict(
            int(request.form['doctor_id']),
            request.form['appointment_date'],
            request.form['time_slot'],
        )
        if conflict:
            flash('Doctor is already booked at this time slot.', 'error')
            return redirect(url_for('appointment_create'))
        db.create_appointment({
            'patient_id': int(request.form['patient_id']),
            'doctor_id': int(request.form['doctor_id']),
            'appointment_date': request.form['appointment_date'],
            'time_slot': request.form['time_slot'],
            'reason': request.form['reason'],
            'status': request.form['status'],
        })
        flash('Appointment created.', 'success')
        return redirect(url_for('appointments'))
    return render_template('appointments/form.html',
                           appointment=None,
                           patients=db.get_patients(),
                           doctors=db.get_doctors())


@app.route('/appointments/<int:appointment_id>/edit', methods=['GET', 'POST'])
def appointment_edit(appointment_id):
    appointment = db.get_appointment(appointment_id)
    if appointment is None:
        abort(404)
    if request.method == 'POST':
        db.update_appointment(appointment_id, {
            'patient_id': int(request.form['patient_id']),
            'doctor_id': int(request.form['doctor_id']),
            'appointment_date': request.form['appointment_date'],
            'time_slot': request.form['time_slot'],
            'reason': request.form['reason'],
            'status': request.form['status'],
        })
        flash('Appointment updated.', 'success')
        return redirect(url_for('appointments'))
    return render_template('appointments/form.html',
                           appointment=appointment,
                           patients=db.get_patients(),
                           doctors=db.get_doctors())


@app.route('/appointments/<int:appointment_id>/delete', methods=['POST'])
def appointment_delete(appointment_id):
    if db.get_appointment(appointment_id) is None:
        abort(404)
    db.delete_appointment(appointment_id)
    flash('Appointment deleted.', 'success')
    return redirect(url_for('appointments'))


@app.route('/api/<string:resource>', methods=['GET'])
def api_list(resource):
    if resource == 'patients':
        data = db.get_patients()
    elif resource == 'doctors':
        data = db.get_doctors()
    elif resource == 'appointments':
        data = [{k: a[k] for k in ('id', 'patient_id', 'doctor_id', 'appointment_date',
                                   'time_slot', 'reason', 'status')} for a in db.get_appointments()]
    else:
        return {'error': 'Unknown resource'}, 404
    return {'data': data}


if __name__ == '__main__':
    app.run(debug=True)