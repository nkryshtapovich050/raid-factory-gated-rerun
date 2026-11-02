"""SPEC-EPIC-3-01 — raid flag: stale items.

Story EPIC-3-01. Covers REQ-012(c).
"""
import io
import json
from datetime import date, datetime

from helpers import log_path, new_project

TODAY_FLAG = date(2026, 10, 29)


def _write_log(folder, items):
    nums = {"Risk": 10, "Assumption": 10, "Issue": 10, "Dependency": 10}
    data = {"schema_version": 1, "next_number": nums, "items": items}
    log_path(folder).write_text(json.dumps(data, indent=2), encoding="utf-8")


def _item(id_, type_, status, last_updated, due_date=None, owner="Sean Murphy"):
    ts = datetime.combine(last_updated, datetime.min.time()).isoformat(timespec="seconds")
    return {
        "id": id_, "type": type_, "title": f"Item {id_}",
        "description": "test", "owner": owner if owner else "",
        "severity": "Medium", "due_date": due_date, "status": status,
        "sources": [{"excerpt": "test source", "date": "2026-10-07"}],
        "history": [
            {"kind": "created", "timestamp": "2026-10-01T00:00:00", "user": "Sean Murphy"},
            {"kind": "updated", "timestamp": ts, "user": "Sean Murphy",
             "field": "description", "old": "old", "new": "test"},
        ],
    }


def _run_flag(folder, flag_today=TODAY_FLAG):
    from raid.cli import main
    out = io.StringIO()
    code = main(["flag"], today=flag_today, stdin=io.StringIO(), stdout=out,
                project_dir=folder)
    return code, out.getvalue()


def test_stale_at_15_days(tmp_path):
    """REQ-012: item last_updated 15 days ago is stale."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open", date(2026, 10, 14))])
    code, output = _run_flag(folder)
    assert code == 0
    assert "R-001" in output


def test_not_stale_at_13_days(tmp_path):
    """REQ-012: item last_updated 13 days ago is not stale."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open", date(2026, 10, 16))])
    code, output = _run_flag(folder)
    assert code == 0
    assert "R-001" not in output


def test_closed_item_not_stale(tmp_path):
    """REQ-012: Closed item last_updated 28 days ago is not flagged."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Closed", date(2026, 10, 1))])
    code, output = _run_flag(folder)
    assert code == 0
    assert "R-001" not in output


def test_flag_does_not_write(tmp_path):
    """ADR-001: log byte-identical after raid flag."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open", date(2026, 10, 14))])
    before = log_path(folder).read_bytes()
    _run_flag(folder)
    assert log_path(folder).read_bytes() == before


def test_no_stale_items_no_output(tmp_path):
    """REQ-012: no stale items → 'No items require attention'."""
    folder = new_project(tmp_path, fixture=None)
    _write_log(folder, [_item("R-001", "Risk", "Open", date(2026, 10, 25))])
    code, output = _run_flag(folder)
    assert code == 0
    assert "no items" in output.lower()


def test_pure_function_no_io(tmp_path):
    """flags() works with a list of item dicts, no filesystem."""
    from raid.flagger import flags
    items = [_item("R-001", "Risk", "Open", date(2026, 10, 14))]
    result = flags(items, TODAY_FLAG)
    assert "R-001" in result
    assert "stale" in result["R-001"]
