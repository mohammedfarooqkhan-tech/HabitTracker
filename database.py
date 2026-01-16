import sqlite3

# Connect to SQLite database (creates file if it doesn't exist)
conn = sqlite3.connect('habits.db', check_same_thread=False)
c = conn.cursor()

# Create table if it doesn't exist
c.execute('''
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    done INTEGER DEFAULT 0
)
''')
conn.commit()
