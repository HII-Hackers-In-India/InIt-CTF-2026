import os
import random

from flask import Flask, Response, render_template, request, session


def required_env(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is required")
    return value


app = Flask(__name__)

app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "secret123"),
    SESSION_COOKIE_NAME="session",
    SESSION_COOKIE_HTTPONLY=False,
    SESSION_COOKIE_SAMESITE="Lax",
)

ADMIN_UUID = os.environ.get(
    "ADMIN_UUID", "8f14e45f-ea9d-4b21-9c6d-62f8f7a6c311"
)
ADMIN_ROUTE = f"/admin/{ADMIN_UUID}"
FLAG = required_env("FLAG")

STORIES = [
    {
        "title": "The Missing Projector",
        "text": "The conference room projector disappeared just before the quarterly review.",
    },
    {
        "title": "Coffee Machine Outage",
        "text": "Productivity briefly stalled while facilities restarted the coffee machine.",
    },
    {
        "title": "The Printer Queue",
        "text": "A forgotten print job produced three hundred copies of last month's agenda.",
    },
    {
        "title": "The Intern's First Day",
        "text": "The new intern fixed the meeting-room display before anyone found the manual.",
    },
    {
        "title": "Friday Deployment",
        "text": "The team agreed that production changes should wait until Monday morning.",
    },
    {
        "title": "A Short Meeting",
        "text": "The presentation finished early after everyone read the notes in advance.",
    }
]


@app.after_request
def disable_cache(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/")
def index():
    return render_template("index.html", stories=random.sample(STORIES, 4))


@app.get("/robots.txt")
def robots():
    return Response(
        f"User-agent: *\nDisallow: {ADMIN_ROUTE}\n", mimetype="text/plain"
    )


@app.route(ADMIN_ROUTE, methods=["GET", "POST"])
def admin_login():
    if "role" not in session:
        session["username"] = "visitor"
        session["role"] = "guest"

    error = None
    if request.method == "POST":
        error = "Wrong username or password."

    is_admin = session.get("role") == "admin"
    return render_template(
        "admin.html",
        error=error,
        is_admin=is_admin,
        username=session.get("username", "visitor"),
        flag=FLAG if is_admin else None,
    )


@app.errorhandler(404)
def not_found(_error):
    return "not found\n", 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")), debug=False)
