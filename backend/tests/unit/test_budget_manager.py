import pytest

from app.agents.guardrails.budget_manager import (
    BudgetExceededError,
    BudgetLimits,
    BudgetManager,
    BudgetResource,
)
from app.core.config import AppSettings


@pytest.fixture
def manager() -> BudgetManager:
    return BudgetManager(BudgetLimits())


def test_default_limits(
    manager: BudgetManager,
) -> None:
    assert manager.remaining(BudgetResource.PAGES) == 100
    assert manager.remaining(BudgetResource.AI_CALLS) == 25


@pytest.mark.parametrize(
    "resource",
    list(BudgetResource),
)
def test_resource_consumption(
    manager: BudgetManager,
    resource: BudgetResource,
) -> None:
    initial = manager.remaining(resource)

    manager.consume(resource)

    assert manager.remaining(resource) == initial - 1


@pytest.mark.parametrize(
    "resource",
    list(BudgetResource),
)
def test_budget_exhaustion(
    manager: BudgetManager,
    resource: BudgetResource,
) -> None:
    limit = manager.remaining(resource)

    manager.consume(resource, limit)

    with pytest.raises(BudgetExceededError):
        manager.consume(resource)

    assert manager.remaining(resource) == 0


def test_failed_consumption_preserves_budget(
    manager: BudgetManager,
) -> None:
    with pytest.raises(BudgetExceededError):
        manager.consume(BudgetResource.PAGES, 101)

    assert manager.remaining(BudgetResource.PAGES) == 100


def test_valid_depth(
    manager: BudgetManager,
) -> None:
    manager.check_depth(3)


def test_excessive_depth(
    manager: BudgetManager,
) -> None:
    with pytest.raises(BudgetExceededError):
        manager.check_depth(4)


def test_negative_depth(
    manager: BudgetManager,
) -> None:
    with pytest.raises(ValueError):
        manager.check_depth(-1)


def test_invalid_consumption(
    manager: BudgetManager,
) -> None:
    with pytest.raises(ValueError):
        manager.consume(BudgetResource.PAGES, 0)


def test_execution_timeout() -> None:
    current_time = [0.0]

    manager = BudgetManager(
        BudgetLimits(max_execution_seconds=10),
        clock=lambda: current_time[0],
    )

    current_time[0] = 10.0

    with pytest.raises(BudgetExceededError):
        manager.consume(BudgetResource.PAGES)


def test_snapshot(
    manager: BudgetManager,
) -> None:
    manager.consume(BudgetResource.PAGES, 10)

    snapshot = manager.snapshot()

    assert "resources" in snapshot
    assert manager.remaining(BudgetResource.PAGES) == 90


def test_invalid_page_limit() -> None:
    with pytest.raises(ValueError):
        BudgetLimits(max_pages=0)


def test_invalid_depth_limit() -> None:
    with pytest.raises(ValueError):
        BudgetLimits(max_depth=-1)


def test_limits_from_settings() -> None:
    settings = AppSettings(
        _env_file=None,
        crawl_max_pages=50,
        crawl_max_depth=2,
    )

    limits = BudgetLimits.from_settings(settings)

    assert limits.max_pages == 50
    assert limits.max_depth == 2
