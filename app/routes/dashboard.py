from flask import Blueprint, render_template, session, url_for, redirect, request
from app.database.user.user_db import get_user_db
from app.database.doctor.doctor_db import get_doctor_db
from app.database.prescriptions_db import get_prescriptions_db
from app.database.cards.appointments_db import get_appointments_db
from werkzeug.security import check_password_hash
from datetime import datetime
import json
import logging

dashboard_bp = Blueprint('dashboard_bp', __name__)
logger = logging.getLogger(__name__)

@dashboard_bp.route('/dashboard')
def dashboard_home():
    """Render dashboard home with appointments and personal details."""
    role = session.get('role')
    
    if role == 'user':
        user_email = session.get('user_email')
        if not user_email:
            return redirect(url_for('user_bp.user_login'))
        
        db_user = get_user_db()
        db_appt = get_appointments_db()
        try:
            # Get user details
            user_row = db_user.execute(
                "SELECT user_name, user_email, phone_number, sex, DOB, blood_group, address FROM users WHERE user_email = ?",
                (user_email,)
            ).fetchone()
            if user_row is None:
                return redirect(url_for('user_bp.user_login'))
            
            user = {
                'name': user_row['user_name'],
                'email': user_row['user_email'],
                'phone': user_row['phone_number'],
                'sex': user_row['sex'],
                'dob': user_row['DOB'],
                'blood_group': user_row['blood_group'],
                'address': user_row['address']
            }
            
            # Get appointments
            appt_rows = db_appt.execute(
                "SELECT * FROM appointments WHERE user_email = ? ORDER BY date DESC, time DESC",
                (user_email,)
            ).fetchall()
            
            appointments = []
            total_count = 0
            upcoming_count = 0
            completed_count = 0
            today = datetime.now().date()
            
            for row in appt_rows:
                total_count += 1
                appt_date = datetime.strptime(row['date'], '%Y-%m-%d').date() if row['date'] else None
                is_past = appt_date < today if appt_date else False
                
                if row['status'] == 'Completed':
                    completed_count += 1
                elif not is_past and row['status'] != 'Rejected':
                    upcoming_count += 1
                
                appointments.append({
                    'doctor_name': row['doctor_name'],
                    'date': row['date'],
                    'time': row['time'],
                    'status': row['status'],
                    'is_past': is_past
                })
            
        finally:
            db_user.close()
            db_appt.close()
        
        return render_template('dashboard.html', 
                             user=user, 
                             appointments=appointments,
                             total_appointments=total_count,
                             upcoming_appointments=upcoming_count,
                             completed_appointments=completed_count,
                             content='sections/dashboard_home.html',
                             section='home')
    
    elif role == 'doctor':
        doctor_email = session.get('doctor_email')
        if not doctor_email:
            return redirect(url_for('doctor_bp.doctor_login'))
        
        db_doc = get_doctor_db()
        db_appt = get_appointments_db()
        try:
            # Get doctor details
            doc_row = db_doc.execute(
                "SELECT doctor_name, doctor_email, phone_number, sex, DOB, blood_group, address, available_days FROM doctors WHERE doctor_email = ?",
                (doctor_email,)
            ).fetchone()
            if doc_row is None:
                return redirect(url_for('doctor_bp.doctor_login'))
            
            doctor = {
                'name': doc_row['doctor_name'],
                'email': doc_row['doctor_email'],
                'phone': doc_row['phone_number'],
                'sex': doc_row['sex'],
                'dob': doc_row['DOB'],
                'blood_group': doc_row['blood_group'],
                'address': doc_row['address'],
                'available_days': doc_row['available_days']
            }
            
            # Get appointments for this doctor
            appt_rows = db_appt.execute(
                "SELECT * FROM appointments WHERE doctor_email = ? ORDER BY date DESC, time DESC",
                (doctor_email,)
            ).fetchall()
            
            appointments = []
            total_count = 0
            upcoming_count = 0
            completed_count = 0
            today = datetime.now().date()
            
            for row in appt_rows:
                total_count += 1
                appt_date = datetime.strptime(row['date'], '%Y-%m-%d').date() if row['date'] else None
                is_past = appt_date < today if appt_date else False
                
                if row['status'] == 'Completed':
                    completed_count += 1
                elif not is_past and row['status'] != 'Rejected':
                    upcoming_count += 1
                
                appointments.append({
                    'user_name': row['user_email'],  # or fetch user_name from users table if needed
                    'date': row['date'],
                    'time': row['time'],
                    'status': row['status'],
                    'is_past': is_past
                })
            
        finally:
            db_doc.close()
            db_appt.close()
        
        return render_template('dashboard.html',
                             doctor=doctor,
                             appointments=appointments,
                             total_appointments=total_count,
                             upcoming_appointments=upcoming_count,
                             completed_appointments=completed_count,
                             content='sections/dashboard_home.html',
                             section='home')
    
    else:
        return redirect(url_for('index_bp.home'))


