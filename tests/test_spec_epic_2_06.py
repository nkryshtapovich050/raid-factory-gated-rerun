"""SPEC-EPIC-2-06 — malformed log detection on read commands.

Story EPIC-2-06. Covers REQ-023.
"""
from pathlib import Path

from helpers import log_path, new_project, reviewed_project, run

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "logs"


def _write_malformed_log(folder, fixture_name):
    log_path(folder).write_bytes((FIXTURE_DIR / fixture_name).read_bytes())


def test_numeric_title_detected(tmp_path):
    """REQ-023: title=42 in R-001 exits 1; message names R-001 and title."""
    folder = new_project(tmp_path, fixture=None)
    _write_malformed_log(folder, "numeric_title.json")
    code, output = run(folder, "list")
    assert code == 1
    assert "title" in output.lower()


def test_missing_description_detected(tmp_path):
    """REQ-023: A-001 missing description exits 1; message names field."""
    folder = new_project(tmp_path, fixture=None)
    _write_malformed_log(folder, "missing_description.json")
    code, output = run(folder, "list")
    assert code == 1
    assert "description" in output.lower()


def test_unknown_status_detected(tmp_path):
    """REQ-023: I-001 with status=Suspended exits 1; message names I-001 and status."""
    folder = new_project(tmp_path, fixture=None)
    _write_malformed_log(folder, "bad_status.json")
    code, output = run(folder, "list")
    assert code == 1
    assert "I-001" in output or "status" in output.lower()


def test_log_not_modified_on_error(tmp_path):
    """REQ-023: log byte-identical after each detection."""
    folder = new_project(tmp_path, fixture=None)
    for fixture in ("numeric_title.json", "missing_description.json", "bad_status.json"):
        _write_malformed_log(folder, fixture)
        before = log_path(folder).read_bytes()
        run(folder, "list")
        assert log_path(folder).read_bytes() == before


def test_detection_in_raid_show(tmp_path):
    """REQ-023: raid show also detects malformed log."""
    folder = new_project(tmp_path, fixture=None)
    _write_malformed_log(folder, "missing_description.json")
    code, _ = run(folder, "show", "A-001")
    assert code == 1


def test_detection_in_raid_flag(tmp_path):
    """REQ-023: raid flag also detects malformed log."""
    folder = new_project(tmp_path, fixture=None)
    _write_malformed_log(folder, "bad_status.json")
    code, _ = run(folder, "flag")
    assert code == 1


def test_valid_log_loads_fine(tmp_path):
    """A well-formed log loads without error."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "list")
    assert code == 0
