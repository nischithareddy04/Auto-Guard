import os
import sqlite3
from datetime import datetime, date
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from chatbot import ask_groq
from agents import run_agent

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-this-for-production")
DB_PATH = os.getenv("DATABASE_PATH", "instance/autoguard.db")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Other',
            amount REAL NOT NULL DEFAULT 0,
            billing_cycle TEXT NOT NULL DEFAULT 'Monthly',
            next_payment TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

def get_subscriptions():
    with db() as conn:
        rows = conn.execute("SELECT * FROM subscriptions ORDER BY next_payment").fetchall()
    return [dict(r) for r in rows]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/subscriptions", methods=["GET", "POST"])
def subscriptions_api():
    if request.method == "GET":
        return jsonify(get_subscriptions())
    data = request.get_json(silent=True) or {}
    required = ["name", "amount", "next_payment"]
    if any(not str(data.get(k, "")).strip() for k in required):
        return jsonify(error="Please provide a name, amount and next payment date."), 400
    try:
        amount = float(data["amount"])
        if amount < 0:
            raise ValueError()
        datetime.strptime(data["next_payment"], "%Y-%m-%d")
    except (ValueError, TypeError):
        return jsonify(error="Enter a valid non-negative amount and date."), 400
    with db() as conn:
        cur = conn.execute("""
            INSERT INTO subscriptions(name, category, amount, billing_cycle, next_payment, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["name"].strip(), data.get("category", "Other"),
            amount, data.get("billing_cycle", "Monthly"),
            data["next_payment"], data.get("status", "Active"),
            data.get("notes", "")
        ))
        new_id = cur.lastrowid
    return jsonify(id=new_id, message="Subscription added."), 201

@app.route("/api/subscriptions/<int:item_id>", methods=["PUT", "DELETE"])
def subscription_item(item_id):
    if request.method == "DELETE":
        with db() as conn:
            conn.execute("DELETE FROM subscriptions WHERE id=?", (item_id,))
        return jsonify(message="Subscription deleted.")
    data = request.get_json(silent=True) or {}
    try:
        amount = float(data["amount"])
        datetime.strptime(data["next_payment"], "%Y-%m-%d")
    except (KeyError, ValueError, TypeError):
        return jsonify(error="Invalid amount or date."), 400
    with db() as conn:
        conn.execute("""
            UPDATE subscriptions SET name=?, category=?, amount=?, billing_cycle=?,
            next_payment=?, status=?, notes=? WHERE id=?
        """, (data["name"], data.get("category", "Other"), amount,
              data.get("billing_cycle", "Monthly"), data["next_payment"],
              data.get("status", "Active"), data.get("notes", ""), item_id))
    return jsonify(message="Subscription updated.")

@app.route("/api/assistant", methods=["POST"])
def assistant():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()
    if not question:
        return jsonify(error="Type a question first."), 400
    if len(question) > 1200:
        return jsonify(error="Please keep your question under 1200 characters."), 400
    rows = get_subscriptions()
    context = "\n".join(
        f"- {r['name']}: Rs {r['amount']:.2f}, {r['billing_cycle']}, due {r['next_payment']}, {r['status']}"
        for r in rows
    ) or "No subscriptions have been added yet."
    try:
        answer = ask_groq(question, context)
        return jsonify(answer=answer, mode="groq")
    except Exception as exc:
        # App remains usable even when no API key/network is available.
        return jsonify(answer=local_answer(question, rows), mode="local",
                       notice="Groq is not available. Showing a basic local response.")

@app.route("/api/agent/<agent_name>", methods=["POST"])
def agent_api(agent_name):
    if agent_name not in {"monitor", "spending", "recommend"}:
        return jsonify(error="Unknown agent."), 404
    return jsonify(result=run_agent(agent_name, get_subscriptions()))

def local_answer(question, rows):
    total = sum(float(r["amount"]) for r in rows if r["status"] == "Active")
    return (f"I can help with your AutoGuard data. You currently have {len(rows)} "
            f"subscriptions and the sum of their listed amounts is Rs {total:.2f}. "
            "Add a Groq API key in your .env file to enable AI-powered answers.")

@app.route("/api/health")
def health():
    return jsonify(status="ok", groq_configured=bool(os.getenv("GROQ_API_KEY")))

init_db()
if __name__ == "__main__":
    app.run(debug=True)
