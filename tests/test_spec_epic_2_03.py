"""SPEC-EPIC-2-03 — Close items.
Story EPIC-2-03. Covers REQ-010.
"""
from datetime import date

import pytest

from raid import store
from raid.cli import cmd_close, cmd_list
from tests.conftest import make_log, open_risk_item


TODAY = date(2026, 11, 20)


def test_close_sets_status_closed(tmp_path):
    log = make_log(tmp_path, [open_risk_item()])
    result = cmd_close("R-001", "risk has passed", today=TODAY, log_path=log)
    assert result == 0
    items = store.load(log)
    assert items[0]["status"] == "Closed"


def test_close_records_date_and_reason(tmp_path):
    log = make_log(tmp_path, [open_risk_item()])
    cmd_close("R-001", "Security review completed", today=TODAY, log_path=log)
    items = store.load(log)
    assert items[0]["closed_date"] == TODAY.isoformat()
    assert items[0]["close_reason"] == "Security review completed"


def test_close_appends_history(tmp_path):
    log = make_log(tmp_path, [open_risk_item()])
    cmd_close("R-001", "done", today=TODAY, log_path=log)
    items = store.load(log)
    assert len(items[0]["change_history"]) == 1
    assert items[0]["change_history"][0]["new_value"] == "Closed"


def test_close_item_retained_in_log(tmp_path):
    log = make_log(tmp_path, [open_risk_item()])
    cmd_close("R-001", "done", today=TODAY, log_path=log)
    items = store.load(log)
    assert len(items) == 1
    assert items[0]["id"] == "R-001"


def test_close_excluded_from_default_list(tmp_path, capsys):
    log = make_log(tmp_path, [open_risk_item()])
    cmd_close("R-001", "done", today=TODAY, log_path=log)
    capsys.readouterr()  # discard "Closed R-001" from cmd_close
    cmd_list(all_items=False, today=TODAY, log_path=log)
    out = capsys.readouterr().out
    assert "R-001" not in out


def test_close_included_in_all_list(tmp_path, capsys):
    log = make_log(tmp_path, [open_risk_item()])
    cmd_close("R-001", "done", today=TODAY, log_path=log)
    cmd_list(all_items=True, today=TODAY, log_path=log)
    out = capsys.readouterr().out
    assert "R-001" in out


def test_close_unknown_id_exits_nonzero(tmp_path):
    log = make_log(tmp_path, [])
    result = cmd_close("R-999", "done", today=TODAY, log_path=log)
    assert result == 1


def test_close_already_closed_exits_nonzero(tmp_path):
    item = open_risk_item()
    item["status"] = "Closed"
    log = make_log(tmp_path, [item])
    result = cmd_close("R-001", "done again", today=TODAY, log_path=log)
    assert result == 1
