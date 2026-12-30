"""Verify the project engineering environment."""

import sys
from pathlib import Path

import pytest


@pytest.mark.unit
def test_python_version() -> None:
    """Verify the supported Python version."""
    assert sys.version_info[:2] == (3, 12)


@pytest.mark.unit
def test_virtual_environment() -> None:
    """Verify execution inside a virtual environment."""
    assert sys.prefix != sys.base_prefix


@pytest.mark.unit
def test_project_structure() -> None:
    """Verify the required architecture directories."""
    root = Path(__file__).resolve().parents[3]

    required_directories = [
        "backend/app/agents",
        "backend/app/skills",
        "backend/app/tools",
        "backend/app/workflows",
        "backend/app/core/security",
        "backend/tests",
        "docs",
        "frontend",
    ]

    for directory in required_directories:
        assert (root / directory).is_dir(), directory
