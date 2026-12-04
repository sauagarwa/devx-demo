"""Kudos Board: a tiny web app used for the SAW agentic SDLC demo.

The baseline only serves the page and a health check. The features in
docs/PLAN.md are added by the coding agent, one GitHub issue at a time.
"""
from flask import Flask, jsonify, redirect, render_template, request, url_for

from .store import KudosStore

VERSION = "0.1.0"

MAX_NAME = 40
MAX_MESSAGE = 280


def _parse_kudos(payload):
    """Validate a kudos payload.

    Returns (data, None) when valid, or (None, error) when invalid. Values
    are trimmed before validation; ``from`` defaults to "anonymous".
    """
    if not isinstance(payload, dict):
        return None, "request body must be a JSON object"

    to = payload.get("to")
    if not isinstance(to, str):
        return None, "to is required and must be a string"
    to = to.strip()
    if not to:
        return None, "to is required"
    if len(to) > MAX_NAME:
        return None, "to must be at most 40 characters"

    message = payload.get("message")
    if not isinstance(message, str):
        return None, "message is required and must be a string"
    message = message.strip()
    if not message:
        return None, "message is required"
    if len(message) > MAX_MESSAGE:
        return None, "message must be at most 280 characters"

    from_ = payload.get("from")
    if from_ is None:
        from_ = "anonymous"
    if not isinstance(from_, str):
        return None, "from must be a string"
    from_ = from_.strip() or "anonymous"
    if len(from_) > MAX_NAME:
        return None, "from must be at most 40 characters"

    return {"to": to, "from": from_, "message": message}, None


def create_app(store=None):
    app = Flask(__name__)
    app.config["STORE"] = store if store is not None else KudosStore()

    @app.get("/healthz")
    def healthz():
        return jsonify(status="ok")

    @app.get("/api/version")
    def version():
        return jsonify(version=VERSION)

    @app.get("/")
    def index():
        return render_template("index.html", kudos=app.config["STORE"].all())

    @app.get("/api/kudos")
    def api_list_kudos():
        return jsonify(app.config["STORE"].all())

    @app.post("/api/kudos")
    def api_create_kudos():
        data, error = _parse_kudos(request.get_json(silent=True))
        if error:
            return jsonify(error=error), 400
        kudos = app.config["STORE"].add(data["to"], data["from"], data["message"])
        return jsonify(kudos), 201

    @app.post("/kudos")
    def create_kudos():
        data, error = _parse_kudos(
            {
                "to": request.form.get("to"),
                "from": request.form.get("from"),
                "message": request.form.get("message"),
            }
        )
        if error:
            return jsonify(error=error), 400
        app.config["STORE"].add(data["to"], data["from"], data["message"])
        return redirect(url_for("index"))

    return app
