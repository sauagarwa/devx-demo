"""Unit tests for Feature 1: Give kudos (issue #1)."""
from datetime import datetime

import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def post_json(client, payload):
    return client.post("/api/kudos", json=payload)


def test_create_kudos_returns_201_with_fields(client):
    response = post_json(
        client, {"to": "Ada", "from": "Grace", "message": "Thanks for the review!"}
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["to"] == "Ada"
    assert body["from"] == "Grace"
    assert body["message"] == "Thanks for the review!"
    assert body["votes"] == 0
    assert isinstance(body["id"], int)
    created_at = datetime.fromisoformat(body["created_at"])
    assert created_at.utcoffset().total_seconds() == 0


def test_create_kudos_defaults_from_to_anonymous(client):
    response = post_json(client, {"to": "Ada", "message": "Thanks!"})
    assert response.status_code == 201
    assert response.get_json()["from"] == "anonymous"


def test_create_kudos_trims_whitespace(client):
    response = post_json(
        client, {"to": "  Ada  ", "from": " Grace ", "message": "  Thanks!  "}
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["to"] == "Ada"
    assert body["from"] == "Grace"
    assert body["message"] == "Thanks!"


def test_list_kudos_newest_first(client):
    first = post_json(client, {"to": "Ada", "message": "first"}).get_json()
    second = post_json(client, {"to": "Grace", "message": "second"}).get_json()
    response = client.get("/api/kudos")
    assert response.status_code == 200
    items = response.get_json()
    assert [item["id"] for item in items] == [second["id"], first["id"]]


def test_create_kudos_missing_to(client):
    response = post_json(client, {"message": "Thanks!"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_blank_to_after_trim(client):
    response = post_json(client, {"to": "   ", "message": "Thanks!"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_missing_message(client):
    response = post_json(client, {"to": "Ada"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_blank_message_after_trim(client):
    response = post_json(client, {"to": "Ada", "message": "   "})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_to_too_long(client):
    response = post_json(client, {"to": "a" * 41, "message": "Thanks!"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_from_too_long(client):
    response = post_json(
        client, {"to": "Ada", "from": "a" * 41, "message": "Thanks!"}
    )
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_message_too_long(client):
    response = post_json(client, {"to": "Ada", "message": "a" * 281})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_boundaries_accepted(client):
    response = post_json(
        client, {"to": "a" * 40, "from": "b" * 40, "message": "c" * 280}
    )
    assert response.status_code == 201


def test_create_kudos_non_string_fields(client):
    response = post_json(client, {"to": 42, "message": "Thanks!"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_kudos_invalid_json_body(client):
    response = client.post(
        "/api/kudos", data="not json", content_type="application/json"
    )
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_form_post_creates_kudos_and_redirects(client):
    response = client.post(
        "/kudos",
        data={"to": "Ada", "from": "Grace", "message": "Thanks for the demo!"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    listed = client.get("/api/kudos").get_json()
    assert len(listed) == 1
    assert listed[0]["to"] == "Ada"
    assert listed[0]["from"] == "Grace"
    assert listed[0]["message"] == "Thanks for the demo!"


def test_form_post_invalid_input_returns_400(client):
    response = client.post("/kudos", data={"message": "Missing to"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_form_has_fields(client):
    response = client.get("/")
    page = response.get_data(as_text=True)
    assert '<form' in page
    assert 'action="/kudos"' in page
    assert 'name="to"' in page
    assert 'name="from"' in page
    assert 'name="message"' in page


def test_index_escapes_message_text(client):
    post_json(
        client,
        {"to": "Ada", "message": "<script>alert('xss')</script>"},
    )
    page = client.get("/").get_data(as_text=True)
    assert "<script>alert('xss')</script>" not in page
    assert "&lt;script&gt;" in page


def test_index_lists_kudos_newest_first(client):
    post_json(client, {"to": "Ada", "message": "first kudos"})
    post_json(client, {"to": "Grace", "message": "second kudos"})
    page = client.get("/").get_data(as_text=True)
    assert page.index("second kudos") < page.index("first kudos")
    assert "second kudos" in page
    assert "first kudos" in page


def test_index_shows_who_and_from_whom(client):
    post_json(client, {"to": "Ada", "from": "Grace", "message": "Thanks!"})
    page = client.get("/").get_data(as_text=True)
    assert "Ada" in page
    assert "Grace" in page
