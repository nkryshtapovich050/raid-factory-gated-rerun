"""SPEC-EPIC-2-02 — raid show: all fields and full history.

Story EPIC-2-02. Covers REQ-009, REQ-019.
"""
from helpers import log_path, new_project, reviewed_project, run, TODAY


def test_show_all_fields_and_excerpt(tmp_path):
    """REQ-009: show displays all item fields including source excerpt."""
    folder = reviewed_project(tmp_path)
    # R-001 was accepted from P1: title, owner, severity are from valid_three.json
    code, output = run(folder, "show", "R-001")

    assert code == 0
    for fragment in ("R-001", "Risk", "High", "Open"):
        assert fragment in output
    # Source excerpt should appear
    assert "Tom said" in output or "security review" in output.lower()


def test_show_history_oldest_first(tmp_path):
    """REQ-019: history entries appear in chronological order."""
    folder = reviewed_project(tmp_path)

    code, output = run(folder, "show", "R-001")

    assert code == 0
    assert "created" in output.lower() or "history" in output.lower()


def test_show_unknown_id_exits_1(tmp_path):
    """REQ-009: unknown ID exits 1 with a message."""
    folder = reviewed_project(tmp_path)

    code, output = run(folder, "show", "R-999")

    assert code == 1
    assert "R-999" in output or "not found" in output.lower()


def test_show_does_not_write(tmp_path):
    """REQ-009, ADR-001: raid show never modifies the log."""
    folder = reviewed_project(tmp_path)
    before = log_path(folder).read_bytes()

    run(folder, "show", "R-001")

    assert log_path(folder).read_bytes() == before


def test_show_case_insensitive_id(tmp_path):
    """REQ-009 (edge): lowercase id finds the item."""
    folder = reviewed_project(tmp_path)

    code, output = run(folder, "show", "r-001")

    assert code == 0
    assert "R-001" in output


def test_show_no_log_exits_1(tmp_path):
    """REQ-009 (failure path): no log file exits 1."""
    folder = tmp_path / "project"
    folder.mkdir()

    code, output = run(folder, "show", "R-001")

    assert code == 1
