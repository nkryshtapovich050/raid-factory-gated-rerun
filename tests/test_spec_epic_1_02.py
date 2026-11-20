"""SPEC-EPIC-1-02 — Review proposals: accept, edit, reject.
Story EPIC-1-02. Covers REQ-002, REQ-003, REQ-004, REQ-005, REQ-015.
"""
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from raid import store, validator
from raid.review import run as review_run
from tests.conftest import (
    assumption_proposal,
    make_log,
    make_pending,
    open_risk_item,
    risk_proposal,
)


# ------------------------------------------------------------------
# Validator (COMP-03) — REQ-002
# ------------------------------------------------------------------

def test_review_validates_schema_before_presenting(tmp_path):
    p = tmp_path / "pending.json"
    p.write_text(json.dumps({"proposals": [{"title": "oops"}]}), encoding="utf-8")
    log = make_log(tmp_path)
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: "")
    assert result == 1
    assert store.load(log) == []


def test_review_malformed_json_exits_nonzero(tmp_path):
    p = tmp_path / "pending.json"
    p.write_text("{bad json", encoding="utf-8")
    log = make_log(tmp_path)
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: "")
    assert result == 1


def test_validator_missing_type_names_field(tmp_path):
    p = tmp_path / "pending.json"
    p.write_text(json.dumps({"proposals": [risk_proposal(type=None)]}), encoding="utf-8")
    # type=None → 'type' key exists but value is not in VALID_TYPES
    # Actually let's remove the key entirely
    proposal = {k: v for k, v in risk_proposal().items() if k != "type"}
    p.write_text(json.dumps({"proposals": [proposal]}), encoding="utf-8")
    with pytest.raises(validator.ValidationError, match="type"):
        validator.validate_pending(p)


def test_validator_invalid_severity(tmp_path):
    p = make_pending(tmp_path, [risk_proposal(severity="Critical")])
    with pytest.raises(validator.ValidationError, match="severity"):
        validator.validate_pending(p)


def test_validator_empty_title(tmp_path):
    p = make_pending(tmp_path, [risk_proposal(title="")])
    with pytest.raises(validator.ValidationError, match="title"):
        validator.validate_pending(p)


def test_validator_empty_source_excerpt(tmp_path):
    p = make_pending(tmp_path, [risk_proposal(source_excerpt="")])
    with pytest.raises(validator.ValidationError, match="source_excerpt"):
        validator.validate_pending(p)


def test_validator_accepts_proposals_wrapper_format(tmp_path):
    p = make_pending(tmp_path, [risk_proposal()])
    proposals = validator.validate_pending(p)
    assert len(proposals) == 1


def test_validator_accepts_plain_array(tmp_path):
    p = tmp_path / "pending.json"
    p.write_text(json.dumps([risk_proposal()]), encoding="utf-8")
    proposals = validator.validate_pending(p)
    assert len(proposals) == 1


# ------------------------------------------------------------------
# Review flow (COMP-04) — REQ-003
# ------------------------------------------------------------------

def test_review_accept_stores_all_fields(tmp_path):
    p = make_pending(tmp_path, [risk_proposal()])
    log = make_log(tmp_path)
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: "a", today="2026-11-20")
    assert result == 0
    items = store.load(log)
    assert len(items) == 1
    item = items[0]
    assert item["type"] == "Risk"
    assert item["source_excerpt"] != ""
    assert item["created_date"] == "2026-11-20"
    assert item["status"] == "Open"
    assert item["change_history"] == []
    assert item["client_action"] is False


def test_review_edit_stores_edited_field(tmp_path):
    p = make_pending(tmp_path, [risk_proposal(owner="")])
    log = make_log(tmp_path)
    responses = iter(["e", "owner", "Sean Murphy", "a"])
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses), today="2026-11-20")
    assert result == 0
    items = store.load(log)
    assert items[0]["owner"] == "Sean Murphy"


def test_review_reject_does_not_store(tmp_path):
    p = make_pending(tmp_path, [risk_proposal()])
    log = make_log(tmp_path)
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: "r")
    assert result == 0
    assert store.load(log) == []


def test_review_full_session_exact_count(tmp_path):
    # Use sufficiently distinct titles so dedup does not fire between proposals
    proposals = [
        risk_proposal(title="Budget overrun risk"),
        risk_proposal(title="Analyst capacity gap"),
        risk_proposal(title="Vendor contract delay"),
        risk_proposal(title="Cloud cost spike"),
        risk_proposal(title="Regulatory approval pending"),
        risk_proposal(title="Integration test failures"),
    ]
    p = make_pending(tmp_path, proposals)
    log = make_log(tmp_path)
    # accept 3, edit+accept 2 (edit owner → "Sean", then accept), reject 1
    edit_seq = ["e", "owner", "Sean", "a"]
    responses = iter(["a"] * 3 + edit_seq * 2 + ["r"])
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    assert result == 0
    items = store.load(log)
    assert len(items) == 5


# ------------------------------------------------------------------
# Log store (COMP-06) — REQ-004, REQ-005, REQ-015
# ------------------------------------------------------------------

def test_review_id_sequence_continues(tmp_path):
    existing = [open_risk_item(id="R-001"), open_risk_item(id="R-002", title="Risk 2")]
    log = make_log(tmp_path, existing)
    p = make_pending(tmp_path, [risk_proposal(title="New risk")])
    review_run(pending_path=p, log_path=log, input_fn=lambda: "a")
    items = store.load(log)
    new_ids = [i["id"] for i in items if i["title"] == "New risk"]
    assert new_ids == ["R-003"]


def test_review_created_date_is_today(tmp_path):
    p = make_pending(tmp_path, [risk_proposal()])
    log = make_log(tmp_path)
    review_run(pending_path=p, log_path=log, input_fn=lambda: "a", today="2026-11-20")
    items = store.load(log)
    assert items[0]["created_date"] == "2026-11-20"


def test_review_atomic_write_crash_safe(tmp_path):
    p = make_pending(tmp_path, [risk_proposal()])
    log = make_log(tmp_path, [open_risk_item()])
    original = store.load(log)

    original_replace = __import__("os").replace

    def _crash_after_tmp(src, dst):
        # tmp file is written, now raise before rename
        raise OSError("simulated crash")

    with patch("os.replace", side_effect=_crash_after_tmp):
        try:
            review_run(pending_path=p, log_path=log, input_fn=lambda: "a")
        except OSError:
            pass

    # Log must be in its prior state
    assert store.load(log) == original
