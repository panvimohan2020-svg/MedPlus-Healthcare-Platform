import secrets
from flask_mail  import Message,Mail
from app import mail
from flask import Blueprint,render_template,request,redirect,url_for,session
from app.database.user.user_db import get_user_db
from app.database.doctor.doctor_db import get_doctor_db
from werkzeug.security import generate_password_hash,check_password_hash
import sqlite3

otp_bp=Blueprint('otp_bp',__name__)

def generate_otp():
   
    otp=secrets.randbelow(999999)
    return str(otp).zfill(6)



def send_otp_via_email(receiver_email,otp):
    subject="Your OTP for Registration for MedPlus"
    body=f"Your OTP is : {otp}\nPlease do not share this OTP with anyone.\nThank you for choosing MedPlus!"
    msg=Message(subject,recipients=[receiver_email])
    msg.body=body
    try:
        mail.send(msg)
        return "OTP SENT SUCCESSFULLY"
    except Exception as e:
        print(f"Error occured while sending email :{e}")


    
@otp_bp.route('/verify-otp',methods=['GET','POST'])
def verify_otp():
    print('request method:',request.method)
    
    password=str(session.get('password'))
    name=session.get('name')
    
    if request.method=='POST':
        
        print("session otp:",session.get('otp'))
        entered_otp=request.form.get('otp')
        print("entered otp:",entered_otp )
        if entered_otp==session.get('otp'):
            try:
                if session.get('role')=='user':
                    email=session.get('user_email')
                    hashed_password=generate_password_hash(password)
                    
                    db=get_user_db()
                    
                    try:
                        db.execute("INSERT INTO users (user_name , user_email , password) VALUES(?,?,?)",(name,email,hashed_password))                # Here you would typically save the user to a database
                        db.commit()
                        session.pop('otp',None) 
                        session.pop('name',None)  
                        print("entered login page!")
                        return redirect(url_for('user_bp.user_login'))
                    except sqlite3.IntegrityError as e:
                        if "UNIQUE constraint failed :users.user_email" in str(e):
                            message="This email already exists!"
                        else:
                            message="An error occured :"+str(e)+"error"
                        return redirect(url_for('user_bp.user_register',message=message))
                elif session.get('role')=='doctor':
                    email=session.get('doctor_email')
                    hashed_password=generate_password_hash(password)
                    
                    db=get_doctor_db()
                    try:
                        db.execute("INSERT INTO doctors (doctor_name , doctor_email , password) VALUES(?,?,?)",(name,email,hashed_password))                # Here you would typically save the user to a database
                        db.commit()
                        session.pop('otp',None) 
                        session.pop('name',None)
                        return redirect(url_for('doctor_bp.doctor_login'))
                    except sqlite3.IntegrityError as e:
                        if "UNIQUE constraint failed :doctors.doctor_email" in str(e):
                            message="This email already exists!"
                        else:
                            message="An error occured :"+str(e)+"error"
                        return redirect(url_for('doctor_bp.doctor_register',message=message))
            except Exception as e:
                print(f"An error occured :",str(e),"error")

  
    return render_template('verify_otp.html')