@dashboard_bp.route('/dashboard/profile')
def profile():
    role = session.get('role')
    if role == 'user':
        return user_dashboard()
    elif role == 'doctor':
        return doctor_dashboard()
    else:
        return redirect(url_for('user_bp.user_login'))

def user_dashboard():
    db = get_user_db()
    try:
        
        row = db.execute(
            "SELECT user_name, user_email, phone_number, sex, DOB, blood_group, address FROM users WHERE user_email = ?",
            (session.get('user_email'),)
        ).fetchone()
        if row is None:
            return redirect(url_for('user_bp.user_login'))
        user = {
            'name': row['user_name'],
            'email': row['user_email'],
            'phone': row['phone_number'],
            'sex': row['sex'],
            'dob': row['DOB'],
            'blood_group': row['blood_group'],
            'address': row['address']
        }
    finally:
        db.commit()
        db.close()

    return render_template('dashboard.html', user=user, content='sections/profile.html')

def doctor_dashboard():
    db = get_doctor_db()
    try:
        
        row = db.execute(
            "SELECT exit_time, entry_time, doctor_name, doctor_email, phone_number, sex, DOB, blood_group, address, available_days FROM doctors WHERE doctor_email = ?",
            (session.get('doctor_email'),)
        ).fetchone()

        if row is None:
            return redirect(url_for('doctor_bp.doctor_login'))

        doctor = {
            'name': row['doctor_name'],
            'email': row['doctor_email'],
            'phone': row['phone_number'],
            'sex': row['sex'],
            'dob': row['DOB'],
            'blood_group': row['blood_group'],
            'address': row['address'],
            'exit_time': row['exit_time'],
            'entry_time': row['entry_time'],
            'available_days': row['available_days'] or ''
        }
    finally:
        db.commit()
        db.close()

    return render_template('dashboard.html', doctor=doctor, content='sections/profile.html', section='profile')


@dashboard_bp.route('/add/<field>', methods=['GET', 'POST'])
def add_field(field):
    if request.method == 'POST':
        value = request.form.get('value')
        user_email = session.get('user_email')
        doctor_email = session.get('doctor_email')
        db_user = get_user_db()
        db_doctor = get_doctor_db()

        try:
            if 'user_email' in session:
                try:
                    db_user.execute(f'UPDATE users SET {field} = ? WHERE user_email = ?', (value, user_email))
                except:
                    db_user.execute(f'UPDATE users SET DOB = ? WHERE user_email = ?', (value, user_email))
                db_user.commit()
                return user_dashboard()
            else:
                db_doctor.execute(f'UPDATE doctors SET {field} = ? WHERE doctor_email = ?', (value, doctor_email))
                db_doctor.commit()
                return doctor_dashboard()
        finally:
            db_user.close()
            db_doctor.close()
    return render_template('add_field.html', field=field)

@dashboard_bp.route('/edit/<field>', methods=['GET', 'POST'])
def edit_field(field):
    return add_field(field)

@dashboard_bp.route('/add_time_slot', methods=['POST'])
def add_time_slot():
    if 'doctor_email' not in session:
        return redirect(url_for('doctor_bp.doctor_login'))

    email = session.get('doctor_email')
    entry = request.form.get('entry_time')
    exit = request.form.get('exit_time')
    selected_days = request.form.getlist('available_days')

    available_days_str = ','.join(selected_days)
    db = get_doctor_db()

    try:
        
        db.execute("""
            UPDATE doctors 
            SET entry_time = ?, exit_time = ?, available_days = ?
            WHERE doctor_email = ?
        """, (entry, exit, available_days_str, email))
        db.commit()   
        print("Time slot updated successfully.")
    except Exception as e:
        return f"An error occurred: {str(e)}"
    finally:
        db.close()

    return redirect(url_for('dashboard_bp.profile'))

