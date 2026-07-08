"""Health and readiness endpoint tests using the FastAPI TestClient."""

from __future__ import annotations

from fastapi.testclient import TestClient

from llmops.main import create_app

client = TestClient(create_app())


def test_health_endpoint() -> None:
    """/health returns 200 and an ok status."""
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_ready_endpoint() -> None:
    """/ready returns 200 and a ready status."""
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_prompt_roundtrip_via_api() -> None:
    """A registered prompt can be fetched back through the API."""
    create = client.post(
        "/prompts",
        json={"name": "greeting", "body": "Hello {name}", "metadata": {"team": "core"}},
    )
    assert create.status_code == 201
    assert create.json()["version"] == 1

    fetched = client.get("/prompts/greeting")
    assert fetched.status_code == 200
    assert fetched.json()["body"] == "Hello {name}"
