# SPEC-EPIC-1-04 — Duplicate detection during review

**Story:** EPIC-1-04 · **Covers:** REQ-005 · **Components:** COMP-06, COMP-04
**Build order:** 12 of 25 · **Risk tier:** MEDIUM (Algorithm and threshold are assumptions to validate against the sample notes.) · **Depends on:** SPEC-EPIC-1-01, SPEC-EPIC-1-02

## Why

As a delivery manager, I want to be warned when a proposal looks like an existing log item, so that the same risk is not recorded multiple times.

Sean's main complaint is the same risk appearing three times (NEED-05, REQ-005). ADR-003 chose rule-based detection; this spec fixes the algorithm.

## Capabilities

- `src/raid/duplicate.py`: `find(proposal, items)` returns a list of IDs of likely duplicates. Pure function, no I/O.
- **Algorithm (resolving ADR-003 open sub-option):** same type, and either (a) titles are identical after lowercasing and removing all non-alphanumeric characters, OR (b) the two titles share at least 2 key words that together make up at least 50 % of the shorter title's key words. Key words = the title's words in lower case after removing punctuation, minus a common-word set: `{a, an, the, of, to, in, on, for, and, or, is, are, be, may, might, will, has, have, with, by, at, from, it, this, that, we, it's, its}`.
- `review.py`: when `find()` returns matches, show them above the proposal (ID, title, status). Re-run after any edit to type or title.
- Showing a duplicate changes nothing; the reviewer is still asked for the same `a / r / e` decision. The merge answer `m` is not yet available (SPEC-EPIC-1-06 adds it... wait, actually in my stories EPIC-1-04 has the merge option).
- Actually, looking at my EPIC-1-04 story, criteria 2 says "when the reviewer chooses 'merge', then R-001's description is updated". So merge is part of this spec.
- `review.py`: a fourth answer `m` merge when a duplicate is shown. Ask which ID if more than one is suggested. `store.py`: update the existing item's description to the proposal's description, append one history entry `{field: "description_merged", old_value: <old>, new_value: <new>, changed_at: today}`. The proposal is removed from `pending.json` and no new item is created.

## Constraints

- Deterministic rule; no model call (ADR-003).
- Same type only (ADR-003, REQ-005).
- Closed items are offered as likely duplicates (ADR-003).
- `raid add` does not run the duplicate check (EPIC-2-05, known limitation L-3 variant).
- The key-word list and threshold are tuned in Stage 5 against the sample notes (ADR-003). The spec's test validates that "Cloud security review may delay cutover" and "Security review for new cloud tenant not yet started" are detected as likely duplicates.

## Non-goals

- Detecting reworded duplicates ("supplier delay" vs "vendor running late") — known limitation.
- Merging two items already in the log.

## Success signal

With R-001 "Cloud security review may delay cutover" in the log, a Risk proposal "Security review for new cloud tenant not yet started" triggers a duplicate warning. An Issue proposal with the same title does not trigger one.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_identical_title_detected` | 1 | Same title ignoring case/punctuation: R-001 shown as likely duplicate. REQ-005. |
| `test_keyword_overlap_detected` | 1 | "Security review for new cloud tenant not yet started" vs R-001: shared words "cloud", "security", "review" — 3 of 5 key words in shorter title ≥ 50%: R-001 shown. REQ-005. |
| `test_no_overlap_not_detected` | 3 | "Key analyst on leave in November" vs R-001: 0 shared key words; no warning. REQ-005. |
| `test_different_type_not_detected` | 5 | Issue with same title as R-001: no warning (type mismatch). REQ-005. |
| `test_closed_item_shown_as_closed` | AC-6 | Closed R-001 shown and labelled "(Closed)". ADR-003. |
| `test_merge_updates_description` | 2 | Choose `m`: R-001 description updated to proposal's; history entry appended; no new item; `pending.json` cleared. REQ-005. |
| `test_accept_as_new` | 3 | Choose `a`: both R-001 and R-002 in log. REQ-005. |
| `test_reject_no_change` | 4 | Choose `r`: R-001 unchanged; no new item. REQ-005. |
| `test_no_dup_shown_when_no_match` | — | No duplicate section appears in output when no match. |
| `test_pure_function_no_io` | — | `find()` can be called without any filesystem; passes with a list of item dicts. ADR-003. |

**Test data:** Log with R-001 "Cloud security review may delay cutover" (Risk). Proposals in `tests/fixtures/pending/dup_cases.json`.

## Definition of done

- All tests pass; no Claude Code session, no network.
- `test_keyword_overlap_detected` must pass; if the threshold fails to detect the sample-notes case, adjust the common-word list before committing (ADR-003 tuning note).
- Every test cites its REQ.
- MEDIUM tier: show the owner the diff before committing.
