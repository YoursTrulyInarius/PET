import sqlite3, os
from datetime import datetime

DB_FILE = "expenses.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row   # dict-like rows
    return conn

def init_db():
    if os.path.exists(DB_FILE):
        return
    with get_connection() as con:
        con.execute("""
            CREATE TABLE expenses(
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                amount     REAL    NOT NULL,
                category   TEXT    NOT NULL,
                desc       TEXT,
                date       TEXT    NOT NULL
            )
        """)

def add_expense(amount, category, desc, date):
    with get_connection() as con:
        con.execute("INSERT INTO expenses(amount,category,desc,date) VALUES(?,?,?,?)",
                    (amount, category, desc, date))

def fetch_month(year_month: str):   # yyyy-mm
    with get_connection() as con:
        return con.execute(
            "SELECT * FROM expenses WHERE strftime('%Y-%m',date)=? ORDER BY date DESC",
            (year_month,)
        ).fetchall()

def delete_expense(eid):
    with get_connection() as con:
        con.execute("DELETE FROM expenses WHERE id=?", (eid,))

def update_expense(eid, amount, category, desc, date):
    with get_connection() as con:
        con.execute("""UPDATE expenses
                       SET amount=?, category=?, desc=?, date=?
                       WHERE id=?""",
                    (amount, category, desc, date, eid))