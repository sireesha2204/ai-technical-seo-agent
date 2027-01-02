"""Verify application request contract validation."""

from dataclasses import FrozenInstanceError
from uuid import UUID, uuid4

import pytest

from app.domain.exceptions import InvalidIdentifierError
from app.domain.scope import ProjectScope, WebsiteScope
from app.services.commands import (
    ActorReference,
    CrawlEligibilityRequest,
    InvalidServiceRequestError,
    ProjectAccessRequest,
    WebsiteAccessRequest,
)

pytestmark = pytest.mark.unit


def test_valid_actor_reference() -> None:
    user_id = uuid4()

    actor = ActorReference(user_id)

    assert actor.user_id == user_id


def test_zero_actor_identifier_rejected() -> None:
    with pytest.raises(InvalidIdentifierError):
        ActorReference(UUID(int=0))


def test_valid_project_access_request() -> None:
    actor = ActorReference(uuid4())
    scope = ProjectScope(uuid4())

    request = ProjectAccessRequest(actor, scope)

    assert request.actor == actor
    assert request.scope == scope


def test_invalid_project_actor_rejected() -> None:
    with pytest.raises(InvalidServiceRequestError):
        ProjectAccessRequest(
            None,
            ProjectScope(uuid4()),
        )


def test_invalid_project_scope_rejected() -> None:
    with pytest.raises(InvalidServiceRequestError):
        ProjectAccessRequest(
            ActorReference(uuid4()),
            None,
        )


def test_valid_website_access_request() -> None:
    actor = ActorReference(uuid4())
    scope = WebsiteScope(uuid4(), uuid4())

    request = WebsiteAccessRequest(actor, scope)

    assert request.actor == actor
    assert request.scope == scope


def test_valid_crawl_eligibility_request() -> None:
    request = CrawlEligibilityRequest(
        actor=ActorReference(uuid4()),
        scope=WebsiteScope(uuid4(), uuid4()),
        authorization_id=uuid4(),
        configuration_version=1,
        target_url="https://example.com/",
    )

    assert request.configuration_version == 1
    assert request.target_url == "https://example.com/"


@pytest.mark.parametrize(
    "version",
    [0, -1, True, "1", 2147483648],
)
def test_invalid_configuration_version_rejected(
    version: object,
) -> None:
    with pytest.raises(InvalidServiceRequestError):
        CrawlEligibilityRequest(
            actor=ActorReference(uuid4()),
            scope=WebsiteScope(uuid4(), uuid4()),
            authorization_id=uuid4(),
            configuration_version=version,
            target_url="https://example.com/",
        )


def test_invalid_authorization_identifier_rejected() -> None:
    with pytest.raises(InvalidIdentifierError):
        CrawlEligibilityRequest(
            actor=ActorReference(uuid4()),
            scope=WebsiteScope(uuid4(), uuid4()),
            authorization_id=UUID(int=0),
            configuration_version=1,
            target_url="https://example.com/",
        )


@pytest.mark.parametrize(
    "target",
    ["", "   ", None],
)
def test_empty_crawl_target_rejected(
    target: object,
) -> None:
    with pytest.raises(InvalidServiceRequestError):
        CrawlEligibilityRequest(
            actor=ActorReference(uuid4()),
            scope=WebsiteScope(uuid4(), uuid4()),
            authorization_id=uuid4(),
            configuration_version=1,
            target_url=target,
        )


def test_actor_reference_is_immutable() -> None:
    actor = ActorReference(uuid4())

    with pytest.raises(FrozenInstanceError):
        actor.user_id = uuid4()
