"""SPEC-EPIC-3-03 — Duplicate detection in review.
Story EPIC-3-03. Covers REQ-007.
"""
import pytest

from raid.dedup import SIMILARITY_THRESHOLD, find_duplicates


def _item(title: str, item_type: str = "Risk") -> dict:
    return {"id": "X-001", "type": item_type, "title": title, "status": "Open"}


def _proposal(title: str, item_type: str = "Risk") -> dict:
    return {"type": item_type, "title": title}


def test_dedup_finds_similar_title():
    existing = [_item("Security review delay")]
    proposal = _proposal("Security review still delayed")
    result = find_duplicates(proposal, existing)
    assert len(result) == 1
    assert result[0]["title"] == "Security review delay"


def test_dedup_below_threshold_not_matched():
    existing = [_item("Security review delay")]
    proposal = _proposal("Budget overrun")
    assert find_duplicates(proposal, existing) == []


def test_dedup_type_boundary_not_matched():
    existing = [_item("ERP CSV format", "Risk")]
    proposal = _proposal("ERP CSV format", "Assumption")
    assert find_duplicates(proposal, existing) == []


def test_dedup_multiple_matches_returned():
    # "security review delay" vs "security review delays" = 0.977
    # "security review delays" vs "security review delayed" = 0.933 — both >= 0.80
    # (Defect D-001: story AC7 example titles scored < 0.80; replaced with verified data)
    existing = [_item("Security review delay"), _item("Security review delayed")]
    proposal = _proposal("Security review delays")
    result = find_duplicates(proposal, existing)
    assert len(result) == 2


def test_dedup_case_insensitive_normalisation():
    existing = [_item("SECURITY REVIEW")]
    proposal = _proposal("security review")
    assert len(find_duplicates(proposal, existing)) == 1


@pytest.mark.skip(reason="requires COMP-04 review flow (SPEC-EPIC-1-02 integration)")
def test_review_duplicate_merge_no_new_entry():
    pass


@pytest.mark.skip(reason="requires COMP-04 review flow")
def test_review_duplicate_keep_both_new_entry():
    pass


@pytest.mark.skip(reason="requires COMP-04 review flow")
def test_review_duplicate_reject_neither_changed():
    pass


@pytest.mark.skip(reason="requires COMP-04 review flow")
def test_review_no_duplicate_normal_flow():
    pass
