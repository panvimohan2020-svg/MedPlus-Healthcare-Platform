from flask import Blueprint, render_template, request, redirect, url_for,flash, session
from app.database.user.user_db import get_user_db
from werkzeug.security import generate_password_hash,check_password_hash
import sqlite3
from .otp_handling import send_otp_via_email,generate_otp,verify_otp

user_bp = Blueprint('user_bp', __name__)                                        



@user_bp.route('/user_login', methods=['GET', 'POST'])
def user_login():
    message = ""
    print("User login route hit!")
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        db = get_user_db()
        try:
            user = db.execute("SELECT * FROM users WHERE user_email = ?", (email,)).fetchone()
            
            if user and check_password_hash(user['password'], str(password)):
                session['user_email'] = user['user_email']
                session['role'] = 'user'
                return redirect(url_for('index_bp.home'))
            else:
                message = "Invalid user credentials"
        finally:
            db.close()
        
        return render_template('user/user_login.html', message=message)
    
    return render_template('user/user_login.html')

@user_bp.route('/register', methods=['GET', 'POST'])
def user_register():
    message=""
    if request.method == 'POST':
        email = request.form['email']
        name=request.form['username']
        password = request.form['password']
        confirm_password=request.form['confirm_password']
        db=get_user_db()
        try:

            
            db.row_factory=sqlite3.Row
            user=db.execute("SELECT * FROM users WHERE user_email=?",(email,)).fetchone()
            if user is None:
                if confirm_password==password :
                    if len(password)>=8:
                        otp=generate_otp()
                        send_otp_via_email(email,otp)
                        session['otp']=otp
                        session['name']=name
                        session['password']=password
                        session['user_email']=email
                        session['role']='user'
                        return redirect(url_for('otp_bp.verify_otp'))
                    else :
                        message="Enter password of atleast  8 characters"
                else :            
                    message="Enter maching passwords!"
            else:
                message="This email already exists!"
        finally:
            db.commit()
            db.close()    
    return render_template('user/user_register.html',message=message)


    



