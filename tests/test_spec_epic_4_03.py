"""SPEC-EPIC-4-03 — raid summary: output constraints ≤50 lines, full type names.

Story EPIC-4-03. Covers REQ-013 (≤50 lines), REQ-014, NFR-009.
"""
from datetime import date, timedelta

from test_spec_epic_4_01 import _write_log, _run_summary, TODAY_SUM
from helpers import new_project


def _make_log(folder, n, today=TODAY_SUM):
    """Create n open Risk items with varied severity and due dates."""
    from datetime import datetime
    items = []
    severities = ["High", "Medium", "Low"]
    for i in range(1, n + 1):
        raised = today - timedelta(days=(i % 30))
        ts = datetime.combine(raised, datetime.min.time()).isoformat(timespec="seconds")
        due = (today - timedelta(days=i)).isoformat() if i % 3 == 0 else None
        items.append({
            "id": f"R-{i:03d}", "type": "Risk", "title": f"Risk item number {i:03d}",
            "description": "", "owner": "Sean Murphy" if i % 2 == 0 else "",
            "severity": severities[i % 3], "due_date": due, "status": "Open",
            "sources": [{"excerpt": "source text", "date": "2026-10-07"}],
            "history": [
                {"kind": "created", "timestamp": ts, "user": "Sean Murphy"},
                {"kind": "updated", "timestamp": ts, "user": "Sean Murphy",
                 "field": "description", "old": "", "new": ""},
            ],
        })
    nums = {t: n + 1 for t in ("Risk", "Assumption", "Issue", "Dependency")}
    from helpers import log_path
    import json
    log_path(folder).write_text(
        json.dumps({"schema_version": 1, "next_number": nums, "items": items}, indent=2),
        encoding="utf-8"
    )


def test_output_leq_50_lines_large_log(tmp_path):
    """NFR-009: 100-item log produces at most 50 lines of output."""
    folder = new_project(tmp_path, fixture=None)
    _make_log(folder, 100)
    code, output = _run_summary(folder)
    assert code == 0
    lines = [l for l in output.splitlines() if l.strip()]
    assert len(lines) <= 50, f"Got {len(lines)} non-empty lines"


def test_no_truncation_small_log(tmp_path):
    """NFR-009: 3-item log shows all items with no 'more items' line."""
    folder = new_project(tmp_path, fixture=None)
    _make_log(folder, 3)
    code, output = _run_summary(folder)
    assert code == 0
    assert "more item" not in output
    total_lines = len([l for l in output.splitlines() if l.strip()])
    assert total_lines <= 50


def test_full_type_names_in_output(tmp_path):
    """REQ-014: output uses 'Risk' not 'R-', 'High' not 'H', 'Open' not 'O'."""
    folder = new_project(tmp_path, fixture=None)
    _make_log(folder, 3)
    code, output = _run_summary(folder)
    assert code == 0
    # Type name present as a word
    assert "Risk" in output
    assert "High" in output or "Medium" in output or "Low" in output
    # No bare abbreviations as labels
    import re
    assert not re.search(r'\bH\b', output)
    assert not re.search(r'\bM\b', output)
    assert not re.search(r'\bL\b', output)


def test_valid_markdown_structure(tmp_path):
    """REQ-013: ## section headers present; list items use -."""
    folder = new_project(tmp_path, fixture=None)
    _make_log(folder, 3)
    code, output = _run_summary(folder)
    assert code == 0
    assert "## Top Risks" in output
    assert "## New This Week" in output
    assert "## Overdue" in output
    assert "## Unowned Items" in output
    assert "## Needs a Decision" in output
    item_lines = [l for l in output.splitlines() if l.startswith("- ")]
    assert len(item_lines) > 0


def test_more_line_counts_exact(tmp_path):
    """REQ-013: 'N more items' where N = qualifying - shown (max 5 shown)."""
    folder = new_project(tmp_path, fixture=None)
    # 8 risks, all high severity, owned, not stale → only in Top Risks
    from datetime import datetime
    items = []
    for i in range(1, 9):
        raised = TODAY_SUM - timedelta(days=i)
        ts = datetime.combine(raised, datetime.min.time()).isoformat(timespec="seconds")
        items.append({
            "id": f"R-{i:03d}", "type": "Risk", "title": f"Risk {i:03d}",
            "description": "", "owner": "Sean Murphy",
            "severity": "High", "due_date": None, "status": "Open",
            "sources": [{"excerpt": "source", "date": "2026-10-07"}],
            "history": [
                {"kind": "created", "timestamp": ts, "user": "Sean Murphy"},
                {"kind": "updated", "timestamp": ts, "user": "Sean Murphy",
                 "field": "description", "old": "", "new": ""},
            ],
        })
    nums = {"Risk": 9, "Assumption": 1, "Issue": 1, "Dependency": 1}
    from helpers import log_path
    import json
    log_path(folder).write_text(
        json.dumps({"schema_version": 1, "next_number": nums, "items": items}, indent=2),
        encoding="utf-8"
    )
    code, output = _run_summary(folder)
    assert code == 0
    top_risks = output.split("## Top Risks")[1].split("##")[0]
    assert "3 more item" in top_risks
