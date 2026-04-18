import os
import sqlite3
from pathlib import Path

from flask import Flask, g, render_template, request

app = Flask(__name__)
DATABASE = Path(os.environ.get("DATABASE_PATH", "applications.db"))


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            telegram TEXT,
            email TEXT,
            message TEXT,
            course_type TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()
    db.close()


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    form_data = {
        "full_name": request.form.get("full_name", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "telegram": request.form.get("telegram", "").strip(),
        "email": request.form.get("email", "").strip(),
        "message": request.form.get("message", "").strip(),
        "course_type": request.form.get("course_type", "").strip(),
    }

    db = get_db()
    db.execute(
        """
        INSERT INTO applications (full_name, phone, telegram, email, message, course_type)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            form_data["full_name"],
            form_data["phone"],
            form_data["telegram"],
            form_data["email"],
            form_data["message"],
            form_data["course_type"],
        ),
    )
    db.commit()

    return render_template("success.html", form_data=form_data)


@app.route("/admin")
def admin():
    db = get_db()
    applications = db.execute(
        """
        SELECT id, full_name, phone, telegram, email, message, course_type, created_at
        FROM applications
        ORDER BY id DESC
        """
    ).fetchall()
    return render_template("admin.html", applications=applications)


init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
    #f123
