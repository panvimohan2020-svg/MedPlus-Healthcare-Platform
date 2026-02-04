
from app.__init__ import create_app
from app.database.user.user_db import init_user_db
from app.database.doctor.doctor_db import init_doctor_db
from app.database.prescriptions_db import init_prescriptions_db
from app.database.cards.appointments_db import init_appointments_db
from flask import Flask , g
app = create_app()

with app.app_context():
    init_user_db()
    init_doctor_db()
    init_prescriptions_db()
    init_appointments_db()
    
if __name__ == '__main__':
    app.run(debug=True,use_reloader=False,port=5000)  # Set debug=True for development purposes
