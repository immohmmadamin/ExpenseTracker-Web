from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)

# Database setup
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            amount REAL,
            category TEXT,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()

# Home page
@app.route("/")
def index():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
    expenses = cursor.fetchall()
    conn.close()
    return render_template("index.html", expenses=expenses)

# Add expense
@app.route("/add", methods=["GET", "POST"])
def add_expense():
    if request.method == "POST":
        amount = float(request.form["amount"])
        category = request.form["category"]
        description = request.form["description"]
        date = datetime.now().strftime("%Y-%m-%d")

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO expenses (date, amount, category, description) VALUES (?, ?, ?, ?)",
            (date, amount, category, description)
        )
        conn.commit()
        conn.close()
        return redirect("/")
    return render_template("add.html")

# Monthly + category summary
@app.route("/summary")
def summary():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT date, amount, category FROM expenses")
    data = cursor.fetchall()
    conn.close()

    monthly = defaultdict(float)
    category_summary = defaultdict(float)
    for row in data:
        month = row[0][:7]
        monthly[month] += row[1]
        category_summary[row[2]] += row[1]

    return render_template("summary.html", monthly=monthly, category_summary=category_summary)

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
