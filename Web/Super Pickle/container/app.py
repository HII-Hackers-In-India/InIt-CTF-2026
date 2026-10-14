import base64
import binascii
import io
import os
import pickle

from flask import Flask, render_template, request


def required_env(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is required")
    return value


app = Flask(__name__)
FLAG = required_env("FLAG")

MAX_ENCODED_PAYLOAD = 8192
BLOCKED_TOKENS = (
    b"builtins",
    b"eval",
    b"exec",
    b"getattr",
    b"globals",
    b"import",
    b"open",
    b"os",
    b"popen",
    b"posix",
    b"subprocess",
    b"system",
    b"flag",
)


def inspect_pickle(payload):
    lowered = payload.lower()
    matches = [token for token in BLOCKED_TOKENS if token in lowered]
    if matches:
        token = max(matches, key=len)
        raise ValueError(f"The keyword {token.decode('ascii')} is blocked.")


def deserialize_submission(encoded):
    if not encoded or not encoded.strip():
        raise ValueError("provide a Base64-encoded pickle")
    if len(encoded) > MAX_ENCODED_PAYLOAD:
        raise ValueError("payload is too large")

    try:
        payload = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("payload is not valid Base64") from error

    inspect_pickle(payload)
    try:
        return pickle.load(io.BytesIO(payload))
    except Exception as error:
        raise ValueError(f"pickle error: {type(error).__name__}") from error


@app.after_request
def harden_response(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'"
    return response


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        try:
            value = deserialize_submission(request.form.get("payload", ""))
            result = repr(value)
        except ValueError as caught:
            error = str(caught)

    return render_template("index.html", result=result, error=error)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.errorhandler(404)
def not_found(_error):
    return "not found\n", 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")), debug=False)
