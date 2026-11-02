"""SPEC-EPIC-4-02 — raid summary: overdue, unowned, needs-decision sections.

Story EPIC-4-02. Covers REQ-013 (remaining sections).
"""
from datetime import date, datetime

from test_spec_epic_4_01 import _write_log, _item, _run_summary, TODAY_SUM
from helpers import new_project

TODAY_4_02 = date(2026, 10, 29)


def _ts(d):
    return datetime.combine(d, datetime.min.time()).isoformat(timespec="seconds")


def _item_with_last_update(id_, type_, severity, raised, last_update,
                           status="Open", owner="Sean Murphy", due_date=None):
    base = _item(id_, type_, severity, raised, status=status, owner=owner, due_date=due_date)
    # Add a second history entry to control last_changed_on
    base["history"].append({
        "kind": "updated", "timestamp": _ts(last_update), "user": "Sean Murphy",
        "field": "description", "old": "old", "new": "new",
    })
    return base


def _run(folder, today=TODAY_4_02):
    from raid.cli import main
    import io
    out = io.StringIO()
    code = main(["summary"], today=today, stdin=io.StringIO(), stdout=out,
                project_dir=folder)
    return code, out.getvalue()


def test_overdue_in_summary(tmp_path):
    """REQ-013: D-001 overdue appears in Overdue section."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item_with_last_update("D-001", "Dependency", "Medium",
                               date(2026, 10, 1), date(2026, 10, 25),
                               due_date="2026-10-25"),
    ])
    code, output = _run(folder)
    assert code == 0
    overdue_section = output.split("## Overdue")[1].split("##")[0]
    assert "D-001" in overdue_section


def test_unowned_in_summary(tmp_path):
    """REQ-013: R-002 unowned appears in Unowned Items section."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item_with_last_update("R-002", "Risk", "Medium",
                               date(2026, 10, 25), date(2026, 10, 25),
                               owner=""),
    ])
    code, output = _run(folder)
    assert code == 0
    unowned_section = output.split("## Unowned Items")[1].split("##")[0]
    assert "R-002" in unowned_section


def test_needs_decision_is_flagged_open(tmp_path):
    """REQ-013: R-001 Open and stale appears in Needs a Decision."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item_with_last_update("R-001", "Risk", "Medium",
                               date(2026, 10, 1), date(2026, 10, 1)),  # stale
    ])
    code, output = _run(folder)
    assert code == 0
    needs_section = output.split("## Needs a Decision")[1]
    assert "R-001" in needs_section


def test_closed_not_in_any_section(tmp_path):
    """REQ-013: I-001 Closed and overdue does not appear in Overdue or Needs a Decision."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item_with_last_update("I-001", "Issue", "High",
                               date(2026, 10, 1), date(2026, 10, 1),
                               status="Closed", due_date="2026-10-20"),
    ])
    code, output = _run(folder)
    assert code == 0
    overdue_section = output.split("## Overdue")[1].split("##")[0]
    assert "I-001" not in overdue_section
    needs_section = output.split("## Needs a Decision")[1]
    assert "I-001" not in needs_section


def test_needs_decision_excludes_closed(tmp_path):
    """REQ-013: Closed flagged item not in Needs a Decision."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item_with_last_update("R-001", "Risk", "High",
                               date(2026, 10, 1), date(2026, 10, 1),
                               status="Closed"),
    ])
    code, output = _run(folder)
    assert code == 0
    needs_section = output.split("## Needs a Decision")[1]
    assert "R-001" not in needs_section


def test_empty_sections_say_none(tmp_path):
    """REQ-013: no overdue or unowned items → sections say 'None.'"""
    folder = new_project(tmp_path, fixture=None)
    # Item with owner, no due_date, not stale → no flags at all
    _write_log(folder, [
        _item_with_last_update("R-001", "Risk", "Medium",
                               date(2026, 10, 25), date(2026, 10, 25)),
    ])
    code, output = _run(folder)
    assert code == 0
    overdue_section = output.split("## Overdue")[1].split("##")[0]
    assert "None." in overdue_section
    unowned_section = output.split("## Unowned Items")[1].split("##")[0]
    assert "None." in unowned_section
