"""SPEC-EPIC-5-05 — Performance, portability, and test coverage.

Story EPIC-5-05. Covers NFR-001, NFR-007, NFR-008.
"""
import io
import json
import time
from datetime import date, datetime, timedelta
from pathlib import Path

from helpers import log_path, new_project, TODAY

_TIME_LIMIT = 2.0
_TODAY_PERF = date(2026, 10, 30)


def _make_log_500(folder):
    """Write a 500-item log with mixed types, statuses, severities, some overdue and stale."""
    items = []
    types = ["Risk", "Assumption", "Issue", "Dependency"]
    severities = ["High", "Medium", "Low"]
    statuses = ["Open", "Mitigating", "Closed"]

    for i in range(1, 501):
        item_type = types[i % 4]
        prefix = {"Risk": "R", "Assumption": "A", "Issue": "I", "Dependency": "D"}[item_type]
        severity = severities[i % 3]
        status = statuses[i % 3]
        raised = _TODAY_PERF - timedelta(days=(i % 60))
        ts = datetime.combine(raised, datetime.min.time()).isoformat(timespec="seconds")
        due = (_TODAY_PERF - timedelta(days=i % 10)).isoformat() if i % 4 == 0 else None
        owner = f"Owner {i}" if i % 3 != 0 else ""
        items.append({
            "id": f"{prefix}-{i:03d}", "type": item_type,
            "title": f"Item number {i:03d} for performance testing",
            "description": "Performance test item.", "owner": owner,
            "severity": severity, "due_date": due, "status": status,
            "sources": [{"excerpt": f"Source excerpt {i}.", "date": "2026-10-07"}],
            "history": [
                {"kind": "created", "timestamp": ts, "user": "Owner"},
                {"kind": "updated", "timestamp": ts, "user": "Owner",
                 "field": "description", "old": "", "new": "Performance test item."},
            ],
        })

    nums = {"Risk": 200, "Assumption": 200, "Issue": 200, "Dependency": 200}
    log_path(folder).write_text(
        json.dumps({"schema_version": 1, "next_number": nums, "items": items}, indent=2),
        encoding="utf-8"
    )


def _run_timed(folder, *argv):
    from raid.cli import main
    out = io.StringIO()
    t0 = time.time()
    main(list(argv), today=_TODAY_PERF, stdin=io.StringIO(), stdout=out,
         project_dir=folder)
    return time.time() - t0


def test_list_500_items_under_2s(tmp_path):
    """NFR-001: raid list on 500-item log completes in under 2 seconds."""
    folder = new_project(tmp_path, fixture=None)
    _make_log_500(folder)
    elapsed = _run_timed(folder, "list")
    assert elapsed < _TIME_LIMIT, f"raid list took {elapsed:.2f}s"


def test_flag_500_items_under_2s(tmp_path):
    """NFR-001: raid flag on 500-item log completes in under 2 seconds."""
    folder = new_project(tmp_path, fixture=None)
    _make_log_500(folder)
    elapsed = _run_timed(folder, "flag")
    assert elapsed < _TIME_LIMIT, f"raid flag took {elapsed:.2f}s"


def test_summary_500_items_under_2s(tmp_path):
    """NFR-001: raid summary on 500-item log completes in under 2 seconds."""
    folder = new_project(tmp_path, fixture=None)
    _make_log_500(folder)
    elapsed = _run_timed(folder, "summary")
    assert elapsed < _TIME_LIMIT, f"raid summary took {elapsed:.2f}s"


def test_show_500_items_under_2s(tmp_path):
    """NFR-001: raid show R-001 from 500-item log completes in under 2 seconds."""
    folder = new_project(tmp_path, fixture=None)
    _make_log_500(folder)
    elapsed = _run_timed(folder, "show", "R-001")
    assert elapsed < _TIME_LIMIT, f"raid show took {elapsed:.2f}s"
