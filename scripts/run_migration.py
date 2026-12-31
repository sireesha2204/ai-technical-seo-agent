"""Controlled local database migration runner."""

import os
import sys
from getpass import getpass
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]

ALLOWED_DATABASES = {
    "seo_agent_dev",
    "seo_agent_test",
}

ALLOWED_ACTIONS = {
    "current",
    "revision",
    "preview",
    "upgrade-test",
    "status-preview",
    "status-upgrade",
    "upgrade-dev",
}


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: run_migration.py DATABASE ACTION (see ALLOWED_ACTIONS)")

    database = sys.argv[1]
    action = sys.argv[2]

    if database not in ALLOWED_DATABASES:
        raise SystemExit("Unauthorized database.")

    if action not in ALLOWED_ACTIONS:
        raise SystemExit("Unauthorized migration action.")

    if action in {"revision", "preview", "upgrade-test"} and database != "seo_agent_test":
        raise SystemExit("Initial revision generation requires seo_agent_test.")

    if action in {"status-preview", "status-upgrade"} and database != "seo_agent_test":
        raise SystemExit("Test database required.")

    config = Config(str(ROOT / "alembic.ini"))

    if action == "upgrade-dev":
        if database != "seo_agent_dev":
            raise SystemExit("Development database required.")

        scripts = ScriptDirectory.from_config(config)

        if scripts.get_heads() != ["6b2f4d9a01ce"]:
            raise SystemExit("Unexpected migration head.")

        revision = scripts.get_revision("6b2f4d9a01ce")

        if revision is None or revision.down_revision != "145c8d59e56b":
            raise SystemExit("Unexpected migration ancestry.")

        backup_value = os.environ.get("SEO_AGENT_DEV_BACKUP_FILE")

        if not backup_value:
            raise SystemExit("Verified backup path required.")

        backup = Path(backup_value).resolve()

        if not backup.is_file() or backup.stat().st_size == 0:
            raise SystemExit("Database backup missing or empty.")

        if backup.is_relative_to(ROOT):
            raise SystemExit("Backup must be outside the repository.")

        with backup.open("rb") as archive:
            if archive.read(5) != b"PGDMP":
                raise SystemExit("Invalid backup archive.")

        confirmation = input("Type APPLY DEV seo_agent_dev to continue: ")

        if confirmation != "APPLY DEV seo_agent_dev":
            raise SystemExit("Migration cancelled.")

        config.attributes["development_initial_upgrade"] = True

    if action in {"status-preview", "status-upgrade"}:
        scripts = ScriptDirectory.from_config(config)

        if scripts.get_heads() != ["6b2f4d9a01ce"]:
            raise SystemExit("Unexpected migration head.")

        revision = scripts.get_revision("6b2f4d9a01ce")

        if revision is None or revision.down_revision != "145c8d59e56b":
            raise SystemExit("Unexpected revision ancestry.")

    if action == "status-upgrade":
        confirmation = input("Type APPLY STATUS TEST to continue: ")

        if confirmation != "APPLY STATUS TEST":
            raise SystemExit("Migration cancelled.")

        config.attributes["project_status_upgrade"] = True

    if action == "revision":
        scripts = ScriptDirectory.from_config(config)

        if scripts.get_heads():
            raise SystemExit("Existing migration revisions detected. Review required.")

        config.attributes["initial_revision_only"] = True

    if action == "upgrade-test":
        expected_revision = "145c8d59e56b"
        scripts = ScriptDirectory.from_config(config)

        if scripts.get_heads() != [expected_revision]:
            raise SystemExit("Unexpected migration revision.")

        revision = scripts.get_revision(expected_revision)

        if revision is None or revision.down_revision is not None:
            raise SystemExit("Expected initial revision.")

        confirmation = input("Type APPLY seo_agent_test to continue: ")

        if confirmation != "APPLY seo_agent_test":
            raise SystemExit("Migration cancelled.")

        config.attributes["initial_test_upgrade"] = True

    password = getpass("Enter migration user password: ")

    if not password:
        raise SystemExit("Password cannot be empty.")

    url = URL.create(
        drivername="postgresql+psycopg",
        username="seo_agent_migrator",
        password=password,
        host="127.0.0.1",
        port=5432,
        database=database,
    )

    previous_url = os.environ.get("MIGRATION_DATABASE_URL")

    os.environ["MIGRATION_DATABASE_URL"] = url.render_as_string(hide_password=False)

    try:
        if action == "current":
            command.current(config)

        elif action == "upgrade-dev":
            command.upgrade(config, "6b2f4d9a01ce")

        elif action == "status-preview":
            command.upgrade(
                config,
                "145c8d59e56b:6b2f4d9a01ce",
                sql=True,
            )

        elif action == "status-upgrade":
            command.upgrade(config, "6b2f4d9a01ce")

        elif action == "upgrade-test":
            command.upgrade(config, "145c8d59e56b")

        elif action == "preview":
            command.upgrade(config, "head", sql=True)

        elif action == "revision":
            command.revision(
                config,
                message="initial_read_only_foundation",
                autogenerate=True,
            )

    finally:
        if previous_url is None:
            os.environ.pop("MIGRATION_DATABASE_URL", None)
        else:
            os.environ["MIGRATION_DATABASE_URL"] = previous_url


if __name__ == "__main__":
    main()
