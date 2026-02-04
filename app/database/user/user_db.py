import sqlite3
from flask import g
from myenv.instance.config import USER_DB

def get_user_db():
    db=getattr(g,'user_db',None)
    if db is None:
        db=g.user_db=sqlite3.connect(USER_DB,check_same_thread=False)
        db.row_factory=sqlite3.Row
    return db


def close_user_db(e=None):
    db=g.pop('db',None)
    if db is not None:
        db.close
    
def init_user_db():
    with sqlite3.connect(USER_DB,check_same_thread=False) as db:
        db.execute('PRAGMA jounal_mode=WAL;') 
        db.execute('''CREATE TABLE IF NOT EXISTS users(
            user_email TEXT PRIMARY KEY NOT NULL,
            user_name TEXT NOT NULL,
            password TEXT NOT NULL,
            phone_number INTEGER,
            sex TEXT ,
            DOB DATE ,
            blood_group TEXT ,
            address TEXT 
         )''')
        

