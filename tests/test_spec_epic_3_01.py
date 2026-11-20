"""SPEC-EPIC-3-01 — Automatic flag display.
Story EPIC-3-01. Covers REQ-008, REQ-017.
"""
from datetime import date, timedelta

import pytest

from raid.flagger import STALE_DAYS, compute_flags

TODAY = date(2026, 11, 20)


def _item(**kwargs) -> dict:
    base = {
        "owner": "Sean",
        "status": "Open",
        "due_date": None,
        "last_updated_date": TODAY.isoformat(),
    }
    base.update(kwargs)
    return base


def test_flagger_unowned():
    assert "UNOWNED" in compute_flags(_item(owner=""), TODAY)


def test_flagger_overdue():
    yesterday = (TODAY - timedelta(days=1)).isoformat()
    assert "OVERDUE" in compute_flags(_item(due_date=yesterday), TODAY)


def test_flagger_stale():
    stale = (TODAY - timedelta(days=STALE_DAYS + 1)).isoformat()
    assert "STALE" in compute_flags(_item(last_updated_date=stale), TODAY)


def test_flagger_multiple_flags():
    stale = (TODAY - timedelta(days=STALE_DAYS + 1)).isoformat()
    yesterday = (TODAY - timedelta(days=1)).isoformat()
    flags = compute_flags(_item(owner="", due_date=yesterday, last_updated_date=stale), TODAY)
    assert flags == {"UNOWNED", "OVERDUE", "STALE"}


def test_flagger_closed_not_flagged():
    yesterday = (TODAY - timedelta(days=1)).isoformat()
    item = _item(status="Closed", due_date=yesterday, owner="")
    assert compute_flags(item, TODAY) == set()


def test_flagger_no_flags_clean_item():
    tomorrow = (TODAY + timedelta(days=1)).isoformat()
    assert compute_flags(_item(owner="Sean", due_date=tomorrow), TODAY) == set()


@pytest.mark.skip(reason="requires COMP-02 CLI (SPEC-EPIC-3-01 integration phase)")
def test_flag_command_shows_only_flagged():
    pass


@pytest.mark.skip(reason="requires COMP-02 CLI")
def test_list_shows_flag_labels():
    pass
