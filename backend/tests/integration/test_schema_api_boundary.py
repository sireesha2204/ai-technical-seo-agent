"""Verify API schema validation at the FastAPI boundary."""

from collections.abc import Iterator
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.error_handlers import register_exception_handlers
from app.main import app as production_app
from app.schemas.common import NonZeroUUID
from app.schemas.crawl_eligibility import (
    CrawlEligibilityBody,
    CrawlEligibilityResponse,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def client() -> Iterator[TestClient]:
    probe_app = FastAPI()
    register_exception_handlers(probe_app)

    @probe_app.post(
        "/schema-probe/{project_id}/{website_id}",
        response_model=CrawlEligibilityResponse,
    )
    def schema_probe(
        project_id: NonZeroUUID,
        website_id: NonZeroUUID,
        request: CrawlEligibilityBody,
    ) -> dict[str, object]:
        return {
            "project_id": project_id,
            "website_id": website_id,
            "authorization_id": request.authorization_id,
            "configuration_version": request.configuration_version,
            "status": "eligible",
            "operation": "read",
            "execution_mode": "read_only",
            "limits": {
                "crawl_max_pages": 10,
                "crawl_max_depth": 1,
                "request_timeout_seconds": 5,
                "requests_per_second": Decimal("0.5"),
            },
        }

    @probe_app.get(
        "/invalid-response",
        response_model=CrawlEligibilityResponse,
    )
    def invalid_response() -> dict[str, object]:
        return {"internal_secret": "synthetic-response-secret"}

    with TestClient(
        probe_app,
        raise_server_exceptions=False,
    ) as test_client:
        yield test_client


@pytest.fixture
def endpoint() -> str:
    return f"/schema-probe/{uuid4()}/{uuid4()}"


def request_data() -> dict[str, object]:
    return {
        "authorization_id": str(uuid4()),
        "configuration_version": 1,
        "target_url": "https://example.com/",
    }


def test_valid_request_and_response(
    client: TestClient,
    endpoint: str,
) -> None:
    response = client.post(endpoint, json=request_data())

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "eligible"
    assert body["execution_mode"] == "read_only"
    assert body["limits"]["requests_per_second"] == "0.5"
    assert "target_url" not in body


def test_untrusted_authorization_field(
    client: TestClient,
    endpoint: str,
) -> None:
    data = request_data()
    data["website_authorized"] = True

    response = client.post(endpoint, json=data)

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_sensitive_unknown_field_name_redacted(
    client: TestClient,
    endpoint: str,
) -> None:
    data = request_data()
    data["synthetic-secret-field"] = "synthetic-secret-value"

    response = client.post(endpoint, json=data)

    assert response.status_code == 422
    assert "synthetic-secret-field" not in response.text
    assert "synthetic-secret-value" not in response.text


def test_invalid_url_credentials_not_exposed(
    client: TestClient,
    endpoint: str,
) -> None:
    data = request_data()
    data["target_url"] = "https://synthetic-user:synthetic-password@example.com/"

    response = client.post(endpoint, json=data)

    assert response.status_code == 422
    assert "synthetic-password" not in response.text
    assert "synthetic-user" not in response.text


def test_invalid_project_path(
    client: TestClient,
) -> None:
    response = client.post(
        f"/schema-probe/{UUID(int=0)}/{uuid4()}",
        json=request_data(),
    )

    assert response.status_code == 422


def test_version_type_coercion_rejected(
    client: TestClient,
    endpoint: str,
) -> None:
    data = request_data()
    data["configuration_version"] = "1"

    response = client.post(endpoint, json=data)

    assert response.status_code == 422


def test_invalid_response_sanitized(
    client: TestClient,
) -> None:
    response = client.get("/invalid-response")

    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_SERVER_ERROR"
    assert "synthetic-response-secret" not in response.text
    assert "internal_secret" not in response.text


def test_openapi_schema_restrictions(
    client: TestClient,
) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schemas = response.json()["components"]["schemas"]

    request_schema = schemas["CrawlEligibilityBody"]

    assert request_schema["additionalProperties"] is False
    assert "actor_user_id" not in request_schema["properties"]


def test_probe_endpoints_not_in_main_application() -> None:
    paths = production_app.openapi()["paths"]

    assert not any(path.startswith("/schema-probe") for path in paths)

    assert "/invalid-response" not in paths
