from __future__ import annotations

import csv
import os
import sqlite3
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")

    def get_db() -> sqlite3.Connection:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db() -> None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with get_db() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                    comments TEXT NOT NULL,
                    date_submitted TEXT NOT NULL
                )
                """
            )

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("is_admin"):
                return redirect(url_for("admin_login", next=request.path))
            return view(*args, **kwargs)

        return wrapped

    @app.before_request
    def _ensure_db():
        init_db()

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/submit-feedback")
    def submit_feedback():
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        rating_raw = (request.form.get("rating") or "").strip()
        comments = (request.form.get("comments") or "").strip()

        try:
            rating = int(rating_raw)
        except ValueError:
            rating = 0

        if not name or not email or not comments or rating not in {1, 2, 3, 4, 5}:
            flash("Please fill in all fields with a valid rating (1–5).", "error")
            return redirect(url_for("index"))

        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO feedback (name, email, rating, comments, date_submitted)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, email, rating, comments, now_iso),
            )

        flash("Thanks! Your feedback was submitted successfully.", "success")
        return redirect(url_for("index"))

    @app.get("/admin/login")
    def admin_login():
        return render_template("login.html")

    @app.post("/admin/login")
    def admin_login_post():
        password = request.form.get("password", "")
        expected = os.environ.get("ADMIN_PASSWORD", "admin123")
        if password == expected:
            session["is_admin"] = True
            next_url = request.args.get("next") or url_for("admin_dashboard")
            return redirect(next_url)

        flash("Invalid password.", "error")
        return redirect(url_for("admin_login"))

    @app.post("/admin/logout")
    def admin_logout():
        session.clear()
        return redirect(url_for("index"))

    @app.get("/admin/dashboard")
    @login_required
    def admin_dashboard():
        with get_db() as conn:
            rows = conn.execute(
                """
                SELECT id, name, email, rating, comments, date_submitted
                FROM feedback
                ORDER BY id DESC
                """
            ).fetchall()

            total = conn.execute("SELECT COUNT(*) AS c FROM feedback").fetchone()["c"]
            avg_row = conn.execute("SELECT AVG(rating) AS avg_rating FROM feedback").fetchone()
            avg_rating = float(avg_row["avg_rating"]) if avg_row["avg_rating"] is not None else 0.0

            dist = conn.execute(
                """
                SELECT rating, COUNT(*) AS c
                FROM feedback
                GROUP BY rating
                ORDER BY rating
                """
            ).fetchall()

            trend = conn.execute(
                """
                SELECT SUBSTR(date_submitted, 1, 10) AS day, COUNT(*) AS c
                FROM feedback
                GROUP BY day
                ORDER BY day
                """
            ).fetchall()

        rating_labels = [str(r) for r in range(1, 6)]
        dist_map = {int(r["rating"]): int(r["c"]) for r in dist}
        rating_counts = [dist_map.get(r, 0) for r in range(1, 6)]

        trend_labels = [t["day"] for t in trend]
        trend_counts = [int(t["c"]) for t in trend]

        return render_template(
            "admin.html",
            rows=rows,
            total=total,
            avg_rating=avg_rating,
            rating_labels=rating_labels,
            rating_counts=rating_counts,
            trend_labels=trend_labels,
            trend_counts=trend_counts,
        )

    @app.get("/admin/export.csv")
    @login_required
    def export_csv():
        with get_db() as conn:
            rows = conn.execute(
                """
                SELECT id, name, email, rating, comments, date_submitted
                FROM feedback
                ORDER BY id DESC
                """
            ).fetchall()

        def generate():
            output = []
            writer = csv.writer(output)
            writer.writerow(["id", "name", "email", "rating", "comments", "date_submitted"])
            yield "".join(output)
            output.clear()

            for r in rows:
                writer.writerow([r["id"], r["name"], r["email"], r["rating"], r["comments"], r["date_submitted"]])
                yield "".join(output)
                output.clear()

        filename = f"feedback-export-{datetime.now().strftime('%Y%m%d-%H%M%S')}.csv"
        return Response(
            generate(),
            mimetype="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.get("/api/feedback")
    def api_feedback():
        with get_db() as conn:
            rows = conn.execute(
                """
                SELECT id, name, email, rating, comments, date_submitted
                FROM feedback
                ORDER BY id DESC
                """
            ).fetchall()
        return jsonify([dict(r) for r in rows])

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)

