import os

import psycopg
from psycopg.rows import dict_row
from flask import request

from app import app  # reuse the Flask app from part 1 (app.py)


def get_db():
    # Docker Compose gives the app DATABASE_URL (see compose.yaml)
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)


# Create the table when the app starts (only if it does not exist yet)
with get_db() as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, text TEXT NOT NULL)")


# CREATE: add a new note
@app.post("/notes")
def create_note():
    text = request.json["text"]
    with get_db() as conn:
        note = conn.execute("INSERT INTO notes (text) VALUES (%s) RETURNING *", (text,)).fetchone()
    return note, 201


# READ: get all notes
@app.get("/notes")
def list_notes():
    with get_db() as conn:
        notes = conn.execute("SELECT * FROM notes ORDER BY id").fetchall()
    return notes


# READ: get one note
@app.get("/notes/<int:note_id>")
def get_note(note_id):
    with get_db() as conn:
        note = conn.execute("SELECT * FROM notes WHERE id = %s", (note_id,)).fetchone()
    if note is None:
        return {"error": "Note not found"}, 404
    return note


# UPDATE: change the text of a note
@app.put("/notes/<int:note_id>")
def update_note(note_id):
    text = request.json["text"]
    with get_db() as conn:
        note = conn.execute("UPDATE notes SET text = %s WHERE id = %s RETURNING *", (text, note_id)).fetchone()
    if note is None:
        return {"error": "Note not found"}, 404
    return note


# DELETE: remove a note
@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    with get_db() as conn:
        note = conn.execute("DELETE FROM notes WHERE id = %s RETURNING *", (note_id,)).fetchone()
    if note is None:
        return {"error": "Note not found"}, 404
    return {"message": f"Note {note_id} deleted"}


# UI: a web page to create, read, update and delete notes (static/notes.html)
@app.get("/ui")
def notes_page():
    return app.send_static_file("notes.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

