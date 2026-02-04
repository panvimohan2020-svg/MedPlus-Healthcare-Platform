import sqlite3
from flask import g
from myenv.instance.config import APPOINTMENTS_DB

def get_appointments_db():
    db=getattr(g,'appointments_db',None)
    
    if db is None:
        db=g.appointments_db=sqlite3.connect(APPOINTMENTS_DB,check_same_thread=False)
        db.row_factory=sqlite3.Row
    return db
    



def close_appointments_db(e=None):
    db=g.pop('db',None)
    if db is not None:
        db.close
    
def init_appointments_db():
    with sqlite3.connect(APPOINTMENTS_DB,check_same_thread=False) as db:
        db.execute('PRAGMA jounal_mode=WAL') 
        db.execute('''CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        appointment_id TEXT UNIQUE,
        user_email TEXT,
        doctor_email TEXT,
        doctor_name TEXT,
        date DATE,
        time TEXT,
        status TEXT DEFAULT 'Pending',
        meet_link TEXT,
        remainder_sent INT
        );''')

        
        

