"""SPEC-EPIC-2-01 — List and show items.
Story EPIC-2-01. Covers REQ-013.
"""
from datetime import date

import pytest

from raid.cli import cmd_list, cmd_show
from tests.conftest import make_log, open_risk_item


TODAY = date(2026, 11, 20)


def _closed_item(**overrides):
    item = open_risk_item(id="I-001", title="Test env down", type="Issue")
    item["status"] = "Closed"
    item["closed_date"] = "2026-11-01"
    item.update(overrides)
    return item


def test_list_excludes_closed_by_default(tmp_path, capsys):
    log = make_log(tmp_path, [
        open_risk_item(id="R-001"),
        open_risk_item(id="R-002", title="Risk 2"),
        _closed_item(),
    ])
    result = cmd_list(all_items=False, today=TODAY, log_path=log)
    assert result == 0
    out = capsys.readouterr().out
    assert "R-001" in out
    assert "R-002" in out
    assert "I-001" not in out


def test_list_all_includes_closed(tmp_path, capsys):
    log = make_log(tmp_path, [
        open_risk_item(id="R-001"),
        _closed_item(),
    ])
    result = cmd_list(all_items=True, today=TODAY, log_path=log)
    assert result == 0
    out = capsys.readouterr().out
    assert "R-001" in out
    assert "I-001" in out


def test_list_empty_log_no_error(tmp_path, capsys):
    log = make_log(tmp_path, [])
    result = cmd_list(today=TODAY, log_path=log)
    assert result == 0


def test_show_displays_all_fields(tmp_path, capsys):
    item = open_risk_item()
    log = make_log(tmp_path, [item])
    result = cmd_show("R-001", log_path=log)
    assert result == 0
    out = capsys.readouterr().out
    assert "source_excerpt" in out
    assert "change_history" in out
    assert "Security review" in out


def test_show_unknown_id_exits_nonzero(tmp_path):
    log = make_log(tmp_path, [])
    result = cmd_show("R-999", log_path=log)
    assert result == 1
