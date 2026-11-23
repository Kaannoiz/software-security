import sqlite3
from flask import Flask, request

app = Flask(__name__)

con = sqlite3.connect(":memory:", check_same_thread=False)
con.execute("create table users(id integer, name text)")
con.execute("insert into users values (1,'alice'),(2,'bob')")

@app.route("/user")
def user():
    name = request.args.get("name", "")
    q = "SELECT * FROM users WHERE name = '%s'" % name
    return str(con.execute(q).fetchall())

if __name__ == "__main__":
    app.run()