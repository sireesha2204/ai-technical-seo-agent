from fastapi.testclient import TestClient

from app.core.exceptions.base import AppError
from app.main import create_app

application = create_app()


@application.get("/test-only/application-error")
async def application_error() -> None:
    raise AppError(
        message="Operation not permitted.",
        code="OPERATION_BLOCKED",
        status_code=403,
    )


@application.get("/test-only/validation/{number}")
async def validation_error(number: int) -> dict[str, int]:
    return {"number": number}


@application.get("/test-only/unexpected-error")
async def unexpected_error() -> None:
    raise RuntimeError("Internal diagnostic information")


client = TestClient(
    application,
    raise_server_exceptions=False,
)


def test_custom_application_error() -> None:
    response = client.get("/test-only/application-error")

    assert response.status_code == 403
    assert response.json()["code"] == "OPERATION_BLOCKED"


def test_validation_error() -> None:
    response = client.get("/test-only/validation/invalid")

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_unexpected_error_is_sanitized() -> None:
    response = client.get("/test-only/unexpected-error")

    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_SERVER_ERROR"
    assert "Internal diagnostic information" not in response.text
    assert response.json()["request_id"] == response.headers["X-Request-ID"]


def test_method_not_allowed() -> None:
    response = client.post("/api/v1/health/live")

    assert response.status_code == 405
    assert response.json()["code"] == "HTTP_405"
    assert "GET" in response.headers["Allow"]
