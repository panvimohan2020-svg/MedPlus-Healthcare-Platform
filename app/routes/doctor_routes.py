from flask import Blueprint, render_template, request, redirect, flash, url_for, session
from app.database.doctor.doctor_db import get_doctor_db
from werkzeug.security import generate_password_hash, check_password_hash
from .otp_handling import verify_otp, send_otp_via_email, generate_otp
import sqlite3

doctor_bp = Blueprint('doctor_bp', __name__)

@doctor_bp.route('/doctor_login', methods=['GET', 'POST'])
def doctor_login():
    message = ""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = None
        try:
            db = get_doctor_db()
            doctor = db.execute("SELECT * FROM doctors WHERE doctor_email = ?", (email,)).fetchone()

            if doctor and check_password_hash(doctor['password'], password):
                session['doctor_email'] = doctor["doctor_email"]
                session['role'] = 'doctor'
                return redirect(url_for('index_bp.home'))
            else:
                message = "Invalid credentials"
        except Exception as e:
            message = f"An error occurred: {str(e)}"
        finally:
            if db:
                db.close()

    return render_template('doctor/doctor_login.html', message=message)


@doctor_bp.route('/doctor_register', methods=['GET', 'POST'])
def doctor_register():
    message = ""
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        db = None
        try:
            db = get_doctor_db()
            db.row_factory = sqlite3.Row
            doctor = db.execute("SELECT * FROM doctors WHERE doctor_email = ?", (email,)).fetchone()

            if doctor is None:
                if confirm_password == password:
                    if len(password) >= 8:
                        otp = generate_otp()
                        send_otp_via_email(email, otp)

                        session['otp'] = otp
                        session['name'] = name
                        session['password'] = password
                        session['role'] = 'doctor'
                        session['doctor_email'] = email

                        return redirect(url_for('otp_bp.verify_otp'))
                    else:
                        message = "Enter password of at least 8 characters!"
                else:
                    message = "Enter matching passwords!"
            else:
                message = "This email already exists!"
        except Exception as e:
            message = f"An error occurred: {str(e)}"
        finally:
            if db:
                db.close()

    return render_template('doctor/doctor_register.html', message=message)