@dashboard_bp.route('/dashboard/prescription', methods=['GET', "POST"])
def prescriptions():
    if 'doctor_email' in session:
        return redirect(url_for('dashboard_bp.add_prescription'))
    elif 'user_email' not in session:
        return redirect(url_for('user_bp.user_login'))

    role = session.get('role')
    user_email = session.get('user_email')
    db_pres = get_prescriptions_db()
    try:
        
        if role == 'user':
            rows = db_pres.execute('SELECT * FROM prescriptions WHERE user_email=?', (user_email,)).fetchall()
        else:
            rows = db_pres.execute('SELECT * FROM prescriptions WHERE doctor_email=?', (session.get('doctor_email'),)).fetchall()
    finally:
        db_pres.commit()
        db_pres.close()

    if not rows:
        return render_template('dashboard.html', content='sections/prescriptions.html', prescriptions=[], role=role)

    prescriptions_data = []
    for pres in rows:
        pres_dict = dict(pres)
        try:
            medicines = json.loads(pres['medicines'])
        except Exception:
            medicines = []

        pres_dict['medicines'] = medicines
        prescriptions_data.append(pres_dict)

    return render_template('dashboard.html', content='sections/prescriptions.html', prescriptions=prescriptions_data, role=role)

@dashboard_bp.route('/add/prescription', methods=['GET', 'POST'])
def add_prescription():
    if request.method == 'POST':
        user_email = request.form.get('user_email')
        disease = request.form.get('disease')
        dosage = request.form.get('dosage')
        notes = request.form.get('notes')

        names = request.form.getlist('medicine_name[]')
        doses = request.form.getlist('dose[]')
        times = request.form.getlist('time[]')

        medicines = []
        for i in range(len(names)):
            if names[i] and doses[i] and times[i]:
                medicines.append({
                    'name': names[i],
                    'dose': doses[i],
                    'time': times[i]
                })

        medicines_json = json.dumps(medicines)

        db = get_prescriptions_db()
        try:
            db.execute('''
                INSERT INTO prescriptions(user_email, doctor_email, disease, medicines, dosage, notes)
                VALUES (?, ?, ?, ?, ?, ?)''',
                       (user_email, session.get('doctor_email'), disease, medicines_json, dosage, notes))
            db.commit()
        finally:
            db.close()

        return redirect(url_for('dashboard_bp.prescriptions'))

    return render_template('dashboard.html', content='sections/add_prescriptions.html')


@dashboard_bp.route('/update_availability', methods=['POST'])
def update_availability():
    if 'doctor_email' not in session:
        return redirect(url_for('doctor_bp.doctor_login'))

    selected_days = request.form.getlist('days')
    days_str = ','.join(selected_days)
    db = get_doctor_db()
    try:
        
        db.execute("UPDATE doctors SET available_days = ? WHERE doctor_email = ?",
                   (days_str, session['doctor_email']))
        db.commit()
    finally:
        db.close()

    return redirect(url_for('dashboard_bp.profile'))


@dashboard_bp.route('/logout')
def logout():
    if session.get('role')=='user':
        session.clear()
        return redirect(url_for('user_bp.user_login'))
    else:
        session.clear()
        return redirect(url_for('doctor_bp.doctor_login'))


