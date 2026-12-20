import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.sqlite")

app = Flask(__name__)


def get_db():
    """Open one connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Delete the database if it exists, then recreate it."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    patients = get_db().execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    return render_template("index.html", patients=patients)


@app.route("/save", methods=["POST"])
def save():
    name = request.form.get("name", "").strip()
    if name:
        db = get_db()
        db.execute("INSERT INTO patients (name) VALUES (?)", (name,))
        db.commit()
    return redirect(url_for("index"))


@app.route("/update/<int:patient_id>", methods=["POST"])
def update(patient_id):
    name = request.form.get("name", "").strip()
    if name:
        db = get_db()
        db.execute("UPDATE patients SET name = ? WHERE id = ?", (name, patient_id))
        db.commit()
    return