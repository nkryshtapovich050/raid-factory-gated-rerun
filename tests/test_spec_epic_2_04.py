"""SPEC-EPIC-2-04 — raid close: status lifecycle and mandatory close reason.

Story EPIC-2-04. Covers REQ-011.
"""
from helpers import log_path, log_items, reviewed_project, run, TODAY


def _item(folder, id_):
    return log_items(folder)[id_]


def test_new_item_is_open(tmp_path):
    """REQ-011: accepted item starts with status=Open."""
    folder = reviewed_project(tmp_path)
    assert _item(folder, "R-001")["status"] == "Open"


def test_close_with_reason(tmp_path):
    """REQ-011: raid close sets status=Closed, closed_date=today, close_reason stored."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "close", "R-001", "--reason", "Risk has passed")
    assert code == 0
    item = _item(folder, "R-001")
    assert item["status"] == "Closed"
    assert item.get("closed_date") == str(TODAY)
    assert item.get("close_reason") == "Risk has passed"
    assert any(e.get("kind") == "closed" for e in item["history"])


def test_close_without_reason_refused(tmp_path):
    """REQ-011: --reason omitted exits 1; item unchanged."""
    folder = reviewed_project(tmp_path)
    before = log_path(folder).read_bytes()
    code, output = run(folder, "close", "R-001")
    assert code == 1
    assert "reason" in output.lower()
    assert log_path(folder).read_bytes() == before


def test_closed_item_not_in_default_list(tmp_path):
    """REQ-008: closed item excluded from default `raid list`."""
    folder = reviewed_project(tmp_path)
    run(folder, "close", "R-001", "--reason", "done")
    code, output = run(folder, "list")
    assert code == 0
    assert "R-001" not in output


def test_closed_item_in_status_closed_list(tmp_path):
    """REQ-008: closed item shown with `raid list --status Closed`."""
    folder = reviewed_project(tmp_path)
    run(folder, "close", "R-001", "--reason", "done")
    _, output = run(folder, "list", "--status", "Closed")
    assert "R-001" in output


def test_update_status_closed_refused(tmp_path):
    """REQ-011: `raid update --status Closed` exits 1 with pointer to raid close."""
    folder = reviewed_project(tmp_path)
    code, output = run(folder, "update", "R-001", "--status", "Closed")
    assert code == 1
    assert "close" in output.lower()


def test_close_already_closed_refused(tmp_path):
    """REQ-011: closing an already-Closed item exits 1; no new history entry."""
    folder = reviewed_project(tmp_path)
    run(folder, "close", "R-001", "--reason", "first")
    history_len = len(_item(folder, "R-001")["history"])
    code, output = run(folder, "close", "R-001", "--reason", "second")
    assert code == 1
    assert "closed" in output.lower()
    assert len(_item(folder, "R-001")["history"]) == history_len
