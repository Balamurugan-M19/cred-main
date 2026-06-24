import sqlite3
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "contacts.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


@app.route("/contacts", methods=["GET"])
def list_contacts():
    conn = get_db()
    cur = conn.execute("SELECT id, name, email, phone FROM contacts ORDER BY id ASC")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify(rows)


@app.route("/contacts", methods=["POST"])
def create_contact():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()

    if not (name and email and phone):
        return jsonify({"error": "name, email, and phone are required"}), 400

    conn = get_db()
    cur = conn.execute(
        "INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)",
        (name, email, phone),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()

    return jsonify({"id": new_id, "name": name, "email": email, "phone": phone}), 201


@app.route("/contacts/<int:contact_id>", methods=["PUT"])
def update_contact(contact_id: int):
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()

    if not (name and email and phone):
        return jsonify({"error": "name, email, and phone are required"}), 400

    conn = get_db()
    cur = conn.execute(
        "UPDATE contacts SET name = ?, email = ?, phone = ? WHERE id = ?",
        (name, email, phone, contact_id),
    )
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        return jsonify({"error": "Contact not found"}), 404

    return jsonify({"id": contact_id, "name": name, "email": email, "phone": phone})


@app.route("/contacts/<int:contact_id>", methods=["DELETE"])
def delete_contact(contact_id: int):
    conn = get_db()
    cur = conn.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        return jsonify({"error": "Contact not found"}), 404

    return jsonify({"message": "deleted"})


@app.before_request
def ensure_db():
    init_db()


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)

