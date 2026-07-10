import os
import sqlite3
from datetime import datetime
from functools import wraps

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "quiz-secret-key-change-in-production")

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    """Open a new database connection for the current request."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    """Close database connection when request ends."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables and insert sample questions if database is empty."""
    db = get_db()
    cursor = db.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_option TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            percentage REAL NOT NULL,
            submitted_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
    """)

    cursor.execute("SELECT COUNT(*) FROM questions")
    if cursor.fetchone()[0] == 0:
        sample_questions = [
            (
                "What does HTML stand for?",
                "Hyper Text Markup Language",
                "High Tech Modern Language",
                "Hyper Transfer Markup Language",
                "Home Tool Markup Language",
                "A",
            ),
            (
                "Which language is used for web styling?",
                "Python",
                "CSS",
                "Java",
                "C++",
                "B",
            ),
            (
                "What is the default port for HTTP?",
                "21",
                "443",
                "80",
                "8080",
                "C",
            ),
            (
                "Which database is used in this project?",
                "MySQL",
                "PostgreSQL",
                "SQLite",
                "MongoDB",
                "C",
            ),
            (
                "What does SQL stand for?",
                "Structured Query Language",
                "Simple Question Language",
                "System Query Logic",
                "Standard Question List",
                "A",
            ),
            (
                "Which Python framework is used for this web app?",
                "Django",
                "Flask",
                "FastAPI",
                "Pyramid",
                "B",
            ),
            (
                "What is the file extension for Python files?",
                ".java",
                ".py",
                ".js",
                ".html",
                "B",
            ),
            (
                "Which tag is used for the largest heading in HTML?",
                "<h6>",
                "<head>",
                "<h1>",
                "<header>",
                "C",
            ),
            (
                "What does CPU stand for?",
                "Central Processing Unit",
                "Computer Personal Unit",
                "Central Program Utility",
                "Control Processing Unit",
                "A",
            ),
            (
                "Which method is used to send form data in HTML?",
                "GET and POST",
                "SEND and RECEIVE",
                "READ and WRITE",
                "INPUT and OUTPUT",
                "A",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO questions
            (question_text, option_a, option_b, option_c, option_d, correct_option)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            sample_questions,
        )

    db.commit()


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

def login_required(view):
    """Decorator to protect routes that require login."""

    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return redirect(url_for("register"))

        db = get_db()
        existing = db.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()

        if existing:
            flash("Username or email already exists.", "danger")
            return redirect(url_for("register"))

        db.execute(
            "INSERT INTO users (username, email, password, created_at) VALUES (?, ?, ?, ?)",
            (
                username,
                email,
                generate_password_hash(password),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        db.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None or not check_password_hash(user["password"], password):
            flash("Invalid username or password.", "danger")
            return redirect(url_for("login"))

        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash(f"Welcome back, {user['username']}!", "success")
        return redirect(url_for("home"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/quiz")
@login_required
def quiz():
    db = get_db()
    questions = db.execute("SELECT * FROM questions ORDER BY id").fetchall()
    return render_template("quiz.html", questions=questions)


@app.route("/submit", methods=["POST"])
@login_required
def submit_quiz():
    db = get_db()
    questions = db.execute("SELECT * FROM questions ORDER BY id").fetchall()

    if not questions:
        flash("No questions available.", "warning")
        return redirect(url_for("home"))

    score = 0
    total_questions = len(questions)

    for question in questions:
        user_answer = request.form.get(f"question_{question['id']}")
        if user_answer and user_answer.upper() == question["correct_option"].upper():
            score += 1

    percentage = round((score / total_questions) * 100, 2)

    cursor = db.execute(
        """
        INSERT INTO results (user_id, score, total_questions, percentage, submitted_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            session["user_id"],
            score,
            total_questions,
            percentage,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    db.commit()

    result = {
        "id": cursor.lastrowid,
        "score": score,
        "total_questions": total_questions,
        "percentage": percentage,
    }

    return render_template("result.html", result=result)


@app.route("/scores")
@login_required
def scores():
    db = get_db()
    results = db.execute(
        """
        SELECT score, total_questions, percentage, submitted_at
        FROM results
        WHERE user_id = ?
        ORDER BY submitted_at DESC
        """,
        (session["user_id"],),
    ).fetchall()

    return render_template("scores.html", results=results)


# ---------------------------------------------------------------------------
# App entry point
# ---------------------------------------------------------------------------

with app.app_context():
    init_db()

if __name__ == "__main__":
    # Port 5555 avoids conflict with Job Portal (5000/5001) on same PC
    port = 5555
    print("\n" + "=" * 50)
    print("  ONLINE QUIZ SYSTEM")
    print(f"  Open in browser: http://127.0.0.1:{port}")
    print("=" * 50 + "\n")
    app.run(debug=True, host="127.0.0.1", port=port, use_reloader=False)
