"""SPEC-EPIC-3-02 — Filter list by owner.
Story EPIC-3-02. Covers REQ-009.
"""
from datetime import date

import pytest

from raid.cli import cmd_list
from tests.conftest import make_log, open_risk_item


TODAY = date(2026, 11, 20)


def _item(item_id, owner, status="Open"):
    item = open_risk_item(id=item_id, owner=owner)
    item["status"] = status
    return item


def test_owner_filter_case_insensitive(tmp_path, capsys):
    log = make_log(tmp_path, [
        _item("R-001", "Priya Nair"),
        _item("R-002", "Sean Murphy"),
    ])
    cmd_list(owner="PRIYA", today=TODAY, log_path=log)
    out = capsys.readouterr().out
    assert "R-001" in out
    assert "R-002" not in out


def test_owner_filter_substring(tmp_path, capsys):
    log = make_log(tmp_path, [_item("R-001", "Priya Nair")])
    cmd_list(owner="nair", today=TODAY, log_path=log)
    out = capsys.readouterr().out
    assert "R-001" in out


def test_owner_filter_no_match_empty_ok(tmp_path, capsys):
    log = make_log(tmp_path, [_item("R-001", "Sean Murphy")])
    result = cmd_list(owner="lena", today=TODAY, log_path=log)
    assert result == 0  # not an error


def test_owner_filter_excludes_other_owners(tmp_path, capsys):
    log = make_log(tmp_path, [
        _item("R-001", "Priya Nair"),
        _item("R-002", "Sean Murphy"),
        _item("A-001", ""),  # unowned
    ])
    cmd_list(owner="priya", today=TODAY, log_path=log)
    out = capsys.readouterr().out
    assert "R-001" in out
    assert "R-002" not in out
    assert "A-001" not in out


def test_owner_filter_with_all_flag(tmp_path, capsys):
    log = make_log(tmp_path, [
        _item("R-001", "Priya Nair"),
        _item("I-001", "Priya Nair", status="Closed"),
    ])
    cmd_list(all_items=True, owner="priya", today=TODAY, log_path=log)
    out = capsys.readouterr().out
    assert "R-001" in out
    assert "I-001" in out
