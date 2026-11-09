"""
Tiny sample web app for Week 1 threat modeling.
You will NOT exploit this in Week 1 — you will draw a data-flow diagram
and apply STRIDE to its components (web client, app, SQLite DB, /upload).
"""
from flask import Flask, request, jsonify, send_from_directory, abort
import sqlite3, os, re, uuid

app = Flask(__name__)
DB = "notes.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXT = {".txt", ".png", ".jpg", ".jpeg", ".pdf"}
SAFE_NAME = re.compile(r"[0-9a-f]{32}\.(txt|png|jpg|jpeg|pdf)")

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
    con.commit(); con.close()

@app.route("/notes", methods=["GET", "POST"])
def notes():
    con = sqlite3.connect(DB)
    if request.method == "POST":
        owner = request.json.get("owner", "anon")
        body = request.json.get("body", "")
        con.execute("INSERT INTO notes (owner, body) VALUES (?, ?)", (owner, body))
        con.commit()
    rows = con.execute("SELECT id, owner, body FROM notes").fetchall()
    con.close()
    return jsonify(rows)

@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if f is None or not f.filename:
        return {"error": "no file"}, 400
    # reject any client name that is not a plain file name (../, /, \\)
    if os.path.basename(f.filename.replace("\\", "/")) != f.filename:
        return {"error": "invalid filename"}, 400
    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in ALLOWED_EXT:
        return {"error": "file type not allowed"}, 400
    # the client's name never becomes a path: store under a server-generated name
    stored = uuid.uuid4().hex + ext
    f.save(os.path.join(UPLOAD_DIR, stored))
    return {"saved": stored}

@app.route("/files/<name>")
def files(name):
    if not SAFE_NAME.fullmatch(name):
        abort(404)
    return send_from_directory(UPLOAD_DIR, name)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)