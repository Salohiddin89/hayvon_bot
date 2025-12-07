import sqlite3


def init_db():
    conn = sqlite3.connect("pet_tashkent.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            type TEXT,
            age TEXT,
            breed TEXT,
            price INTEGER,
            username TEXT,
            phone TEXT,
            photo TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()



