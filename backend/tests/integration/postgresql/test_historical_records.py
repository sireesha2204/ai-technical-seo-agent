"""Verify persistence and protection of historical records."""

from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest
from sqlalchemy import Table, select
from sqlalchemy.engine import Connection
from sqlalchemy.exc import DBAPIError
from test_project_scope import create_scope, execution_insert

from app.models.audit import AuditEvent
from app.models.evidence import EvidenceRecord
from app.models.workflow import WorkflowTransition

pytestmark = pytest.mark.integration

audit = AuditEvent.__table__
evidence = EvidenceRecord.__table__
workflow = WorkflowTransition.__table__

RECORD_TYPES = ("audit", "evidence", "workflow")


@dataclass(frozen=True)
class HistoryRecord:
    relation: Table
    record_id: UUID
    field: str
    original_value: str


@pytest.fixture
def historical_records(
    db_connection: Connection,
) -> dict[str, HistoryRecord]:
    scope = create_scope(db_connection)
    execution_id = uuid4()

    db_connection.execute(
        execution_insert(
            scope,
            scope.goal_id,
            execution_id,
        )
    )

    audit_id = uuid4()
    evidence_id = uuid4()
    transition_id = uuid4()

    db_connection.execute(
        audit.insert().values(
            id=audit_id,
            project_id=scope.project_id,
            actor_reference=str(scope.user_id),
            event_type="AUDIT_TEST",
            resource_type="project",
            resource_reference=str(scope.project_id),
            action_type="read",
            authorization_result="allow",
            sanitized_event_data={"synthetic": True},
            correlation_id=uuid4(),
        )
    )

    db_connection.execute(
        evidence.insert().values(
            id=evidence_id,
            project_id=scope.project_id,
            website_id=scope.website_id,
            execution_id=execution_id,
            evidence_type="http_observation",
            source_resource="https://example.invalid",
            collection_method="synthetic_test",
            tool_version="1.0",
            structured_observation={"http_status": 200},
            sensitivity_classification="public",
        )
    )

    db_connection.execute(
        workflow.insert().values(
            id=transition_id,
            project_id=scope.project_id,
            execution_id=execution_id,
            previous_state="CREATED",
            next_state="VALIDATING",
            triggering_event="TEST_EVENT",
            state_version=2,
            transition_reason="Initial validation",
            policy_result={"allowed": True},
            actor_reference=str(scope.user_id),
        )
    )

    return {
        "audit": HistoryRecord(
            audit,
            audit_id,
            "event_type",
            "AUDIT_TEST",
        ),
        "evidence": HistoryRecord(
            evidence,
            evidence_id,
            "evidence_type",
            "http_observation",
        ),
        "workflow": HistoryRecord(
            workflow,
            transition_id,
            "transition_reason",
            "Initial validation",
        ),
    }


def read_record(
    connection: Connection,
    record: HistoryRecord,
) -> str:
    result = connection.execute(
        select(record.relation.c[record.field]).where(record.relation.c.id == record.record_id)
    ).scalar_one()

    return str(result)


@pytest.mark.parametrize("record_type", RECORD_TYPES)
def test_historical_record_persistence(
    db_connection: Connection,
    historical_records: dict[str, HistoryRecord],
    record_type: str,
) -> None:
    record = historical_records[record_type]

    assert (
        read_record(
            db_connection,
            record,
        )
        == record.original_value
    )


@pytest.mark.parametrize("record_type", RECORD_TYPES)
def test_historical_record_update_rejected(
    db_connection: Connection,
    historical_records: dict[str, HistoryRecord],
    record_type: str,
) -> None:
    record = historical_records[record_type]

    with pytest.raises(DBAPIError) as error, db_connection.begin_nested():
        db_connection.execute(
            record.relation.update()
            .where(record.relation.c.id == record.record_id)
            .values({record.field: "tampered"})
        )

    assert error.value.orig.sqlstate == "42501"

    assert (
        read_record(
            db_connection,
            record,
        )
        == record.original_value
    )


@pytest.mark.parametrize("record_type", RECORD_TYPES)
def test_historical_record_delete_rejected(
    db_connection: Connection,
    historical_records: dict[str, HistoryRecord],
    record_type: str,
) -> None:
    record = historical_records[record_type]

    with pytest.raises(DBAPIError) as error, db_connection.begin_nested():
        db_connection.execute(
            record.relation.delete().where(record.relation.c.id == record.record_id)
        )

    assert error.value.orig.sqlstate == "42501"

    assert (
        read_record(
            db_connection,
            record,
        )
        == record.original_value
    )
