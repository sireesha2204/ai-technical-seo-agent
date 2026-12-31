"""Run PostgreSQL integration tests with temporary credentials."""

import os
import subprocess
import sys
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    password = getpass("Enter test application user password: ")

    if not password:
        raise SystemExit("Password cannot be empty.")

    environment = os.environ.copy()
    environment["SEO_AGENT_TEST_DB_PASSWORD"] = password

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "backend/tests/integration/postgresql",
                "-v",
            ],
            cwd=ROOT,
            env=environment,
            check=False,
        )

        raise SystemExit(result.returncode)

    finally:
        environment.pop("SEO_AGENT_TEST_DB_PASSWORD", None)


if __name__ == "__main__":
    main()
