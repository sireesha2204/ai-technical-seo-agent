"""Database model registration."""

from app.models.access_control import Permission, Role, RolePermission
from app.models.audit import AuditEvent
from app.models.crawl import CrawlPage, CrawlRun
from app.models.evidence import EvidenceRecord, FindingEvidence
from app.models.execution import (
    AgentExecution,
    AgentGoal,
    ExecutionState,
)
from app.models.execution_control import ExecutionBudget, ExecutionEvent
from app.models.finding import FindingPriority, FindingStatus, TechnicalFinding
from app.models.link import LinkObservation
from app.models.operation import SkillExecution, ToolExecution
from app.models.performance import MeasurementType, PerformanceMeasurement
from app.models.plan import ExecutionPlan, PlanStep
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.report import Report
from app.models.user import User
from app.models.website import Website
from app.models.website_access import WebsiteAuthorization, WebsiteConfiguration
from app.models.website_origin import WebsiteOrigin
from app.models.workflow import (
    ExecutionCheckpoint,
    WorkflowTransition,
)

__all__ = [
    "Report",
    "AuditEvent",
    "ExecutionBudget",
    "ExecutionEvent",
    "WebsiteAuthorization",
    "WebsiteConfiguration",
    "Permission",
    "Role",
    "RolePermission",
    "MeasurementType",
    "PerformanceMeasurement",
    "EvidenceRecord",
    "FindingEvidence",
    "SkillExecution",
    "ToolExecution",
    "FindingPriority",
    "FindingStatus",
    "TechnicalFinding",
    "AgentExecution",
    "AgentGoal",
    "CrawlPage",
    "CrawlRun",
    "ExecutionCheckpoint",
    "ExecutionPlan",
    "ExecutionState",
    "LinkObservation",
    "PlanStep",
    "Project",
    "ProjectMember",
    "User",
    "Website",
    "WebsiteOrigin",
    "WorkflowTransition",
]
