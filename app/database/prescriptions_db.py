import sqlite3
from flask import g
from myenv.instance.config import PRESCRIPTIONS_DB
import os

def get_prescriptions_db():
    db=getattr(g,'prescriptions_db',None)
    
    if db is None:
        abs_path=os.path.abspath(PRESCRIPTIONS_DB)
        print("using prescriptions db from: ",abs_path)
        db=g.prescriptions_db=sqlite3.connect(PRESCRIPTIONS_DB,check_same_thread=False)
        
        db.row_factory=sqlite3.Row
    return db

def close_prescriptions_db(e=None):
    db=g.pop('prescriptions_db',None)
    if db is not None:
        db.close
    

def init_prescriptions_db():
    with sqlite3.connect(PRESCRIPTIONS_DB,check_same_thread=False) as db:
        db.execute('PRAGMA jounal_mode=WAL;') 
        db.execute('''CREATE TABLE IF NOT EXISTS prescriptions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT  NOT NULL,
        doctor_email TEXT  NOT NULL,
        medicines TEXT NOT NULL,
        disease TEXT NOT NULL,
        dosage TEXT,
        notes TEXT,
        date TEXT DEFAULT CURRENT_DATE,
        FOREIGN KEY(user_email)REFERENCES users(email),
        FOREIGN KEY(doctor_email)REFERENCES doctors(email)
        )
        ''')