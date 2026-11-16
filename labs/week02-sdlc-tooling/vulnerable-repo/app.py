"""
Week 2 - remediated version of the deliberately insecure sample.
"""
import os
import sqlite3
import subprocess
import ipaddress

import bcrypt
from flask import Flask, request

app = Flask(__name__)

# CWE-798 fix: secrets come from the environment, not from source code
AWS_SECRET_ACCESS_KEY = os.environ["AWS_SECRET_ACCESS_KEY"]
DB_PASSWORD = os.environ["DB_PASSWORD"]


@app.route("/user")
def user():
    name = request.args.get("name", "")
    con = sqlite3.connect("app.db")
    # CWE-89 fix: parameterized query, user input is never part of the SQL text
    return str(con.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall())


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # CWE-78 fix: validate the input, then pass an argument list with no shell
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return "invalid host", 400
    return subprocess.run(
        ["ping", "-c", "1", host], capture_output=True, timeout=5, check=False
    ).stdout


def store_password(pw):
    # CWE-327 fix: salted, slow hash (bcrypt) instead of md5
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt())


def check_password(pw, hashed):
    return bcrypt.checkpw(pw.encode(), hashed)


if __name__ == "__main__":
    app.run(debug=False)  # CWE-489 fix