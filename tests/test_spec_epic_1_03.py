"""SPEC-EPIC-1-03 — Type-specific fields: validation method and waiting-on.
Story EPIC-1-03. Covers REQ-006.
"""
import pytest

from raid import store
from raid.review import run as review_run
from tests.conftest import assumption_proposal, dependency_proposal, make_log, make_pending, risk_proposal


def test_review_assumption_prompts_validation_method(tmp_path, capsys):
    p = make_pending(tmp_path, [assumption_proposal()])
    log = make_log(tmp_path)
    responses = iter(["a", "Confirm format with vendor by 2026-10-15"])
    review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    out = capsys.readouterr().out
    assert "Validation method" in out


def test_review_assumption_stores_validation_method(tmp_path):
    p = make_pending(tmp_path, [assumption_proposal()])
    log = make_log(tmp_path)
    responses = iter(["a", "Confirm format with vendor by 2026-10-15"])
    review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    items = store.load(log)
    assert items[0]["validation_method"] == "Confirm format with vendor by 2026-10-15"


def test_review_assumption_empty_validation_method_ok(tmp_path):
    p = make_pending(tmp_path, [assumption_proposal()])
    log = make_log(tmp_path)
    responses = iter(["a", ""])
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    assert result == 0
    items = store.load(log)
    assert items[0]["validation_method"] == ""


def test_review_dependency_prompts_waiting_on(tmp_path, capsys):
    p = make_pending(tmp_path, [dependency_proposal()])
    log = make_log(tmp_path)
    responses = iter(["a", "Acme Finance Team"])
    review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    out = capsys.readouterr().out
    assert "Waiting on" in out


def test_review_dependency_stores_waiting_on(tmp_path):
    p = make_pending(tmp_path, [dependency_proposal()])
    log = make_log(tmp_path)
    responses = iter(["a", "Acme Finance Team"])
    review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    items = store.load(log)
    assert items[0]["waiting_on"] == "Acme Finance Team"


def test_review_risk_no_extra_prompt(tmp_path, capsys):
    p = make_pending(tmp_path, [risk_proposal()])
    log = make_log(tmp_path)
    # Only one input needed: "a". If an extra prompt appeared, next() would raise StopIteration.
    responses = iter(["a"])
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    assert result == 0
    out = capsys.readouterr().out
    assert "Validation method" not in out
    assert "Waiting on" not in out


def test_review_issue_no_extra_prompt(tmp_path):
    issue = {
        "type": "Issue",
        "title": "Test environment down",
        "description": "Down since Monday.",
        "owner": "Priya",
        "severity": "High",
        "due_date": None,
        "source_excerpt": "test environment has been down since Monday",
    }
    p = make_pending(tmp_path, [issue])
    log = make_log(tmp_path)
    responses = iter(["a"])
    result = review_run(pending_path=p, log_path=log, input_fn=lambda: next(responses))
    assert result == 0
