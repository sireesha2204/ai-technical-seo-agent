from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.api.v1 import health
from app.infrastructure.database.health import DatabaseReadiness
from app.main import app

client = TestClient(app)


def test_root_endpoint() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_liveness_endpoint() -> None:
    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_readiness_endpoint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        health,
        "check_database_readiness",
        lambda: DatabaseReadiness.AVAILABLE,
    )

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["scope"] == "api_foundation"
    assert response.json()["database"] == "available"


@pytest.mark.parametrize(
    "database_state",
    [
        DatabaseReadiness.UNAVAILABLE,
        DatabaseReadiness.NOT_CONFIGURED,
    ],
)
def test_readiness_when_database_not_ready(
    monkeypatch: pytest.MonkeyPatch,
    database_state: DatabaseReadiness,
) -> None:
    monkeypatch.setattr(
        health,
        "check_database_readiness",
        lambda: database_state,
    )

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert response.json()["database"] == database_state.value


def test_liveness_with_database_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_if_called():
        pytest.fail("Liveness must not check the database.")

    monkeypatch.setattr(
        health,
        "check_database_readiness",
        fail_if_called,
    )

    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_not_found_error() -> None:
    response = client.get("/invalid-page")

    assert response.status_code == 404
    assert response.json()["code"] == "HTTP_404"


def test_request_id_header() -> None:
    response = client.get("/")

    assert "X-Request-ID" in response.headers
    UUID(response.headers["X-Request-ID"])


def test_unique_request_ids() -> None:
    first = client.get("/")
    second = client.get("/")

    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_openapi_documentation() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health/live" in response.json()["paths"]
    assert "/api/v1/health/ready" in response.json()["paths"]
