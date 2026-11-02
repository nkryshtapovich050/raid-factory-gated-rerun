"""SPEC-EPIC-4-01 — raid summary: top risks and new this week.

Story EPIC-4-01. Covers REQ-013 (top risks, new items).
"""
import io
import json
from datetime import date, datetime

from helpers import log_path, new_project

TODAY_SUM = date(2026, 10, 14)


def _ts(d):
    return datetime.combine(d, datetime.min.time()).isoformat(timespec="seconds")


def _item(id_, type_, severity, raised, status="Open", owner="Sean Murphy", due_date=None):
    return {
        "id": id_, "type": type_, "title": f"Item {id_}",
        "description": "", "owner": owner, "severity": severity,
        "due_date": due_date, "status": status,
        "sources": [{"excerpt": "source text", "date": "2026-10-07"}],
        "history": [
            {"kind": "created", "timestamp": _ts(raised), "user": "Sean Murphy"},
            {"kind": "updated", "timestamp": _ts(raised), "user": "Sean Murphy",
             "field": "description", "old": "", "new": ""},
        ],
    }


def _write_log(folder, items):
    nums = {"Risk": 20, "Assumption": 20, "Issue": 20, "Dependency": 20}
    data = {"schema_version": 1, "next_number": nums, "items": items}
    log_path(folder).write_text(json.dumps(data, indent=2), encoding="utf-8")


def _run_summary(folder):
    from raid.cli import main
    out = io.StringIO()
    code = main(["summary"], today=TODAY_SUM, stdin=io.StringIO(), stdout=out,
                project_dir=folder)
    return code, out.getvalue()


def test_top_risks_high_before_medium(tmp_path):
    """REQ-013: R-001 (High) appears before R-002 (Medium) in Top Risks."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item("R-001", "Risk", "High", date(2026, 10, 7)),
        _item("R-002", "Risk", "Medium", date(2026, 10, 7)),
    ])
    code, output = _run_summary(folder)
    assert code == 0
    r1_pos = output.find("R-001")
    r2_pos = output.find("R-002")
    assert r1_pos < r2_pos


def test_assumption_not_in_top_risks(tmp_path):
    """REQ-013: Assumption not in Top Risks."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("A-001", "Assumption", "High", date(2026, 10, 7))])
    code, output = _run_summary(folder)
    assert code == 0
    top_risks_section = output.split("## New This Week")[0]
    assert "A-001" not in top_risks_section


def test_closed_risk_not_in_top_risks(tmp_path):
    """REQ-013: Closed Risk not in Top Risks."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-003", "Risk", "High", date(2026, 10, 7), status="Closed")])
    code, output = _run_summary(folder)
    assert code == 0
    top_risks_section = output.split("## New This Week")[0]
    assert "R-003" not in top_risks_section


def test_new_this_week_boundary(tmp_path):
    """REQ-013: raised 7 days ago listed; raised 8 days ago not listed."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item("R-001", "Risk", "Medium", date(2026, 10, 7)),   # 7 days ago → listed
        _item("R-002", "Risk", "Medium", date(2026, 10, 6)),   # 8 days ago → not listed
    ])
    code, output = _run_summary(folder)
    assert code == 0
    new_section = output.split("## New This Week")[1].split("##")[0]
    assert "R-001" in new_section
    assert "R-002" not in new_section


def test_new_this_week_includes_today(tmp_path):
    """REQ-013: raised today is listed under New This Week."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Medium", TODAY_SUM)])
    code, output = _run_summary(folder)
    assert code == 0
    new_section = output.split("## New This Week")[1].split("##")[0]
    assert "R-001" in new_section


def test_summary_writes_file(tmp_path):
    """REQ-013: raid-summary-YYYY-MM-DD.md written; log byte-identical."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "High", date(2026, 10, 7))])
    before_log = log_path(folder).read_bytes()
    code, _ = _run_summary(folder)
    assert code == 0
    assert (folder / "raid-summary-2026-10-14.md").exists()
    assert log_path(folder).read_bytes() == before_log


def test_summary_replaces_same_day(tmp_path):
    """REQ-013: running summary again same day replaces the file."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "High", date(2026, 10, 7))])
    _run_summary(folder)
    _run_summary(folder)
    # Only one summary file should exist for this date
    files = list(folder.glob("raid-summary-*.md"))
    assert len(files) == 1


def test_empty_sections_say_none(tmp_path):
    """REQ-013: no new items → 'New This Week' section says 'None.'"""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Medium", date(2026, 9, 1))])  # old item
    code, output = _run_summary(folder)
    assert code == 0
    new_section = output.split("## New This Week")[1].split("##")[0]
    assert "None." in new_section
