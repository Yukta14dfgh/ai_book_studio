from flask import Flask, render_template, request, jsonify, redirect
import sqlite3
import requests

app = Flask(__name__)

# ---------------- DATABASE ---------------- #

def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS chapters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ---------------- #

@app.route('/')
def home():
    return render_template('editor.html')

# ---------------- SAVE CHAPTER ---------------- #

@app.route('/save', methods=['POST'])
def save():
    data = request.json
    title = data.get('title', '')
    content = data.get('content', '')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("INSERT INTO chapters (title, content) VALUES (?, ?)", (title, content))

    conn.commit()
    conn.close()

    return jsonify({"message": "Saved successfully!"})

# ---------------- VIEW CHAPTERS ---------------- #

@app.route('/chapters')
def chapters():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM chapters")
    data = cur.fetchall()

    conn.close()

    return render_template('chapters.html', chapters=data)

# ---------------- DELETE ---------------- #

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("DELETE FROM chapters WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/chapters')

# ---------------- EDIT ---------------- #

@app.route('/edit/<int:id>')
def edit(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM chapters WHERE id=?", (id,))
    chapter = cur.fetchone()

    conn.close()

    return render_template('edit.html', chapter=chapter)


@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    title = request.form['title']
    content = request.form['content']

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute(
        "UPDATE chapters SET title=?, content=? WHERE id=?",
        (title, content, id)
    )

    conn.commit()
    conn.close()

    return redirect('/chapters')

# ---------------- AI (EDITOR TOOLS) ---------------- #

@app.route('/ai', methods=['POST'])
def ai():
    data = request.json
    text = data.get('text', '')
    task_type = data.get('type', 'grammar')

    if task_type == "improve":
        prompt = "Improve this writing:\n" + text
    elif task_type == "continue":
        prompt = "Continue this story:\n" + text
    else:
        prompt = "Fix grammar:\n" + text

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "tinyllama",
            "prompt": prompt,
            "stream": False
        }
    )

    result = response.json()
    return jsonify({"response": result.get("response", "")})

# ---------------- CHATBOT ---------------- #

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_msg = data.get('message', '')

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "tinyllama",
            "prompt": "You are a helpful book writing assistant.\nUser: " + user_msg,
            "stream": False
        }
    )

    result = response.json()
    return jsonify({"reply": result.get("response", "")})

# ---------------- RUN ---------------- #

if __name__ == '__main__':
    app.run(debug=True)