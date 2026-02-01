import json
import sqlite3

DB_NAME = "rates.db"
def connect_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                base TEXT UNIQUE,
                rates TEXT,
                last_updated TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_rates(rows):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO rates (base, rates, last_updated) VALUES (?,?,?)
    """,rows)
    conn.commit()
    conn.close()

def get_rates(base):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM rates WHERE base = ?
    """,(base,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return row
    data = {
        "base_code": row[1],
        "conversion_rates": json.loads(row[2]),
        "time_last_update_utc": row[3]
        }
    return data