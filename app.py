from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# create database
def init_db():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            name TEXT
        )
    ''')
    try:
        cursor.execute("ALTER TABLE tasks ADD COLUMN done INTEGER DEFAULT 0")
    except:
        pass
    try:
        cursor.execute("ALTER TABLE tasks ADD COLUMN created_at TEXT")
    except:
        pass

    conn.commit()
    conn.close()

init_db()
@app.route('/', methods=['GET', 'POST'])
def home():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        task = request.form.get('task')
        if task:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")

            cursor.execute(
                'INSERT INTO tasks (name, created_at) VALUES (?, ?)',
                (task, now)
            )
            conn.commit()

    # 🔍 SEARCH LOGIC ADDED
    search = request.args.get('search')

    if search:
        cursor.execute("SELECT * FROM tasks WHERE name LIKE ?", ('%' + search + '%',))
    else:
        cursor.execute('SELECT * FROM tasks')

    tasks = cursor.fetchall()
    conn.close()

    return render_template('index.html', tasks=tasks)

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM tasks WHERE id=?', (id,))
    conn.commit()
    conn.close()

    return redirect('/')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        updated_task = request.form.get('task')
        cursor.execute('UPDATE tasks SET name=? WHERE id=?', (updated_task, id))
        conn.commit()
        conn.close()
        return redirect('/')

    cursor.execute('SELECT * FROM tasks WHERE id=?', (id,))
    task = cursor.fetchone()
    conn.close()

    return render_template('edit.html', task=task)
@app.route('/done/<int:id>')
def done(id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()

    # 🔄 Toggle logic
    cursor.execute('SELECT done FROM tasks WHERE id=?', (id,))
    current = cursor.fetchone()[0]

    if current == 0:
        cursor.execute('UPDATE tasks SET done = 1 WHERE id=?', (id,))
    else:
        cursor.execute('UPDATE tasks SET done = 0 WHERE id=?', (id,))

    conn.commit()
    conn.close()

    return redirect('/')


# 🚨 VERY IMPORTANT (this was missing in your code)
if __name__ == "__main__":
    app.run(debug=True)