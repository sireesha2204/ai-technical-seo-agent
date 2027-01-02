"""Evaluate preliminary domain eligibility for website crawling."""

from dataclasses import dataclass
from datetime import datetime

from app.core.security.models import OperationType, UserRole
from app.domain.crawl_configuration import (
    CrawlLimits,
    WebsiteCrawlConfiguration,
)
from app.domain.identity import UserIdentity
from app.domain.membership import ProjectMembership
from app.domain.project import ProjectEntity
from app.domain.scope import WebsiteScope
from app.domain.website import WebsiteEntity
from app.domain.website_authorization import WebsiteAuthorizationGrant


@dataclass(frozen=True, slots=True)
class CrawlPrerequisiteResult:
    """Validated inputs for further security policy evaluation."""

    scope: WebsiteScope
    role: UserRole
    normalized_url: str
    limits: CrawlLimits


@dataclass(frozen=True, slots=True)
class CrawlPrerequisites:
    """Domain inputs required before a crawl request is considered."""

    actor: UserIdentity
    project: ProjectEntity
    membership: ProjectMembership
    website: WebsiteEntity
    authorization: WebsiteAuthorizationGrant
    configuration: WebsiteCrawlConfiguration
    global_limits: CrawlLimits

    def validate(
        self,
        target_url: str,
        now: datetime,
    ) -> CrawlPrerequisiteResult:
        self.project.require_active()

        self.website.scope.require_project(self.project.scope)

        role = self.membership.require_membership(
            self.actor,
            self.project.scope,
            now,
        )

        normalized_url = self.authorization.require_operation(
            self.website,
            OperationType.READ,
            target_url,
            now,
        )

        self.configuration.require_within_policy(
            self.global_limits,
            self.authorization,
        )

        return CrawlPrerequisiteResult(
            scope=self.website.scope,
            role=role,
            normalized_url=normalized_url,
            limits=self.configuration.limits,
        )
