import os

SECRET_KEY='medplus@2025'
BASE_DIR=os.path.abspath(os.path.dirname(__file__))

USER_DB=os.path.join(BASE_DIR,'user.db')
DOCTOR_DB=os.path.join(BASE_DIR,'doctor.db')
PRESCRIPTIONS_DB=os.path.join(BASE_DIR,'prescriptions.db')
APPOINTMENTS_DB= os.path.join(BASE_DIR,'appointments.db')

IMAGE_FOLDER='..static/images'
