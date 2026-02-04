import secrets
from flask_mail  import Message,Mail
from app import mail
from flask import Flask, render_template, url_for, redirect, session, Blueprint, request, jsonify, current_app
import uuid
from app.database.doctor.doctor_db import get_doctor_db
from app.database.cards.appointments_db import get_appointments_db
from app.database.user.user_db import get_user_db
from datetime import datetime,timedelta
from urllib.parse import urljoin
from .generate_meet_code import generate_meet_code

consult_bp=Blueprint('consult_bp',__name__)
@consult_bp.route('/doctor-consultation', methods=['GET', 'POST'])
def consult():
    message = ''
    selected_date = ''
    selected_time = ''
    matched_doctors = []

    if session.get('role', '') not in ['user', 'doctor']:
        return redirect(url_for('user_bp.user_login'))

    if request.method == 'POST':
        selected_time = request.form.get('time')
        selected_date = request.form.get('date')

        if not selected_time or not selected_date:
            message = "Please select both date and time."
        else:
            db = get_doctor_db()
            db_app=get_appointments_db()
            db_user=get_user_db()
            try:
                
                doctors = db.execute("SELECT * FROM doctors").fetchall()
                user=db_user.execute("SELECT * FROM users WHERE user_email=?",(session.get('user_email'),)).fetchone()
                date_obj = datetime.strptime(selected_date, "%Y-%m-%d")
                weekday = date_obj.strftime("%A")
                selected_time_obj = datetime.strptime(selected_time, "%H:%M").time()

                for doc in doctors:
                    available_days = doc['available_days'].split(',')
                    entry_time = datetime.strptime(doc['entry_time'], "%H:%M").time()
                    exit_time = datetime.strptime(doc['exit_time'], "%H:%M").time()

                    if weekday in available_days and entry_time <= selected_time_obj <= exit_time:
                        matched_doctors.append(doc)
                        selected_doc=request.form.get('doctor_email')
                        if selected_doc:
                            try:
                                import uuid
                                if not db_app.execute("SELECT * FROM appointments WHERE user_email=? AND doctor_email=? AND date=? AND time=?", (session.get('user_email'), doc['doctor_email'], selected_date, selected_time)).fetchone():
                                    # Generate a unique appointment ID  
                                    appointment_id = str(uuid.uuid4())
                                    db_app.execute("INSERT INTO appointments (appointment_id,user_email,doctor_email,doctor_name,date,time,status,meet_link) VALUES(?,?,?,?,?,?,?,?)",(appointment_id,session.get('user_email'),doc['doctor_email'],doc['doctor_name'],selected_date,selected_time,'Pending','Waiting for doctor to accept the request.'))
                                    db_app.commit()
                                    subject = "Consultation request  - MedPlus"
                                    body = f"Hello {user['user_name']},\n\nYour consultation request has been sent to Dr. {doc['doctor_name'].title()} for {selected_date} at {selected_time}.\n\nYou will be notified when the doctor accepts or rejects the request.\n\nThank you,\nMedPlus Team"
                                    user_email = session.get('user_email')
                                    msg = Message(subject, recipients=[user_email])
                                    msg.body = body
                                    mail.send(msg)
                                    message = "Consultation request email sent."

                                    # send email to doctor with details and action links
                                    send_appointment_request(
                                        doctor_email=doc['doctor_email'],
                                        doctor_name=doc['doctor_name'],
                                        user_name=user['user_name'],
                                        user_email=user['user_email'],
                                        date=selected_date,
                                        time=selected_time,
                                        appointment_id=appointment_id
                                    )
                                else:
                                    message = "You have already requested a consultation with this doctor for the selected date and time."
                            except Exception as e:
                                return str(e)
                            
                           
                if not matched_doctors:
                    message = "No doctors available for the selected date and time."

            except Exception as e:
                message = f"Error filtering doctors: {str(e)}"
            finally:
                db.close()
                db_app.close()
                db_user.close()
                
    return render_template(
        'cards/consultation.html',
        doctors=matched_doctors,
        message=message,
        selected_date=selected_date,
        selected_time=selected_time
    )



