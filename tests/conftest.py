"""Shared pytest fixtures and helpers for all spec test files."""
import json
from datetime import date
from pathlib import Path

import pytest


FIXED_TODAY = date(2026, 11, 20)


@pytest.fixture
def today() -> date:
    return FIXED_TODAY


# ------------------------------------------------------------------
# File helpers — always write to tmp_path, never to project root
# ------------------------------------------------------------------

def make_pending(tmp_path: Path, proposals: list[dict]) -> Path:
    """Write proposals as {"proposals": [...]} to tmp_path/pending.json."""
    p = tmp_path / "pending.json"
    p.write_text(json.dumps({"proposals": proposals}), encoding="utf-8")
    return p


def make_log(tmp_path: Path, items: list[dict] | None = None) -> Path:
    """Write items (default: []) to tmp_path/raid-log.json."""
    log = tmp_path / "raid-log.json"
    log.write_text(json.dumps(items or []), encoding="utf-8")
    return log


# ------------------------------------------------------------------
# Canonical item shapes used across test files
# ------------------------------------------------------------------

def risk_proposal(**overrides) -> dict:
    p = {
        "type": "Risk",
        "title": "Security review delay",
        "description": "The cloud tenant security review has not started.",
        "owner": "Tom",
        "severity": "High",
        "due_date": None,
        "source_excerpt": "client security review for the new cloud tenant hasn't started",
    }
    p.update(overrides)
    return p


def assumption_proposal(**overrides) -> dict:
    p = {
        "type": "Assumption",
        "title": "Legacy ERP export will be in CSV format",
        "description": "No confirmation from vendor.",
        "owner": "",
        "severity": "Medium",
        "due_date": None,
        "source_excerpt": "assuming the legacy ERP export will be available in CSV format",
    }
    p.update(overrides)
    return p


def dependency_proposal(**overrides) -> dict:
    p = {
        "type": "Dependency",
        "title": "Finance year-end close",
        "description": "Cutover depends on Acme finance finishing year-end.",
        "owner": "Acme Finance",
        "severity": "High",
        "due_date": "2026-10-25",
        "source_excerpt": "Cutover depends on Acme's finance team finishing year-end close",
    }
    p.update(overrides)
    return p


def open_risk_item(**overrides) -> dict:
    item = {
        "id": "R-001",
        "type": "Risk",
        "title": "Security review delay",
        "description": "The cloud tenant security review has not started.",
        "owner": "Tom",
        "severity": "High",
        "status": "Open",
        "due_date": None,
        "source_excerpt": "client security review for the new cloud tenant hasn't started",
        "created_date": "2026-11-20",
        "last_updated_date": "2026-11-20",
        "closed_date": None,
        "close_reason": None,
        "client_action": False,
        "change_history": [],
    }
    item.update(overrides)
    return item


@pytest.fixture
def open_risk() -> dict:
    return open_risk_item()


def make_1000_items() -> list[dict]:
    """Generate a 1,000-item fixture for performance tests."""
    items = []
    for n in range(1, 1001):
        items.append({
            "id": f"R-{n:03d}",
            "type": "Risk",
            "title": f"Risk item {n:04d}",
            "description": f"Description for risk {n}",
            "owner": "Sean" if n % 3 else None,
            "severity": ["High", "Medium", "Low"][n % 3],
            "status": "Open" if n % 7 else "Closed",
            "due_date": None,
            "source_excerpt": f"excerpt {n}",
            "created_date": "2026-11-01",
            "last_updated_date": "2026-11-15",
            "closed_date": None,
            "close_reason": None,
            "client_action": False,
            "change_history": [],
        })
    return items
