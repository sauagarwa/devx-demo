"""End-to-end checks against a deployed instance.

CI deploys the app to a kind cluster, port-forwards the Service and sets
BASE_URL. Without BASE_URL these tests are skipped, so a plain `pytest`
run only executes the unit tests.
"""
import os

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")

pytestmark = pytest.mark.skipif(not BASE_URL, reason="BASE_URL not set; e2e runs in CI")


def test_healthz():
    response = requests.get(f"{BASE_URL}/healthz", timeout=10)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_index_page():
    response = requests.get(f"{BASE_URL}/", timeout=10)
    assert response.status_code == 200
    assert "Kudos Board" in response.text