def send_appointment_request(doctor_email, doctor_name, user_name, user_email, date, time, appointment_id):
    """
    Send an appointment request email to the doctor (and a cc to support if desired).

    Parameters:
    - doctor_email: recipient doctor's email address
    - doctor_name: doctor's display name
    - user_name: requesting user's name
    - user_email: requesting user's email
    - date, time: requested appointment date and time (strings)
    - appointment_id: unique appointment identifier
    """
    try:
        # build fully-qualified accept/reject URLs using Flask's url_for
        accept_url = url_for('consult_bp.accept_appointment', appointment_id=appointment_id, doctor_email=doctor_email, _external=True)
        reject_url = url_for('consult_bp.reject_appointment', appointment_id=appointment_id, doctor_email=doctor_email, _external=True)

        subject = f"New Consultation Request from {user_name}"

        # Plain-text body for email clients that don't render HTML
        text_body = (
            f"Hello Dr. {doctor_name},\n\n"
            f"You have a new consultation request on MedPlus.\n\n"
            f"Patient: {user_name} <{user_email}>\n"
            f"Requested Date: {date}\n"
            f"Requested Time: {time}\n\n"
            "To accept the consultation, click the Accept link in the HTML version of this email.\n"
            "If you cannot take this consultation, please click Reject.\n\n"
            "Thank you,\nMedPlus Team"
        )

        # HTML body with clear CTA buttons
        html_body = f"""
        <html>
        <body>
            <h3>New Consultation Request</h3>
            <p><strong>Patient:</strong> {user_name} &lt;{user_email}&gt;</p>
            <p><strong>Date:</strong> {date} &nbsp; <strong>Time:</strong> {time}</p>
            <p>Please respond by choosing one of the options below:</p>
            <p>
                <a href="{accept_url}" style="display:inline-block;padding:10px 18px;margin-right:8px;background:#28a745;color:white;text-decoration:none;border-radius:6px;">Accept</a>
                <a href="{reject_url}" style="display:inline-block;padding:10px 18px;background:#dc3545;color:white;text-decoration:none;border-radius:6px;">Reject</a>
            </p>
            <hr>
            <p style="font-size:12px;color:#666;">This request was generated by MedPlus on behalf of the patient.</p>
        </body>
        </html>
        """

        msg = Message(subject, recipients=[doctor_email])
        msg.body = text_body
        msg.html = html_body
        mail.send(msg)

    except Exception as e:
        # Log exception and continue; don't break the booking flow
        try:
            current_app.logger.exception("Failed to send appointment request email")
        except Exception:
            print(f"Failed to send appointment request email: {e}")


@consult_bp.route('/send-appointment-request', methods=['POST'])
def send_appointment_request_endpoint():
    """API endpoint to trigger sending an appointment request email to a doctor.

    Expects JSON body with: doctor_email, doctor_name, user_name, user_email, date, time
    Optionally: appointment_id
    """
    try:
        data = request.get_json() or {}
        doctor_email = data.get('doctor_email')
        doctor_name = data.get('doctor_name')
        user_name = data.get('user_name') or session.get('user_name')
        user_email = data.get('user_email') or session.get('user_email')
        date = data.get('date')
        time = data.get('time')
        appointment_id = data.get('appointment_id') or str(uuid.uuid4())

        if not all([doctor_email, doctor_name, user_name, user_email, date, time]):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400

        # store appointment in DB if not already present
        db_app = get_appointments_db()
        try:
            existing = db_app.execute(
                "SELECT * FROM appointments WHERE user_email=? AND doctor_email=? AND date=? AND time=?",
                (user_email, doctor_email, date, time)
            ).fetchone()

            if existing:
                return jsonify({'success': False, 'error': 'Appointment already exists'}), 409

            db_app.execute(
                "INSERT INTO appointments (appointment_id, user_email, doctor_email, doctor_name, date, time, status, meet_link, remainder_sent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (appointment_id, user_email, doctor_email, doctor_name, date, time, 'Pending', 'Waiting for doctor to accept the request.', 0)
            )
            db_app.commit()
        except Exception as e:
            try:
                current_app.logger.exception("Failed to insert appointment into DB")
            except Exception:
                print("DB insert error:", e)
            return jsonify({'success': False, 'error': 'Database error'}), 500
        finally:
            try:
                db_app.close()
            except Exception:
                pass

        # send notification email to doctor (and confirmation to user)
        send_appointment_request(
            doctor_email=doctor_email,
            doctor_name=doctor_name,
            user_name=user_name,
            user_email=user_email,
            date=date,
            time=time,
            appointment_id=appointment_id
        )

        return jsonify({'success': True, 'message': 'Appointment created and email sent', 'appointment_id': appointment_id}), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@consult_bp.route('/consultation/accept/<appointment_id>/<doctor_email>')
