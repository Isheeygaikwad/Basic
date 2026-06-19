from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flasgger import Swagger
import sqlite3
from pathlib import Path

app = Flask(__name__)
CORS(app)
swagger = Swagger(app)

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

@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks
    ---
    responses:
      200:
        description: A list of all tasks
    """
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('SELECT * FROM tasks')
    rows = c.fetchall()
    conn.close()
    tasks = [{'id': r[0], 'text': r[1], 'done': bool(r[2]), 'due_date': r[3]} for r in rows]
    return jsonify(tasks)

@app.route('/tasks', methods=['POST'])
def add_task():
    """Add a new task
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            text:
              type: string
              example: "Buy groceries"
            due_date:
              type: string
              example: "2026-06-25"
    responses:
      200:
        description: The newly created task
    """
    data = request.json
    due_date = data.get('due_date', None)
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('INSERT INTO tasks (text, due_date) VALUES (?, ?)', (data['text'], due_date))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return jsonify({'id': new_id, 'text': data['text'], 'done': False, 'due_date': due_date})

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def toggle_task(task_id):
    """Toggle a task's done status
    ---
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Success
    """
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('SELECT done FROM tasks WHERE id = ?', (task_id,))
    current = c.fetchone()[0]
    new_done = 0 if current else 1
    c.execute('UPDATE tasks SET done = ? WHERE id = ?', (new_done, task_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/tasks/<int:task_id>', methods=['PATCH'])
def edit_task(task_id):
    """Edit a task's text or due date
    ---
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            text:
              type: string
              example: "Updated task text"
            due_date:
              type: string
              example: "2026-06-30"
    responses:
      200:
        description: Success
    """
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

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task
    ---
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Success
    """
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)