@dashboard_bp.route('/account/delete', methods=['GET', 'POST'])
def delete_account():
    """GET: show a confirmation page inside the dashboard layout.
       POST: delete the logged-in user's or doctor's account and related data, then redirect to login.
    """
    role = session.get('role')

    if request.method == 'GET':
        # Render a confirmation section inside the dashboard layout
        return render_template('dashboard.html', content='sections/delete_account.html', section='delete')

    # POST => perform deletion (verify password first)
    try:
        password = request.form.get('password')
        if not password:
            return render_template('dashboard.html', content='sections/delete_account.html', section='delete', error='Please enter your password to confirm.')

        if role == 'user':
            user_email = session.get('user_email')
            if not user_email:
                return redirect(url_for('user_bp.user_login'))

            db_user = get_user_db()
            db_appt = get_appointments_db()
            db_pres = get_prescriptions_db()
            try:
                # Verify password first
                row = db_user.execute('SELECT password FROM users WHERE user_email = ?', (user_email,)).fetchone()
                if row is None:
                    return redirect(url_for('user_bp.user_login'))
                
                stored_hash = row['password']
                if not check_password_hash(stored_hash, password):
                    return render_template('dashboard.html', content='sections/delete_account.html', section='delete', error='Incorrect password. Account not deleted.')
                
                # Password verified — proceed with deletion
                cursor = db_user.execute('DELETE FROM users WHERE user_email = ?', (user_email,))
                deleted_count = cursor.rowcount
                logger.info(f"Deleted {deleted_count} user row(s) for {user_email}")
                
                # Delete related appointments and prescriptions
                db_appt.execute('DELETE FROM appointments WHERE user_email = ?', (user_email,))
                db_pres.execute('DELETE FROM prescriptions WHERE user_email = ?', (user_email,))
                
                # Commit all changes
                db_user.commit()
                db_appt.commit()
                db_pres.commit()
                
                # Verify deletion
                verify_row = db_user.execute('SELECT * FROM users WHERE user_email = ?', (user_email,)).fetchone()
                if verify_row is None:
                    logger.info(f"✓ VERIFIED: User {user_email} successfully deleted from database")
                else:
                    logger.warning(f"✗ WARNING: User {user_email} still exists in database after deletion attempt")
                    
            except Exception as e:
                logger.error(f"✗ ERROR deleting user account {user_email}: {str(e)}", exc_info=True)
                try:
                    db_user.rollback()
                    db_appt.rollback()
                    db_pres.rollback()
                except Exception:
                    pass
                return render_template('dashboard.html', content='sections/delete_account.html', section='delete', error='An error occurred while deleting your account. Please try again.')
            finally:
                db_user.close()
                db_appt.close()
                db_pres.close()

            session.clear()
            return redirect(url_for('user_bp.user_login'))

        elif role == 'doctor':
            doctor_email = session.get('doctor_email')
            if not doctor_email:
                return redirect(url_for('doctor_bp.doctor_login'))

            db_doc = get_doctor_db()
            db_appt = get_appointments_db()
            db_pres = get_prescriptions_db()
            try:
                # Verify password first
                row = db_doc.execute('SELECT password FROM doctors WHERE doctor_email = ?', (doctor_email,)).fetchone()
                if row is None:
                    return redirect(url_for('doctor_bp.doctor_login'))
                
                stored_hash = row['password']
                if not check_password_hash(stored_hash, password):
                    return render_template('dashboard.html', content='sections/delete_account.html', section='delete', error='Incorrect password. Account not deleted.')
                
                # Password verified — proceed with deletion
                cursor = db_doc.execute('DELETE FROM doctors WHERE doctor_email = ?', (doctor_email,))
                deleted_count = cursor.rowcount
                logger.info(f"Deleted {deleted_count} doctor row(s) for {doctor_email}")
                
                # Delete related appointments and prescriptions
                db_appt.execute('DELETE FROM appointments WHERE doctor_email = ?', (doctor_email,))
                db_pres.execute('DELETE FROM prescriptions WHERE doctor_email = ?', (doctor_email,))
                
                # Commit all changes
                db_doc.commit()
                db_appt.commit()
                db_pres.commit()
                
                # Verify deletion
                verify_row = db_doc.execute('SELECT * FROM doctors WHERE doctor_email = ?', (doctor_email,)).fetchone()
                if verify_row is None:
                    logger.info(f"✓ VERIFIED: Doctor {doctor_email} successfully deleted from database")
                else:
                    logger.warning(f"✗ WARNING: Doctor {doctor_email} still exists in database after deletion attempt")
                    
            except Exception as e:
                logger.error(f"✗ ERROR deleting doctor account {doctor_email}: {str(e)}", exc_info=True)
                try:
                    db_doc.rollback()
                    db_appt.rollback()
                    db_pres.rollback()
                except Exception:
                    pass
                return render_template('dashboard.html', content='sections/delete_account.html', section='delete', error='An error occurred while deleting your account. Please try again.')
            finally:
                db_doc.close()
                db_appt.close()
                db_pres.close()

            session.clear()
            return redirect(url_for('doctor_bp.doctor_login'))

        else:
            return redirect(url_for('index_bp.home'))

    except Exception:
        # In case of error, clear session and redirect to home for safety
        try:
            session.clear()
        except Exception:
            pass
        return redirect(url_for('index_bp.home'))

@dashboard_bp.route('/dashboard/appointments')
def show_appointments():
    if "user_email" not in session:
        return redirect(url_for('user_bp.login'))

    user_email = session.get('user_email')
    db = get_appointments_db()
    try:
        
        
        rows = db.execute("SELECT * FROM appointments WHERE user_email = ?", (user_email,)).fetchall()
        
        if not rows:
            return redirect(url_for('consult_bp.consult')) 

        appointments = [
            {
                "doctor_name": row["doctor_name"],
                "date": row["date"],
                "time": row["time"],
                "status": row["status"],
            }
            for row in rows
        ]
    except Exception as e:
        return f"An error occurred: {e}"
    finally:
        db.close()
    return render_template('dashboard.html', content='sections/appointments.html', appointments=appointments)