def accept_appointment(appointment_id, doctor_email):
    db = get_appointments_db()
    db_doc = get_doctor_db()
    try:
        appt = db.execute("SELECT * FROM appointments WHERE appointment_id = ?", (appointment_id,)).fetchone()

        if appt is None:
            return "Appointment not found."

        meet_link = f"https://meet.google.com/{generate_meet_code()}"
        db.execute("UPDATE appointments SET status = ?, meet_link = ? WHERE appointment_id = ?", ('Accepted', meet_link, appointment_id))
        db.commit()

        doctor = db_doc.execute("SELECT * FROM doctors WHERE doctor_email = ?", (doctor_email,)).fetchone()
        doctor_name = doctor['doctor_name'] if doctor else "Doctor"

        subject = "Consultation Confirmed - MedPlus"
        body_html = f"""
        <html>
        <body>
        <h3>Your consultation is confirmed!</h3>
        <p>Doctor: {doctor_name}</p>
        <p>Date: {appt['date']} | Time: {appt['time']}</p>
        <p><strong>Meet Link:</strong> <a href=\"{meet_link}\">{meet_link}</a></p>
        </body>
        </html>
        """

        # Notify patient
        msg_user = Message(subject, recipients=[appt['user_email']])
        msg_user.body = f"Your consultation is confirmed with {doctor_name}. Join: {meet_link}"
        msg_user.html = body_html

        # Notify doctor
        msg_doc = Message(subject, recipients=[appt['doctor_email']])
        msg_doc.body = f"You have accepted the consultation request from {appt['user_email']}. Join: {meet_link}"
        msg_doc.html = body_html

        mail.send(msg_user)
        mail.send(msg_doc)

    except Exception as e:
        try:
            current_app.logger.exception("Error accepting appointment")
        except Exception:
            print("Error accepting appointment:", e)
        return f"Error: {str(e)}"
    finally:
        db.close()
        db_doc.close()

    return "Request Accepted!"


@consult_bp.route('/appointments/new/<doctor_email>', methods=['GET'])
def new_appointment(doctor_email):
    """Render appointment form for a specific doctor."""
    if session.get('role', '') not in ['user', 'doctor']:
        return redirect(url_for('user_bp.user_login'))

    db = get_doctor_db()
    try:
        doctor = db.execute("SELECT * FROM doctors WHERE doctor_email = ?", (doctor_email,)).fetchone()
        if doctor is None:
            return "Doctor not found.", 404

        return render_template('cards/appointment_form.html', doctor=doctor, selected_date=None, selected_time=None)
    finally:
        db.close()


