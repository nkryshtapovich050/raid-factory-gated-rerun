"""SPEC-EPIC-2-01 — raid list with type / owner / status / severity filters.

Story EPIC-2-01. Covers REQ-008.
Test items are written directly to the log (bypassing the CLI) so each test can
set the desired status/severity without depending on update or close commands that
are not yet built.
"""
import json
from pathlib import Path

from helpers import log_path, run


def _make_item(id_, type_, owner, severity, status="Open"):
    prefix = id_[0]
    return {
        "id": id_,
        "type": type_,
        "title": f"Test item {id_}",
        "description": "",
        "owner": owner,
        "severity": severity,
        "due_date": None,
        "status": status,
        "sources": [{"excerpt": "Test excerpt", "date": "2026-10-07"}],
        "history": [
            {"kind": "created", "timestamp": "2026-10-07T00:00:00", "user": "Sean Murphy"}
        ],
    }


def _write_log(folder, items):
    """Write a log directly without going through the CLI."""
    prefixes = {"R": "Risk", "A": "Assumption", "I": "Issue", "D": "Dependency"}
    nums = {t: 0 for t in prefixes.values()}
    for item in items:
        t = prefixes.get(item["id"][0])
        if t:
            nums[t] = max(nums[t], int(item["id"][2:]))
    data = {
        "schema_version": 1,
        "next_number": {t: n + 1 for t, n in nums.items()},
        "items": items,
    }
    log_path(folder).write_text(json.dumps(data, indent=2), encoding="utf-8")


def _project_with_items(tmp_path):
    folder = tmp_path / "project"
    folder.mkdir()
    _write_log(folder, [
        _make_item("R-001", "Risk",       "Sean Murphy", "High",   "Open"),
        _make_item("A-001", "Assumption", "Priya Nair",  "Medium", "Open"),
        _make_item("I-001", "Issue",      "Priya Nair",  "Medium", "Mitigating"),
        _make_item("D-001", "Dependency", "Sean Murphy", "Low",    "Closed"),
    ])
    return folder


def test_list_default_shows_non_closed(tmp_path):
    """REQ-008: default list excludes Closed items."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list")

    assert code == 0
    assert "R-001" in output
    assert "A-001" in output
    assert "I-001" in output
    assert "D-001" not in output  # Closed


def test_list_type_filter(tmp_path):
    """REQ-008: --type Risk shows only Risk items."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--type", "Risk")

    assert code == 0
    assert "R-001" in output
    assert "A-001" not in output
    assert "I-001" not in output


def test_list_owner_exact_case_insensitive(tmp_path):
    """REQ-008: --owner "Priya Nair" exact match, case-insensitive."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--owner", "Priya Nair")
    assert code == 0
    assert "A-001" in output
    assert "I-001" in output
    assert "R-001" not in output

    code2, output2 = run(folder, "list", "--owner", "priya nair")
    assert code2 == 0
    assert "A-001" in output2
    assert "I-001" in output2


def test_list_status_filter(tmp_path):
    """REQ-008: --status Mitigating shows only Mitigating items."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--status", "Mitigating")

    assert code == 0
    assert "I-001" in output
    assert "R-001" not in output
    assert "A-001" not in output


def test_list_severity_filter(tmp_path):
    """REQ-008: --severity High shows only High items."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--severity", "High")

    assert code == 0
    assert "R-001" in output
    assert "A-001" not in output
    assert "I-001" not in output


def test_list_status_closed_shows_closed(tmp_path):
    """REQ-008: --status Closed shows only Closed items."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--status", "Closed")

    assert code == 0
    assert "D-001" in output
    assert "R-001" not in output


def test_list_empty_owner_refused(tmp_path):
    """REQ-008: --owner "" is refused with a hint (edge case)."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--owner", "")

    assert code == 1
    assert "flag" in output.lower()


def test_list_no_matches_exits_zero(tmp_path):
    """REQ-008: no matches → message "No items found" and exit 0."""
    folder = _project_with_items(tmp_path)

    code, output = run(folder, "list", "--owner", "Lena")

    assert code == 0
    assert "no items" in output.lower() or "not found" in output.lower()


def test_list_does_not_write(tmp_path):
    """REQ-008, ADR-001: raid list never modifies the log."""
    folder = _project_with_items(tmp_path)
    before = log_path(folder).read_bytes()

    run(folder, "list")

    assert log_path(folder).read_bytes() == before
