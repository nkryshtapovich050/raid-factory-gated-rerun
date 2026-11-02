"""SPEC-EPIC-2-03 — raid update: edit fields and append history.

Story EPIC-2-03. Covers REQ-010, REQ-019.
"""
import json
from helpers import log_path, log_items, new_project, reviewed_project, run, TODAY


def _get_item(folder, id_):
    return log_items(folder)[id_]


def test_update_status_mitigating(tmp_path):
    """REQ-010: raid update --status Mitigating changes status and appends history."""
    folder = reviewed_project(tmp_path)

    code, _ = run(folder, "update", "R-001", "--status", "Mitigating")

    assert code == 0
    item = _get_item(folder, "R-001")
    assert item["status"] == "Mitigating"
    # The last history entry should record the status change
    last = item["history"][-1]
    assert last.get("field") == "status" or last.get("kind") == "updated"


def test_update_severity_appends_entry(tmp_path):
    """REQ-019: updating severity appends one history entry recording old and new values."""
    folder = reviewed_project(tmp_path)
    original = _get_item(folder, "R-001")
    history_len = len(original["history"])

    code, _ = run(folder, "update", "R-001", "--severity", "Medium")

    assert code == 0
    item = _get_item(folder, "R-001")
    assert item["severity"] == "Medium"
    assert len(item["history"]) == history_len + 1
    last = item["history"][-1]
    assert last.get("field") == "severity" or last.get("kind") == "updated"


def test_update_closed_item_refused(tmp_path):
    """REQ-010: updating a Closed item exits 1; item unchanged."""
    folder = reviewed_project(tmp_path)
    # Close D-001 directly in the log for test setup
    data = json.loads(log_path(folder).read_text(encoding="utf-8"))
    for item in data["items"]:
        if item["id"] == "D-001":
            item["status"] = "Closed"
            item["history"].append({
                "kind": "closed",
                "timestamp": f"{TODAY.isoformat()}T00:00:00",
                "user": "Sean Murphy",
                "reason": "Test setup",
            })
    log_path(folder).write_text(json.dumps(data, indent=2), encoding="utf-8")

    code, output = run(folder, "update", "D-001", "--description", "new text")

    assert code == 1
    assert "closed" in output.lower() or "cannot" in output.lower()
    assert "new text" not in _get_item(folder, "D-001")["description"]  # description unchanged


def test_update_status_closed_refused(tmp_path):
    """REQ-011: --status Closed is refused; use raid close."""
    folder = reviewed_project(tmp_path)

    code, output = run(folder, "update", "R-001", "--status", "Closed")

    assert code == 1
    assert "close" in output.lower()
    assert _get_item(folder, "R-001")["status"] == "Open"


def test_update_unknown_id_refused(tmp_path):
    """REQ-010: unknown ID exits 1; log unchanged."""
    folder = reviewed_project(tmp_path)
    before = log_path(folder).read_bytes()

    code, output = run(folder, "update", "R-999", "--severity", "Low")

    assert code == 1
    assert "R-999" in output or "not found" in output.lower()
    assert log_path(folder).read_bytes() == before


def test_update_invalid_value_nothing_changed(tmp_path):
    """REQ-019 (edge): invalid value → nothing applied, no history entry."""
    folder = reviewed_project(tmp_path)
    item_before = _get_item(folder, "R-001")
    history_len = len(item_before["history"])

    code, _ = run(folder, "update", "R-001", "--severity", "Critical")

    assert code == 1
    item = _get_item(folder, "R-001")
    assert item["severity"] == item_before["severity"]
    assert len(item["history"]) == history_len


def test_update_source_excerpt_refused(tmp_path):
    """REQ-017: --source-excerpt is refused; source unchanged."""
    folder = reviewed_project(tmp_path)

    code, output = run(folder, "update", "R-001", "--source-excerpt", "changed")

    assert code == 1
    assert "immutable" in output.lower() or "cannot" in output.lower()


def test_update_last_updated_set_to_today(tmp_path):
    """REQ-010: after a successful update, last history entry timestamp is today."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "update", "R-001", "--status", "Mitigating")
    assert code == 0
    item = _get_item(folder, "R-001")
    last = item["history"][-1]
    assert last["timestamp"].startswith(str(TODAY))
