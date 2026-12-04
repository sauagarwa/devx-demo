"""E2E tests for Feature 1: Give kudos (issue #1)."""
import os
import uuid

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")

pytestmark = pytest.mark.skipif(not BASE_URL, reason="BASE_URL not set; e2e runs in CI")


def test_post_kudos_via_api_shows_on_page():
    marker = uuid.uuid4().hex[:8]
    payload = {
        "to": f"Ada-{marker}",
        "from": f"Grace-{marker}",
        "message": f"Thanks for the help! ({marker})",
    }
    response = requests.post(f"{BASE_URL}/api/kudos", json=payload, timeout=10)
    assert response.status_code == 201
    body = response.json()
    assert body["to"] == payload["to"]
    assert body["from"] == payload["from"]
    assert body["message"] == payload["message"]
    assert body["votes"] == 0
    assert isinstance(body["id"], int)

    listed = requests.get(f"{BASE_URL}/api/kudos", timeout=10)
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == body["id"]

    page = requests.get(f"{BASE_URL}/", timeout=10)
    assert page.status_code == 200
    assert payload["to"] in page.text
    assert payload["from"] in page.text
    assert payload["message"] in page.text