@consult_bp.route('/appointments/create', methods=['POST'])
def create_appointment():
    """Create appointment from the appointment form, store in DB and send emails."""
    if session.get('role', '') not in ['user', 'doctor']:
        return redirect(url_for('user_bp.user_login'))

    doctor_email = request.form.get('doctor_email')
    doctor_name = request.form.get('doctor_name')
    date = request.form.get('date')
    time = request.form.get('time')
    notes = request.form.get('notes')

    user_email = session.get('user_email')
    user_name = None
    db_user = get_user_db()
    try:
        user = db_user.execute("SELECT * FROM users WHERE user_email = ?", (user_email,)).fetchone()
        user_name = user['user_name'] if user else session.get('user_name')
    finally:
        db_user.close()

    if not all([doctor_email, doctor_name, date, time, user_email]):
        return "Missing required fields", 400

    appointment_id = str(uuid.uuid4())
    db_app = get_appointments_db()
    try:
        existing = db_app.execute(
            "SELECT * FROM appointments WHERE user_email=? AND doctor_email=? AND date=? AND time=?",
            (user_email, doctor_email, date, time)
        ).fetchone()

        if existing:
            return "You already have an appointment at this time with this doctor.", 409

        db_app.execute(
            "INSERT INTO appointments (appointment_id, user_email, doctor_email, doctor_name, date, time, status, meet_link, remainder_sent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (appointment_id, user_email, doctor_email, doctor_name, date, time, 'Pending', 'Waiting for doctor to accept the request.', 0)
        )
        db_app.commit()
    except Exception as e:
        try:
            current_app.logger.exception("Failed to create appointment")
        except Exception:
            print("Failed to create appointment:", e)
        return "Database error", 500
    finally:
        try:
            db_app.close()
        except Exception:
            pass

    # send confirmation to user
    try:
        subject = "Consultation request - MedPlus"
        body = f"Hello {user_name},\n\nYour consultation request has been sent to Dr. {doctor_name} for {date} at {time}.\n\nThank you,\nMedPlus Team"
        msg = Message(subject, recipients=[user_email])
        msg.body = body
        mail.send(msg)
    except Exception as e:
        try:
            current_app.logger.exception("Failed to send confirmation email to user")
        except Exception:
            print("Mail error:", e)

    # send request to doctor (with accept/reject links)
    send_appointment_request(
        doctor_email=doctor_email,
        doctor_name=doctor_name,
        user_name=user_name,
        user_email=user_email,
        date=date,
        time=time,
        appointment_id=appointment_id
    )

    return render_template('cards/appointment_success.html', user_name=user_name, doctor_name=doctor_name, date=date, time=time, appointment_id=appointment_id)


@consult_bp.route('/appointments/create-ajax', methods=['POST'])
def create_appointment_ajax():
    """Create appointment via AJAX (returns JSON)."""
    data = request.get_json() or {}

    doctor_email = data.get('doctor_email')
    doctor_name = data.get('doctor_name')
    date = data.get('date')
    time = data.get('time')

    user_email = session.get('user_email')
    if not user_email:
        return jsonify({'success': False, 'error': 'Authentication required'}), 401

    # Resolve user name
    db_user = get_user_db()
    try:
        user = db_user.execute("SELECT * FROM users WHERE user_email = ?", (user_email,)).fetchone()
        user_name = user['user_name'] if user else session.get('user_name')
    finally:
        db_user.close()

    if not all([doctor_email, doctor_name, date, time, user_email]):
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400

    appointment_id = str(uuid.uuid4())
    db_app = get_appointments_db()
    try:
        existing = db_app.execute(
            "SELECT * FROM appointments WHERE user_email=? AND doctor_email=? AND date=? AND time=?",
            (user_email, doctor_email, date, time)
        ).fetchone()

        if existing:
            return jsonify({'success': False, 'error': 'Appointment already exists'}), 409

        db_app.execute(
            "INSERT INTO appointments (appointment_id, user_email, doctor_email, doctor_name, date, time, status, meet_link, remainder_sent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (appointment_id, user_email, doctor_email, doctor_name, date, time, 'Pending', 'Waiting for doctor to accept the request.', 0)
        )
        db_app.commit()
    except Exception as e:
        try:
            current_app.logger.exception("Failed to insert appointment via AJAX")
        except Exception:
            print("DB error:", e)
        return jsonify({'success': False, 'error': 'Database error'}), 500
    finally:
        try:
            db_app.close()
        except Exception:
            pass

    # send emails (best-effort)
    try:
        subject = "Consultation request - MedPlus"
        body = f"Hello {user_name},\n\nYour consultation request has been sent to Dr. {doctor_name} for {date} at {time}.\n\nThank you,\nMedPlus Team"
        msg = Message(subject, recipients=[user_email])
        msg.body = body
        mail.send(msg)
    except Exception:
        try:
            current_app.logger.exception("Failed to send confirmation email (AJAX)")
        except Exception:
            pass

    # notify doctor
    send_appointment_request(
        doctor_email=doctor_email,
        doctor_name=doctor_name,
        user_name=user_name,
        user_email=user_email,
        date=date,
        time=time,
        appointment_id=appointment_id
    )

    redirect_url = url_for('consult_bp.appointment_success', appointment_id=appointment_id)
    return jsonify({'success': True, 'appointment_id': appointment_id, 'redirect': redirect_url}), 200


