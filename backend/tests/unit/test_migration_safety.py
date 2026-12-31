"""Verify migration runner safety controls without database writes."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("database", "action", "expected_message"),
    [
        (
            "unauthorized_database",
            "current",
            "Unauthorized database.",
        ),
        (
            "seo_agent_test",
            "unauthorized_action",
            "Unauthorized migration action.",
        ),
        (
            "seo_agent_dev",
            "revision",
            "Initial revision generation requires seo_agent_test.",
        ),
        (
            "seo_agent_dev",
            "upgrade-test",
            "Initial revision generation requires seo_agent_test.",
        ),
        (
            "seo_agent_dev",
            "status-preview",
            "Test database required.",
        ),
        (
            "seo_agent_dev",
            "status-upgrade",
            "Test database required.",
        ),
        (
            "seo_agent_test",
            "upgrade-dev",
            "Development database required.",
        ),
        (
            "seo_agent_dev",
            "upgrade-dev",
            "Verified backup path required.",
        ),
    ],
)
def test_unsafe_migration_requests_rejected(
    database: str,
    action: str,
    expected_message: str,
) -> None:
    environment = os.environ.copy()

    environment.pop("SEO_AGENT_DEV_BACKUP_FILE", None)
    environment.pop("MIGRATION_DATABASE_URL", None)

    # Fixed executable and predefined test arguments; no shell.
    result = subprocess.run(  # noqa: S603
        [
            sys.executable,
            str(ROOT / "scripts" / "run_migration.py"),
            database,
            action,
        ],
        cwd=ROOT,
        env=environment,
        input="",
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
        shell=False,
    )

    output = result.stdout + result.stderr

    assert result.returncode != 0
    assert expected_message in output
    assert "Enter migration user password:" not in output
