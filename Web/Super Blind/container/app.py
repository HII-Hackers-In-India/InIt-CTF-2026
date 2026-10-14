import os
import re
import sqlite3
import time

from flask import Flask, Response, render_template, request


def required_env(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is required")
    return value


app = Flask(__name__)
FLAG = required_env("FLAG")
TIME_DELAY_SECONDS = 0.25

DATABASE = sqlite3.connect(":memory:", check_same_thread=False)
DATABASE.row_factory = sqlite3.Row
DATABASE.executescript(
    """
    CREATE TABLE records (
        name TEXT PRIMARY KEY,
        description TEXT NOT NULL,
        secret TEXT NOT NULL
    );
    """
)
DATABASE.executemany(
    "INSERT INTO records (name, description, secret) VALUES (?, ?, ?)",
    [
        (
            "weather",
            "A calm front is expected over the campus this afternoon.",
            "public-weather-entry",
        ),
        (
            "notebook",
            "The meeting notebook is back on the shelf beside the printer.",
            "public-notebook-entry",
        ),
        (
            "archive",
            "The research archive is indexed, but some fields are private.",
            FLAG,
        ),
        (
            "lighthouse",
            "The old lighthouse log is available to every visitor.",
            "public-lighthouse-entry",
        ),
    ],
)
DATABASE.commit()

BLOCKED_WORDS = re.compile(
    r"\b(?:select|union|or|and|case|when|then|else|sleep|benchmark|"
    r"pragma|attach|load_extension)\b",
    re.IGNORECASE,
)
MAX_QUERY_LENGTH = 220


def wait(_value):
    time.sleep(TIME_DELAY_SECONDS)
    return "never"


DATABASE.create_function("wait", 1, wait)


@app.after_request
def harden_response(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'"
    return response


def rejected_by_filter(term):
    if len(term) > MAX_QUERY_LENGTH:
        return True
    if "\x00" in term:
        return True
    if BLOCKED_WORDS.search(term):
        return True
    return any(marker in term for marker in ("--", "/*", "*/", ";"))


def search_records(term):
    query = (
        "SELECT name, description FROM records "
        "WHERE name LIKE '%" + term + "%' ORDER BY name"
    )
    return DATABASE.execute(query).fetchall()


@app.get("/")
def index():
    return render_template("index.html", term="", records=None, error=None)


@app.get("/search")
def search():
    term = request.args.get("q", "")
    records = None
    error = None

    if not term:
        error = "Enter a search term."
    elif rejected_by_filter(term):
        error = "That search was rejected by the input filter."
    else:
        try:
            records = search_records(term)
        except sqlite3.Error:
            error = "The search could not be completed."

    return render_template(
        "index.html", term=term, records=records, error=error
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow:\n", mimetype="text/plain")


@app.errorhandler(404)
def not_found(_error):
    return "not found\n", 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")), debug=False)