@consult_bp.route('/appointments/success/<appointment_id>')
def appointment_success(appointment_id):
    db = get_appointments_db()
    try:
        appt = db.execute("SELECT * FROM appointments WHERE appointment_id = ?", (appointment_id,)).fetchone()
        if not appt:
            return "Appointment not found.", 404

        # try to get user name
        user_name = None
        db_user = get_user_db()
        try:
            user = db_user.execute("SELECT * FROM users WHERE user_email = ?", (appt['user_email'],)).fetchone()
            user_name = user['user_name'] if user else appt['user_email']
        finally:
            db_user.close()

        return render_template('cards/appointment_success.html', user_name=user_name, doctor_name=appt['doctor_name'], date=appt['date'], time=appt['time'], appointment_id=appt['appointment_id'])
    finally:
        try:
            db.close()
        except Exception:
            pass

@consult_bp.route('/consultation/reject/<appointment_id>/<doctor_email>')
def reject_appointment(appointment_id, doctor_email):
    db = get_appointments_db()
    db_doc = get_doctor_db()
    try:
        appt = db.execute("SELECT * FROM appointments WHERE appointment_id = ?", (appointment_id,)).fetchone()
        if appt is None:
            return "Appointment not found."

        db.execute("UPDATE appointments SET status = ? WHERE appointment_id = ?", ('Rejected', appointment_id))
        db.commit()

        doctor = db_doc.execute("SELECT doctor_name FROM doctors WHERE doctor_email = ?", (doctor_email,)).fetchone()
        doctor_name = doctor['doctor_name'] if doctor else "Doctor"

        subject = "Consultation Rejected"
        body_html = f"""
        <html>
        <body>
        <h3>Consultation Rejected</h3>
        <p>Doctor: {doctor_name} is unavailable on {appt['date']} at {appt['time']}.</p>
        <p>Please try booking with another doctor or time.</p>
        </body>
        </html>
        """

        msg = Message(subject, recipients=[appt['user_email']])
        msg.body = f"Doctor {doctor_name} is unavailable on {appt['date']} at {appt['time']}."
        msg.html = body_html
        mail.send(msg)

    except Exception as e:
        try:
            current_app.logger.exception("Error rejecting appointment")
        except Exception:
            print("Error rejecting appointment:", e)
        return f"Error: {str(e)}"
    finally:
        db.close()
        db_doc.close()

    return 'Request Rejected!'


def send_consultation_reminders():
    """
    Send reminders for consultations scheduled for tomorrow.

    This function queries the appointments DB for appointments scheduled tomorrow
    and emails both the patient and doctor a reminder (if email addresses are present).
    """
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)
    db = get_appointments_db()
    try:
        appointments = db.execute("SELECT * FROM appointments WHERE date = ?", (tomorrow.isoformat(),)).fetchall()
        for appointment in appointments:
            subject = "MedPlus: Tomorrow's Consultation Reminder"
            body = f"""Dear User/Doctor,<br><br>
This is a reminder for your scheduled consultation on <b>{appointment['date']}</b>.<br>
Join via Google Meet link: <a href=\"{appointment['meet_link']}\">{appointment['meet_link']}</a><br><br>
Regards,<br>MedPlus Team"""

            recipients = []
            if appointment.get('user_email'):
                recipients.append(appointment['user_email'])
            if appointment.get('doctor_email'):
                recipients.append(appointment['doctor_email'])

            if recipients:
                try:
                    msg = Message(subject=subject, recipients=recipients, html=body)
                    mail.send(msg)
                except Exception as e:
                    try:
                        current_app.logger.exception("Failed to send reminder email")
                    except Exception:
                        print("Failed to send reminder email:", e)

    except Exception as e:
        try:
            current_app.logger.exception("Error while sending consultation reminders")
        except Exception:
            print("Error while sending consultation reminders:", e)
        return str(e)
    finally:
        try:
            db.close()
        except Exception:
            pass

@consult_bp.route("/get-slots/<doctor_email>")
def get_slots(doctor_email):
    db=get_doctor_db()
    try:
        
        slots=db.execute("SELECT available_days, entry_time, exit_time FROM doctors WHERE doctor_email=?",(doctor_email,)).fetchall()
        return {'slots':slots}
    except Exception as e:
        print("Error occured :",str(e))
        return {'error': str(e)}
    finally:
        db.close()
    
