"""Verify website performance measurement contracts."""

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import CheckConstraint, ForeignKeyConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import MeasurementType, PerformanceMeasurement


@pytest.mark.unit
def test_create_lab_measurement() -> None:
    measurement = PerformanceMeasurement(
        project_id=uuid4(),
        website_id=uuid4(),
        execution_id=uuid4(),
        evidence_id=uuid4(),
        page_url="https://example.com/",
        measurement_source="lighthouse",
        measurement_type="LAB",
        device_profile="mobile",
        performance_score=Decimal("89"),
        lcp_ms=Decimal("2300"),
        inp_ms=None,
        cls=Decimal("0.08"),
        tbt_ms=Decimal("150"),
        measurement_configuration={},
    )

    assert measurement.performance_score == Decimal("89")
    assert measurement.lcp_ms == Decimal("2300")
    assert measurement.inp_ms is None


@pytest.mark.unit
def test_create_field_measurement() -> None:
    measurement = PerformanceMeasurement(
        measurement_type="FIELD",
        lcp_ms=Decimal("2400"),
        inp_ms=Decimal("180"),
        cls=Decimal("0.07"),
        tbt_ms=None,
    )

    assert measurement.measurement_type == "FIELD"
    assert measurement.inp_ms == Decimal("180")
    assert measurement.tbt_ms is None


@pytest.mark.unit
@pytest.mark.parametrize("kind", list(MeasurementType))
def test_valid_measurement_type(
    kind: MeasurementType,
) -> None:
    measurement = PerformanceMeasurement(
        measurement_type=kind.value,
    )

    assert measurement.measurement_type == kind.value


@pytest.mark.unit
@pytest.mark.parametrize(
    "kind",
    ["UNKNOWN", "", "lab"],
)
def test_invalid_measurement_type(kind: str) -> None:
    with pytest.raises(ValueError):
        PerformanceMeasurement(measurement_type=kind)


@pytest.mark.unit
@pytest.mark.parametrize(
    "field",
    [
        "performance_score",
        "lcp_ms",
        "inp_ms",
        "cls",
        "tbt_ms",
        "ttfb_ms",
    ],
)
def test_negative_metric_rejected(field: str) -> None:
    with pytest.raises(ValueError):
        PerformanceMeasurement(**{field: Decimal("-1")})


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_nonfinite_metric_rejected(value: Decimal) -> None:
    with pytest.raises(ValueError):
        PerformanceMeasurement(lcp_ms=value)


@pytest.mark.unit
def test_invalid_numeric_value() -> None:
    with pytest.raises(ValueError):
        PerformanceMeasurement(lcp_ms="invalid")


@pytest.mark.unit
def test_invalid_performance_score() -> None:
    with pytest.raises(ValueError):
        PerformanceMeasurement(
            performance_score=Decimal("101"),
        )


@pytest.mark.unit
def test_unavailable_metrics_remain_null() -> None:
    measurement = PerformanceMeasurement(
        lcp_ms=None,
        inp_ms=None,
        cls=None,
        tbt_ms=None,
        ttfb_ms=None,
    )

    assert measurement.lcp_ms is None
    assert measurement.inp_ms is None
    assert measurement.cls is None
    assert measurement.tbt_ms is None
    assert measurement.ttfb_ms is None


@pytest.mark.unit
def test_zero_metric_is_preserved() -> None:
    measurement = PerformanceMeasurement(cls=Decimal("0"))

    assert measurement.cls == Decimal("0")
    assert measurement.cls is not None


@pytest.mark.unit
def test_performance_evidence_scope() -> None:
    constraint = next(
        item
        for item in PerformanceMeasurement.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_performance_measurements_evidence_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
        "execution_id",
        "evidence_id",
    ]


@pytest.mark.unit
def test_field_tbt_constraint() -> None:
    assert any(
        isinstance(item, CheckConstraint)
        and "measurement_type <> 'FIELD' OR tbt_ms IS NULL" in str(item.sqltext)
        for item in PerformanceMeasurement.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_performance_schema() -> None:
    ddl = str(CreateTable(PerformanceMeasurement.__table__).compile(dialect=postgresql.dialect()))

    assert "NUMERIC" in ddl
    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
