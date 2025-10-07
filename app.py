from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from models import db, Appointment
from config import Config
from utils import send_email, send_sms

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()

# Home redirects to booking page
@app.route('/')
def home():
    return redirect(url_for('book_appointment'))

# Patient books an appointment
@app.route('/book', methods=['GET', 'POST'])
def book_appointment():
    if request.method == 'POST':
        appointment = Appointment(
            patient_name=request.form['name'],
            email=request.form['email'],
            phone=request.form['phone'],
            doctor=request.form['doctor'],
            appointment_time=datetime.strptime(request.form['time'], "%Y-%m-%dT%H:%M")
        )
        db.session.add(appointment)
        db.session.commit()

        flash('Appointment booked successfully!', 'success')
        return render_template('success.html', appointment=appointment)
    return render_template('book.html')

# Dummy doctor login
DOCTOR_USERNAME = "doctor"
DOCTOR_PASSWORD = "doc123"

@app.route('/doctor', methods=['GET', 'POST'])
def doctor_login():
    if request.method == 'POST':
        if (request.form['username'] == DOCTOR_USERNAME and
                request.form['password'] == DOCTOR_PASSWORD):
            session['doctor'] = True
            return redirect(url_for('doctor_dashboard'))
        flash('Invalid credentials', 'danger')
    return render_template('doctor_login.html')

@app.route('/doctor/dashboard')
def doctor_dashboard():
    if not session.get('doctor'):
        return redirect(url_for('doctor_login'))
    appointments = Appointment.query.order_by(Appointment.appointment_time).all()
    return render_template('doctor_dashboard.html', appointments=appointments)

@app.route('/doctor/remind/<int:appointment_id>')
def send_reminder(appointment_id):
    if not session.get('doctor'):
        return redirect(url_for('doctor_login'))
    appointment = Appointment.query.get(appointment_id)
    if appointment:
        send_email(appointment.email, "Appointment Reminder",
                   f"Reminder: You have an appointment with Dr. {appointment.doctor} on {appointment.appointment_time}.")
        send_sms(appointment.phone, "Reminder: Your appointment is coming up!")
        flash('Reminder sent.', 'info')
    return redirect(url_for('doctor_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('doctor_login'))

if __name__ == '__main__':
    app.run(debug=True)
