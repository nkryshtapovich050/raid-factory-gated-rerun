"""SPEC-EPIC-1-06 — type-specific fields: validation_method and blocking_party.

Story EPIC-1-06. Covers REQ-020, REQ-021.
"""
from helpers import log_items, run, new_project, write_pending


def _reviewed_four(tmp_path):
    """A project with R-001, A-001, I-001, D-001."""
    folder = new_project(tmp_path)
    write_pending(folder, [
        {"type": "Risk", "title": "Cloud security review risk",
         "description": "May delay.", "owner": "Sean Murphy",
         "severity": "High", "due_date": None,
         "source_excerpt": "Security review.", "source_date": "2026-10-07"},
        {"type": "Assumption", "title": "Legacy ERP export in CSV format",
         "description": "CSV assumed.", "owner": "Sean Murphy",
         "severity": "Medium", "due_date": None,
         "source_excerpt": "CSV export assumed.", "source_date": "2026-10-07"},
        {"type": "Issue", "title": "Test environment down",
         "description": "Test env down.", "owner": "Sean Murphy",
         "severity": "High", "due_date": None,
         "source_excerpt": "Test env down.", "source_date": "2026-10-07"},
        {"type": "Dependency", "title": "Cutover depends on Acme year-end",
         "description": "Waiting on Acme.", "owner": "Sean Murphy",
         "severity": "Medium", "due_date": None,
         "source_excerpt": "Depends on Acme.", "source_date": "2026-10-07"},
    ])
    code, _ = run(folder, "review", answers="a\na\na\na\n")
    assert code == 0
    return folder


def test_set_validation_method_on_assumption(tmp_path):
    """REQ-020: raid update A-001 --validation-method stores value; history entry added."""
    folder = _reviewed_four(tmp_path)
    code, _ = run(folder, "update", "A-001", "--validation-method",
                  "Confirm with vendor by 15 Nov 2026")
    assert code == 0
    item = log_items(folder)["A-001"]
    assert item.get("validation_method") == "Confirm with vendor by 15 Nov 2026"
    assert any(e.get("field") == "validation_method" for e in item["history"])


def test_set_blocking_party_on_dependency(tmp_path):
    """REQ-021: raid update D-001 --blocking-party stores value; history entry added."""
    folder = _reviewed_four(tmp_path)
    code, _ = run(folder, "update", "D-001", "--blocking-party", "Acme Finance Team")
    assert code == 0
    item = log_items(folder)["D-001"]
    assert item.get("blocking_party") == "Acme Finance Team"
    assert any(e.get("field") == "blocking_party" for e in item["history"])


def test_validation_method_on_risk_refused(tmp_path):
    """REQ-020: validation_method on a Risk exits 1; R-001 unchanged."""
    folder = _reviewed_four(tmp_path)
    code, output = run(folder, "update", "R-001", "--validation-method", "some method")
    assert code == 1
    assert "assumption" in output.lower()
    assert log_items(folder)["R-001"].get("validation_method") is None


def test_blocking_party_on_assumption_refused(tmp_path):
    """REQ-021: blocking_party on an Assumption exits 1."""
    folder = _reviewed_four(tmp_path)
    code, output = run(folder, "update", "A-001", "--blocking-party", "someone")
    assert code == 1
    assert "dependency" in output.lower()


def test_absent_validation_method_still_valid(tmp_path):
    """REQ-020: Assumption with no validation_method is listed and valid."""
    folder = _reviewed_four(tmp_path)
    code, output = run(folder, "list")
    assert code == 0
    assert "A-001" in output


def test_update_validation_method_appends_history(tmp_path):
    """REQ-019: two updates to validation_method produce two history entries."""
    folder = _reviewed_four(tmp_path)
    run(folder, "update", "A-001", "--validation-method", "first method")
    run(folder, "update", "A-001", "--validation-method", "second method")
    item = log_items(folder)["A-001"]
    vm_entries = [e for e in item["history"] if e.get("field") == "validation_method"]
    assert len(vm_entries) == 2
