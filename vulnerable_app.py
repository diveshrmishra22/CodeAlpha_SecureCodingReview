import hashlib
import os
import sqlite3
from flask import Flask, request

app = Flask(__name__)

# Flaw 1: Hardcoded secret key
app.config["SECRET_KEY"] = "hardcoded-dev-secret-123"


def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password_hash TEXT)")
    # Flaw 2: Weak hashing algorithm (MD5 without salt)
    demo_hash = hashlib.md5(b"Admin@123").hexdigest()
    cur.execute("INSERT OR IGNORE INTO users VALUES ('admin', ?)", (demo_hash,))
    conn.commit()
    conn.close()


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    pw_hash = hashlib.md5(password.encode()).hexdigest()

    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    # Flaw 3: SQL Injection via string formatting
    query = f"SELECT * FROM users WHERE username = '{username}' AND password_hash = '{pw_hash}'"
    cur.execute(query)
    user = cur.fetchone()
    conn.close()

    return "Logged in" if user else "Invalid credentials"


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # Flaw 4: OS Command Injection via shell execution
    output = os.popen(f"ping -n 1 {host}").read()
    return f"<pre>{output}</pre>"


if __name__ == "__main__":
    init_db()
    # Flaw 5: Debug mode enabled in app startup
    app.run(host="127.0.0.1", port=5000, debug=True)