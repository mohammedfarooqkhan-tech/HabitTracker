import sqlite3
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------- DATABASE ----------------
DB_FILE = 'habits.db'

# Check if DB exists
db_exists = os.path.exists(DB_FILE)

conn = sqlite3.connect(DB_FILE, check_same_thread=False)
c = conn.cursor()

# Create tables if they don't exist
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT NOT NULL,
    done INTEGER DEFAULT 0
)
""")

conn.commit()

# ---------------- ROUTES ----------------

@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')
    user_id = session['user_id']

    c.execute('SELECT id, name, done FROM habits WHERE user_id=?', (user_id,))
    rows = c.fetchall()

    habits = [{'id': row[0], 'name': row[1], 'done': bool(row[2])} for row in rows]

    total = len(habits)
    completed = sum(1 for h in habits if h['done'])
    progress = int((completed / total) * 100) if total > 0 else 0

    return render_template('index.html', habits=habits, progress=progress)

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        try:
            c.execute('INSERT INTO users (username, password) VALUES (?, ?)',
                      (username, hashed_password))
            conn.commit()
            return redirect('/login')
        except sqlite3.IntegrityError:
            error = "Username already exists"

    return render_template('register.html', error=error)

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        c.execute('SELECT id, password FROM users WHERE username=?', (username,))
        user = c.fetchone()

        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            return redirect('/')
        else:
            error = "Invalid username or password"

    return render_template('login.html', error=error)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ---------------- ADD HABIT ----------------
@app.route('/add', methods=['POST'])
def add_habit():
    if 'user_id' not in session:
        return redirect('/login')
    habit_name = request.form.get('habit_name')
    if habit_name:
        c.execute('INSERT INTO habits (user_id, name) VALUES (?, ?)',
                  (session['user_id'], habit_name))
        conn.commit()
    return redirect('/')

# ---------------- TOGGLE HABIT ----------------
@app.route('/toggle/<int:habit_id>', methods=['POST'])
def toggle_habit(habit_id):
    if 'user_id' not in session:
        return redirect('/login')
    c.execute('SELECT done FROM habits WHERE id=? AND user_id=?',
              (habit_id, session['user_id']))
    row = c.fetchone()
    if row:
        new_status = 0 if row[0] == 1 else 1
        c.execute('UPDATE habits SET done=? WHERE id=?', (new_status, habit_id))
        conn.commit()
    return redirect('/')

# ---------------- DELETE HABIT ----------------
@app.route('/delete/<int:habit_id>', methods=['POST'])
def delete_habit(habit_id):
    if 'user_id' not in session:
        return redirect('/login')
    c.execute('DELETE FROM habits WHERE id=? AND user_id=?',
              (habit_id, session['user_id']))
    conn.commit()
    return redirect('/')

# ---------------- RUN APP ----------------
if __name__ == '__main__':
    # 0.0.0.0 makes it accessible on Render, PORT comes from Render
    import os
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)), debug=True)

