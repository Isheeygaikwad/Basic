from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
from pathlib import Path

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent


def init_db():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            done INTEGER DEFAULT 0,
            due_date TEXT
        )
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'index.html')


# GET all tasks
@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('SELECT * FROM tasks')
    rows = c.fetchall()
    conn.close()
    tasks = [{'id': r[0], 'text': r[1], 'done': bool(r[2]), 'due_date': r[3]} for r in rows]
    return jsonify(tasks)


# ADD a new task
@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.json
    due_date = data.get('due_date', None)
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('INSERT INTO tasks (text, due_date) VALUES (?, ?)', (data['text'], due_date))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return jsonify({'id': new_id, 'text': data['text'], 'done': False, 'due_date': due_date})


# TOGGLE done/undone
@app.route('/tasks/<int:task_id>', methods=['PUT'])
def toggle_task(task_id):
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('SELECT done FROM tasks WHERE id = ?', (task_id,))
    current = c.fetchone()[0]
    new_done = 0 if current else 1
    c.execute('UPDATE tasks SET done = ? WHERE id = ?', (new_done, task_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


# EDIT a task's text and/or due date
@app.route('/tasks/<int:task_id>', methods=['PATCH'])
def edit_task(task_id):
    data = request.json
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    if 'text' in data:
        c.execute('UPDATE tasks SET text = ? WHERE id = ?', (data['text'], task_id))
    if 'due_date' in data:
        c.execute('UPDATE tasks SET due_date = ? WHERE id = ?', (data['due_date'], task_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


# DELETE a task
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


if __name__ == '__main__':
    init_db()
    app.run(debug=True)