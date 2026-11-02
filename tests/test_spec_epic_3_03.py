"""SPEC-EPIC-3-03 — raid flag: unowned items.

Story EPIC-3-03. Covers REQ-012(a).
"""
from datetime import date

from test_spec_epic_3_01 import _write_log, _item, _run_flag, TODAY_FLAG
from helpers import new_project


def test_empty_owner_unowned(tmp_path):
    """REQ-012: owner="" appears in unowned section."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-002", "Risk", "Open",
                               date(2026, 10, 25), owner="")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "R-002" in output


def test_whitespace_owner_unowned(tmp_path):
    """REQ-012: owner with only spaces is unowned."""
    from raid.flagger import flags
    item = _item("R-001", "Risk", "Open", date(2026, 10, 25), owner="   ")
    result = flags([item], TODAY_FLAG)
    assert "R-001" in result
    assert "unowned" in result["R-001"]


def test_non_empty_owner_not_unowned(tmp_path):
    """REQ-012: owner='Sean Murphy' is not in unowned section."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open",
                               date(2026, 10, 25), owner="Sean Murphy")])
    code, output = _run_flag(folder)
    assert code == 0
    assert "R-001" not in output


def test_closed_unowned_not_flagged(tmp_path):
    """REQ-012: Closed item with empty owner is not flagged."""
    from raid.flagger import flags
    item = _item("R-001", "Risk", "Closed", date(2026, 10, 25), owner="")
    result = flags([item], TODAY_FLAG)
    assert "R-001" not in result
