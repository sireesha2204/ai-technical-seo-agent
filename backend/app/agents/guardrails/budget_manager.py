from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from threading import Lock
from time import monotonic

from app.core.config import AppSettings


class BudgetExceededError(RuntimeError):
    """Raised when an execution limit is exhausted."""


class BudgetResource(StrEnum):
    PAGES = "pages"
    NETWORK_REQUESTS = "network_requests"
    RETRIES = "retries"
    AI_CALLS = "ai_calls"
    TOOL_CALLS = "tool_calls"
    REPLANS = "replans"


@dataclass(frozen=True, slots=True)
class BudgetLimits:
    max_pages: int = 100
    max_depth: int = 3
    max_network_requests: int = 300
    max_execution_seconds: int = 900
    max_retries: int = 20
    max_ai_calls: int = 25
    max_tool_calls: int = 500
    max_replans: int = 3

    def __post_init__(self) -> None:
        if self.max_depth < 0:
            raise ValueError("Crawl depth cannot be negative.")

        limits = (
            self.max_pages,
            self.max_network_requests,
            self.max_execution_seconds,
            self.max_retries,
            self.max_ai_calls,
            self.max_tool_calls,
            self.max_replans,
        )

        if any(value <= 0 for value in limits):
            raise ValueError("Budget limits must be positive.")

    @classmethod
    def from_settings(
        cls,
        settings: AppSettings,
    ) -> "BudgetLimits":
        return cls(
            max_pages=settings.crawl_max_pages,
            max_depth=settings.crawl_max_depth,
        )


class BudgetManager:
    """Track resource consumption for one execution."""

    def __init__(
        self,
        limits: BudgetLimits,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self.limits = limits
        self.clock = clock
        self.started_at = clock()
        self.lock = Lock()

        self.used = {resource: 0 for resource in BudgetResource}

        self.maximum = {
            BudgetResource.PAGES: limits.max_pages,
            BudgetResource.NETWORK_REQUESTS: limits.max_network_requests,
            BudgetResource.RETRIES: limits.max_retries,
            BudgetResource.AI_CALLS: limits.max_ai_calls,
            BudgetResource.TOOL_CALLS: limits.max_tool_calls,
            BudgetResource.REPLANS: limits.max_replans,
        }

    def elapsed_seconds(self) -> float:
        return max(0.0, self.clock() - self.started_at)

    def check_time(self) -> None:
        if self.elapsed_seconds() >= self.limits.max_execution_seconds:
            raise BudgetExceededError("Execution time limit exceeded.")

    def check_depth(self, depth: int) -> None:
        self.check_time()

        if depth < 0:
            raise ValueError("Invalid crawl depth.")

        if depth > self.limits.max_depth:
            raise BudgetExceededError("Maximum crawl depth exceeded.")

    def consume(
        self,
        resource: BudgetResource,
        amount: int = 1,
    ) -> None:
        if amount <= 0:
            raise ValueError("Consumption amount must be positive.")

        with self.lock:
            self.check_time()

            new_total = self.used[resource] + amount

            if new_total > self.maximum[resource]:
                raise BudgetExceededError(f"Budget exhausted: {resource.value}")

            self.used[resource] = new_total

    def remaining(
        self,
        resource: BudgetResource,
    ) -> int:
        with self.lock:
            return self.maximum[resource] - self.used[resource]

    def snapshot(self) -> dict[str, object]:
        with self.lock:
            return {
                "elapsed_seconds": round(self.elapsed_seconds(), 2),
                "max_execution_seconds": (self.limits.max_execution_seconds),
                "resources": {
                    resource.value: {
                        "used": self.used[resource],
                        "limit": self.maximum[resource],
                        "remaining": (self.maximum[resource] - self.used[resource]),
                    }
                    for resource in BudgetResource
                },
            }
