"""SPEC-EPIC-3-04 — raid flag: grouped output and no-flags message.

Story EPIC-3-04. Covers REQ-012 (complete command).
"""
from datetime import date

from test_spec_epic_3_01 import _write_log, _item, _run_flag, TODAY_FLAG
from helpers import log_path, new_project


def test_three_sections_all_present(tmp_path):
    """REQ-012: stale + overdue + unowned → all three section labels in output."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [
        _item("R-001", "Risk", "Open", date(2026, 10, 14)),             # stale
        _item("D-001", "Dependency", "Open",
              date(2026, 10, 25), due_date="2026-10-25"),               # overdue
        _item("A-001", "Assumption", "Open",
              date(2026, 10, 25), owner=""),                             # unowned
    ])
    code, output = _run_flag(folder)
    assert code == 0
    assert "Unowned" in output
    assert "Overdue" in output
    assert "Stale" in output


def test_no_flags_message(tmp_path):
    """REQ-012: no flagged items → 'No items require attention.'"""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open",
                               date(2026, 10, 25), owner="Sean Murphy")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "no items" in output.lower()


def test_item_in_both_overdue_and_stale(tmp_path):
    """REQ-012: item past due AND stale appears under both Overdue and Stale."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("D-001", "Dependency", "Open",
                               date(2026, 10, 1), due_date="2026-10-20")])
    code, output = _run_flag(folder)
    assert code == 0
    lines_with_d001 = [l for l in output.splitlines() if "D-001" in l]
    assert len(lines_with_d001) >= 2


def test_item_in_both_overdue_and_unowned(tmp_path):
    """REQ-012: item past due AND unowned appears under both Overdue and Unowned."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("D-001", "Dependency", "Open",
                               date(2026, 10, 25),
                               due_date="2026-10-25", owner="")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "D-001" in output
    assert "Overdue" in output
    assert "Unowned" in output


def test_flag_does_not_write(tmp_path):
    """ADR-001: log byte-identical after raid flag."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open", date(2026, 10, 14))])
    before = log_path(folder).read_bytes()
    _run_flag(folder)
    assert log_path(folder).read_bytes() == before


def test_empty_section_omitted(tmp_path):
    """Spec: only unowned items → no empty Overdue or Stale labels."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open",
                               date(2026, 10, 25), owner="")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "Unowned" in output
    assert "Overdue" not in output
    assert "Stale" not in output
