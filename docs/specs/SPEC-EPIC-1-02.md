# SPEC-EPIC-1-02 — Review proposals: accept, edit, reject

**Story:** EPIC-1-02
**Covers:** REQ-002, REQ-003, REQ-004, REQ-005, REQ-015

## Why

Implement `raid review` so that proposals in `pending.json` are validated, presented one-by-one for accept/edit/reject, and accepted items land in `raid-log.json` with stable IDs, all required fields, and an atomic write (REQ-002, REQ-003, REQ-004, REQ-005, REQ-015).

## Capabilities

- **COMP-03** (`src/raid/validator.py`): `validate_pending(path: Path) -> list[dict]` — calls `json.loads()` (catches `JSONDecodeError`; exits non-zero with parse error); then checks each proposal against the pending.json schema defined in SPEC-EPIC-1-01; raises `ValidationError` naming the first offending field. Called before the interactive loop begins.

- **COMP-04** (`src/raid/review.py`): interactive loop — for each proposal: display proposal, prompt `[a]ccept / [e]dit / [r]eject`. On edit, re-prompt each field. On accept (or accept-after-edit), call COMP-06 to store. On reject, skip. Loop continues until all N proposals are processed.

- **COMP-06** (`src/raid/store.py`): `next_id(type) -> str` returns the next unused ID (R-NNN, A-NNN, I-NNN, D-NNN); `save(items: list[dict])` writes atomically via temp file in the same directory then `os.replace(temp, target)`. Stored item fields: `id`, `type`, `title`, `description`, `owner`, `severity`, `status="Open"`, `due_date`, `source_excerpt`, `created_date=today`, `last_updated_date=today`, `closed_date=null`, `close_reason=null`, `client_action=false`, `change_history=[]`.

## Constraints

- Atomic write: write to a temp file in the same directory, then `os.replace()` — ADR-001 / REQ-015 / NFR-002
- Nothing enters the log without explicit user acceptance — ADR-002 / REQ-003
- IDs are monotonically increasing per type and never reused — REQ-004
- `pending.json` is validated before any user interaction begins — REQ-002

## Non-goals

- Duplicate detection (SPEC-EPIC-3-03)
- Type-specific field prompts (`validation_method`, `waiting_on`) — SPEC-EPIC-1-03
- Multi-file or batch review sessions

## Success signal

Given 6-proposal `pending.json` (from 7-Oct sample), after `raid review` with accept=3 / edit+accept=2 / reject=1: `raid-log.json` has exactly 5 new items; rejected item absent; IDs sequential from the existing sequence; crash-simulation test (mock raises after temp write) leaves `raid-log.json` in its prior state.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_review_validates_schema_before_presenting | Missing `type` field → non-zero exit, no log change | failure |
| T02 | test_review_malformed_json_exits_nonzero | Truncated JSON in pending.json → non-zero exit, clear parse error | failure |
| T03 | test_review_accept_stores_all_fields | Accept one Risk → log entry has all required fields, source_excerpt non-empty | happy |
| T04 | test_review_edit_stores_edited_field | Edit owner then accept → stored item has new owner | happy |
| T05 | test_review_reject_does_not_store | Reject proposal → no matching item in log | failure |
| T06 | test_review_full_session_exact_count | 6 proposals: accept 3, edit+accept 2, reject 1 → exactly 5 items in log | happy |
| T07 | test_review_id_sequence_continues | Existing R-002; accept new Risk → assigned R-003 | edge |
| T08 | test_review_atomic_write_crash_safe | Mock os.replace to raise → log file unchanged after retry | edge |
| T09 | test_review_created_date_is_today | Accepted item has created_date = today in ISO-8601 | happy |

**Test data:** `tests/fixtures/pending_6_proposals.json` (6 proposals based on the 7-Oct meeting); `tests/fixtures/pending_missing_type.json` (one proposal with `type` omitted); `tests/fixtures/pending_truncated.json` (truncated at byte 50).

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` branch coverage ≥80% for COMP-03, COMP-04, COMP-06 new code
- [ ] No new network calls (grep clean)
- [ ] `raid-log.json` schema matches REQ-005 field list
