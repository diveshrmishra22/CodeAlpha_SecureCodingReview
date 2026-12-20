import ipaddress
import os
import sqlite3
import subprocess
from flask import Flask, request
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# Fix 1: Load secret from environment variable with a safe fallback only for local testing
app.config["SECRET_KEY"] = os.environ.get("APP_SECRET_KEY", os.urandom(32).hex())


def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT)")
    # Fix 2: Strong salted password hashing (Werkzeug PBKDF2/scrypt)
    demo_hash = generate_password_hash("Admin@123")
    cur.execute(
        "INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)",
        ("admin", demo_hash),
    )
    conn.commit()
    conn.close()


@app.route("/login", methods=["POST"])
def login():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    if not username or not password:
        return "Invalid credentials", 400

    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    # Fix 3: Parameterized query prevents SQL injection
    cur.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()

    if row and check_password_hash(row[0], password):
        return "Logged in"
    return "Invalid credentials", 401


@app.route("/ping")
def ping():
    host = (request.args.get("host") or "127.0.0.1").strip()
    # Fix 4: Strict IP validation + argument list (no shell)
    try:
        validated_ip = str(ipaddress.ip_address(host))
    except ValueError:
        return "Invalid IP address", 400

    result = subprocess.run(
        ["ping", "-n", "1", validated_ip],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    return f"<pre>{result.stdout}</pre>"


if __name__ == "__main__":
    init_db()
    # Fix 5: Disable debug mode
    app.run(host="127.0.0.1", port=5000, debug=False)