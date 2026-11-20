"""SPEC-EPIC-2-02 — Update item fields.
Story EPIC-2-02. Covers REQ-011, NFR-004.
"""
from datetime import date

import pytest

from raid import store
from raid.cli import cmd_update
from tests.conftest import make_log, open_risk_item


TODAY = date(2026, 11, 20)


def test_update_field_stored(tmp_path):
    log = make_log(tmp_path, [open_risk_item(severity="High")])
    result = cmd_update("R-001", ["severity=Medium"], today=TODAY, log_path=log)
    assert result == 0
    items = store.load(log)
    assert items[0]["severity"] == "Medium"


def test_update_history_recorded(tmp_path):
    log = make_log(tmp_path, [open_risk_item(severity="High")])
    cmd_update("R-001", ["severity=Medium"], today=TODAY, log_path=log)
    items = store.load(log)
    h = items[0]["change_history"]
    assert len(h) == 1
    assert h[0]["field"] == "severity"
    assert h[0]["old_value"] == "High"
    assert h[0]["new_value"] == "Medium"
    assert h[0]["changed_date"] == TODAY.isoformat()


def test_update_second_update_appends_history(tmp_path):
    log = make_log(tmp_path, [open_risk_item(severity="High")])
    cmd_update("R-001", ["severity=Medium"], today=TODAY, log_path=log)
    cmd_update("R-001", ["owner=Priya"], today=TODAY, log_path=log)
    items = store.load(log)
    assert len(items[0]["change_history"]) == 2


def test_update_only_named_field_changes(tmp_path):
    original = open_risk_item(severity="High")
    log = make_log(tmp_path, [original])
    cmd_update("R-001", ["severity=Low"], today=TODAY, log_path=log)
    items = store.load(log)
    item = items[0]
    assert item["severity"] == "Low"
    assert item["title"] == original["title"]
    assert item["type"] == original["type"]
    assert item["source_excerpt"] == original["source_excerpt"]


def test_update_last_updated_date_is_today(tmp_path):
    log = make_log(tmp_path, [open_risk_item(last_updated_date="2026-10-01")])
    cmd_update("R-001", ["severity=Low"], today=TODAY, log_path=log)
    items = store.load(log)
    assert items[0]["last_updated_date"] == TODAY.isoformat()


def test_update_unknown_id_exits_nonzero(tmp_path):
    log = make_log(tmp_path, [])
    result = cmd_update("R-999", ["severity=Low"], today=TODAY, log_path=log)
    assert result == 1


def test_update_closed_item_exits_nonzero(tmp_path):
    item = open_risk_item()
    item["status"] = "Closed"
    log = make_log(tmp_path, [item])
    result = cmd_update("R-001", ["severity=Low"], today=TODAY, log_path=log)
    assert result == 1
    # Log unchanged
    assert store.load(log)[0]["severity"] == "High"
