# SPEC-EPIC-3-03 — Duplicate detection in review

**Story:** EPIC-3-03
**Covers:** REQ-007

## Why

Implement the Dedup Engine and wire it into the review loop so the delivery manager is warned of likely-duplicate proposals before they enter the log (REQ-007).

## Capabilities

- **Dedup Engine** (`src/raid/dedup.py` — COMP-05): `find_duplicates(proposal: dict, existing: list[dict]) -> list[dict]`.
  1. Filters `existing` to items with the same `type` as `proposal`.
  2. For each candidate, computes `difflib.SequenceMatcher(None, norm(proposal["title"]), norm(candidate["title"])).ratio()` where `norm(s) = s.strip().lower()`.
  3. Returns all candidates with ratio ≥ 0.80.
  Stateless; no I/O.

- **Review Flow extension** (`src/raid/review.py` — COMP-04): before the accept/edit/reject prompt for each proposal, calls `find_duplicates(proposal, store.load())`. If any candidates are returned, displays them side-by-side with the proposal and prompts: `[m]erge / [k]eep-both / [r]eject`. Merge updates the existing item's description from the proposal and skips creating a new entry. Keep-both proceeds to the standard accept prompt. Reject discards the proposal.

## Constraints

- Algorithm: `difflib.SequenceMatcher` with ratio ≥ 0.80 — ADR-003
- Comparison is type-scoped only; different-type items with similar titles are not flagged — ADR-003 / REQ-007
- No network calls, no model calls — NFR-003 / ADR-002

## Non-goals

- Semantic/embedding similarity
- Cross-type duplicate detection
- Deduplication of items already in the log against each other

## Success signal

Proposal "Security review still delayed" (Risk) with existing R-001 "Security review delay" (Risk, ratio ≥ 0.80) triggers the duplicate prompt. Choosing merge: R-001 count in log unchanged (no new entry). Choosing keep-both: a new entry is created. A distinct title proposal (ratio < 0.80) proceeds without a duplicate prompt.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_dedup_finds_similar_title | "Security review still delayed" vs "Security review delay" → returned | happy |
| T02 | test_dedup_below_threshold_not_matched | "Budget overrun" vs "Security review delay" → not returned | happy |
| T03 | test_dedup_type_boundary_not_matched | Same title, different types → not matched | edge |
| T04 | test_dedup_multiple_matches_returned | Two existing items both ≥ 0.80 → both returned | edge |
| T05 | test_review_duplicate_merge_no_new_entry | User chooses merge → 0 new entries in log | happy |
| T06 | test_review_duplicate_keep_both_new_entry | User chooses keep-both → 1 new entry in log | happy |
| T07 | test_review_duplicate_reject_neither_changed | User rejects → existing unchanged, no new entry | happy |
| T08 | test_review_no_duplicate_normal_flow | No match → standard accept/reject prompt shown | edge |

**Test data:** Fixture `pending.json` with "Security review still delayed" (Risk). Fixture `raid-log.json` with R-001 "Security review delay" (Risk). Adversarial pair: same title but one is Risk, other is Assumption.

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` branch coverage ≥80% for new code
- [ ] No new network calls (grep clean)
- [ ] `find_duplicates` confirmed stateless (no I/O, no global state)
