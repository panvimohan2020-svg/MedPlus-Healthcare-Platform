import sqlite3
from flask import g
from myenv.instance.config import DOCTOR_DB

def get_doctor_db():
    db=getattr(g,'doctor_db',None)
    if db is None:
        db=g.doctor_db=sqlite3.connect(DOCTOR_DB,check_same_thread=False)
        db.row_factory=sqlite3.Row
    return db


def close_doctor_db(e=None):
    db=g.pop('db',None)
    if db is not None:
        db.close
    
def init_doctor_db():
    with sqlite3.connect(DOCTOR_DB,check_same_thread=False) as db:
        db.execute('PRAGMA jounal_mode=WAL;') 
        db.execute('''CREATE TABLE IF NOT EXISTS doctors(
            doctor_email  TEXT UNIQUE PRIMARY KEY ,
            doctor_name TEXT ,
            password TEXT ,
            phone_number INTEGER,
            sex TEXT ,
            DOB DATE ,
            blood_group TEXT ,
            address TEXT,
            available_days TEXT,
            entry_time TEXT ,
            exit_time TEXT 
         );''')
        
        

