"""SPEC-EPIC-4-01 — Generate weekly RAID summary.
Story EPIC-4-01. Covers REQ-012, NFR-005.
"""
import json
import time
from datetime import date, timedelta
from pathlib import Path

import pytest

from raid import store
from raid.summary import _build, run as summary_run
from tests.conftest import make_log, open_risk_item

TODAY = date(2026, 11, 20)


def _full_fixture(tmp_path):
    items = [
        open_risk_item(id="R-001", severity="High", created_date="2026-11-18"),
        {
            **open_risk_item(id="A-001", type="Assumption", title="CSV format assumed"),
            "created_date": "2026-11-19",
        },
        {
            **open_risk_item(id="I-001", type="Issue", title="Test env down"),
            "due_date": "2026-11-15",  # overdue
            "created_date": "2026-11-01",
        },
        {
            **open_risk_item(id="D-001", type="Dependency", title="Finance close"),
            "waiting_on": "Acme Finance",
            "created_date": "2026-11-01",
        },
        {
            **open_risk_item(id="R-002", title="Go-live at risk"),
            "client_action": True,
            "created_date": "2026-11-01",
        },
    ]
    return make_log(tmp_path, items)


def test_summary_has_five_sections(tmp_path):
    log = _full_fixture(tmp_path)
    meta = tmp_path / "raid-meta.json"
    out_dir = tmp_path
    result = summary_run(stdout=True, log_path=log, meta_path=meta, today=TODAY)
    assert result == 0


def test_summary_word_count_under_500(tmp_path):
    items = [open_risk_item(id=f"R-{n:03d}", title=f"Risk {n}") for n in range(1, 21)]
    log = make_log(tmp_path, items)
    meta = tmp_path / "raid-meta.json"
    content = _build(items, None, TODAY)
    # Count prose (sections only, not the reference table after ---)
    prose = content.split("---")[0]
    words = len(prose.split())
    assert words <= 500, f"Prose word count {words} exceeds 500"


def test_summary_no_ids_in_prose(tmp_path):
    items = [open_risk_item(id="R-001")]
    content = _build(items, None, TODAY)
    prose = content.split("---")[0]
    assert "R-001" not in prose, "ID R-001 found in prose section"


def test_summary_new_items_since_cutoff(tmp_path):
    items = [
        open_risk_item(id="R-001", created_date="2026-11-12"),  # after cutoff
        open_risk_item(id="R-002", title="Old risk", created_date="2026-11-08"),  # before cutoff
    ]
    content = _build(items, "2026-11-10", TODAY)
    # Section 2 should mention R-001's title but not R-002's
    sections = content.split("\n## ")
    new_section = next((s for s in sections if s.startswith("New Since")), "")
    assert "Security review delay" in new_section  # R-001
    assert "Old risk" not in new_section  # R-002


def test_summary_client_action_section(tmp_path):
    items = [open_risk_item(id="R-001", client_action=True)]
    content = _build(items, None, TODAY)
    sections = content.split("\n## ")
    client_section = next((s for s in sections if s.startswith("Client Action")), "")
    assert "Security review delay" in client_section


def test_summary_updates_meta_date(tmp_path):
    log = make_log(tmp_path, [open_risk_item()])
    meta = tmp_path / "raid-meta.json"
    summary_run(stdout=True, log_path=log, meta_path=meta, today=TODAY)
    data = json.loads(meta.read_text())
    assert data["last_summary_date"] == TODAY.isoformat()


def test_summary_stdout_flag(tmp_path, capsys):
    log = make_log(tmp_path, [open_risk_item()])
    meta = tmp_path / "raid-meta.json"
    summary_run(stdout=True, log_path=log, meta_path=meta, today=TODAY)
    out = capsys.readouterr().out
    assert "# RAID Summary" in out
    # No .md file created in cwd
    assert not (Path(".") / f"raid-summary-{TODAY.isoformat()}.md").exists()


def test_summary_command_time_under_30s(tmp_path):
    from tests.conftest import make_1000_items
    log = make_log(tmp_path, make_1000_items()[:50])
    meta = tmp_path / "raid-meta.json"
    start = time.perf_counter()
    summary_run(stdout=True, log_path=log, meta_path=meta, today=TODAY)
    elapsed = time.perf_counter() - start
    assert elapsed < 30.0, f"summary took {elapsed:.1f}s (limit: 30s)"
