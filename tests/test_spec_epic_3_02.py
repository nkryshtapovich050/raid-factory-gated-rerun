"""SPEC-EPIC-3-02 — raid flag: overdue items.

Story EPIC-3-02. Covers REQ-012(b).
"""
from datetime import date

from test_spec_epic_3_01 import _write_log, _item, _run_flag, TODAY_FLAG
from helpers import new_project


def test_overdue_past_due_date(tmp_path):
    """REQ-012: due_date=2026-10-25, today=2026-10-29: overdue."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("D-001", "Dependency", "Open",
                               date(2026, 10, 25), due_date="2026-10-25")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "D-001" in output


def test_not_overdue_today(tmp_path):
    """REQ-012: due_date=today is not overdue."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("D-001", "Dependency", "Open",
                               TODAY_FLAG, due_date=str(TODAY_FLAG))])
    code, output = _run_flag(folder)
    assert code == 0
    assert "D-001" not in output


def test_closed_not_overdue(tmp_path):
    """REQ-012: Closed item with past due_date is not flagged."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("D-001", "Dependency", "Closed",
                               date(2026, 10, 25), due_date="2026-10-25")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "D-001" not in output


def test_no_due_date_not_overdue(tmp_path):
    """REQ-012: item with null due_date is not flagged overdue."""
    folder = new_project(tmp_path, fixture=None)
    # Only give it a recent last_updated so it's not stale either
    _write_log(folder, [_item("D-001", "Dependency", "Open",
                               date(2026, 10, 25))])
    code, output = _run_flag(folder)
    assert code == 0
    assert "D-001" not in output


def test_item_both_stale_and_overdue(tmp_path):
    """REQ-012: item that is both stale and overdue gets both flags."""
    from raid.flagger import flags
    item = _item("D-001", "Dependency", "Open",
                 date(2026, 10, 1), due_date="2026-10-20")
    result = flags([item], TODAY_FLAG)
    assert "D-001" in result
    assert "stale" in result["D-001"]
    assert "overdue" in result["D-001"]
