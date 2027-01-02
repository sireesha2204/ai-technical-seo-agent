"""Verify shared API schema validation."""

from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.schemas.common import (
    NonZeroUUID,
    PositiveVersion,
    RequestSchema,
    ResponseSchema,
)

pytestmark = pytest.mark.unit


class SampleRequest(RequestSchema):
    project_id: NonZeroUUID
    version: PositiveVersion


class SampleResponse(ResponseSchema):
    project_id: NonZeroUUID
    version: PositiveVersion


def test_valid_request() -> None:
    identifier = uuid4()

    request = SampleRequest(
        project_id=identifier,
        version=1,
    )

    assert request.project_id == identifier
    assert request.version == 1


def test_valid_json_request() -> None:
    identifier = uuid4()

    request = SampleRequest.model_validate(
        {
            "project_id": str(identifier),
            "version": 1,
        }
    )

    assert request.project_id == identifier


@pytest.mark.parametrize(
    "identifier",
    [
        str(UUID(int=0)),
        UUID(int=0),
        "invalid",
        123,
        True,
        None,
        b"invalid",
    ],
)
def test_invalid_identifier(identifier: object) -> None:
    with pytest.raises(ValidationError):
        SampleRequest.model_validate(
            {
                "project_id": identifier,
                "version": 1,
            }
        )


@pytest.mark.parametrize(
    "version",
    [
        0,
        -1,
        2_147_483_648,
        True,
        "1",
        1.0,
        None,
    ],
)
def test_invalid_version(version: object) -> None:
    with pytest.raises(ValidationError):
        SampleRequest.model_validate(
            {
                "project_id": uuid4(),
                "version": version,
            }
        )


@pytest.mark.parametrize(
    "field",
    [
        "actor_user_id",
        "role",
        "authenticated",
        "project_access",
        "website_authorized",
    ],
)
def test_unexpected_request_fields(field: str) -> None:
    data = {
        "project_id": uuid4(),
        "version": 1,
        field: True,
    }

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(data)


def test_unexpected_response_fields() -> None:
    with pytest.raises(ValidationError):
        SampleResponse.model_validate(
            {
                "project_id": uuid4(),
                "version": 1,
                "password_hash": "synthetic-value",
            }
        )


def test_response_serialization() -> None:
    identifier = uuid4()

    response = SampleResponse(
        project_id=identifier,
        version=1,
    )

    assert response.model_dump(mode="json") == {
        "project_id": str(identifier),
        "version": 1,
    }


def test_request_immutable() -> None:
    request = SampleRequest(
        project_id=uuid4(),
        version=1,
    )

    with pytest.raises(ValidationError):
        request.version = 2
