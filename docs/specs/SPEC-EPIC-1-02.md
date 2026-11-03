# SPEC-EPIC-1-02 — Reject and edit proposals; enforce owner before acceptance

**Story:** EPIC-1-02 · **Covers:** REQ-002 (schema validation), REQ-003 (edit/reject), REQ-006 (owner enforcement) · **Components:** COMP-02, COMP-04
**Build order:** 5 of 25 · **Risk tier:** HIGH (The trust boundary: what the tool accepts from model output, and the owner gate.) · **Depends on:** SPEC-EPIC-1-01

## Why

As a delivery manager, I want a broken `pending.json` refused with a clear message, and to be blocked from accepting a proposal with no owner, so that only valid, owned items enter the log.

Bad extraction output must never reach the log (REQ-002, NEED-02). Every item must have an owner (REQ-006, NEED-04).

## Capabilities

- `src/raid/schemas/pending.schema.json`: defines the `pending.json` contract (see SPEC-EPIC-1-05 for the full contract table). Enforced by the `jsonschema` library.
- `src/raid/validator.py`: `validate(path)` — parses the file, runs it against the schema, then checks dates are real calendar dates. Returns the proposals list, or raises with a list of plain-English error strings each naming proposal index (1-based), field, and reason. No title length limit.
- `review.py`: calls `validate(path)` before showing any proposal. On any error it prints every error message and exits 1 without showing any proposal.
- Owner enforcement: when the reviewer types `a` to accept a proposal whose `owner` is `null` or empty, `review.py` prompts "Owner: ". A non-empty answer is stored on the item. An empty answer (just Enter) repeats the prompt. If the reviewer types `r` at any point before supplying an owner, the proposal is rejected and nothing is written to the log.
- Edit flow: a third answer `e` in review. It asks "Field to edit: " (accepted fields: type, title, description, owner, severity, due_date). Then "New value: ". An invalid value is refused with the rule stated and the field question is re-asked. After a successful edit the same proposal is redisplayed.

## Constraints

- `pending.schema.json` is the single definition of valid; no check elsewhere may contradict it (ADR-004).
- Whole-file rejection on any validation failure (REQ-002).
- Extra keys are rejected (ADR-002, schema: `"additionalProperties": false`).
- `jsonschema` runs offline; the schema has no external `$ref` URIs (ADR-004, NFR-003).
- An edit does not change the log until `a` accept (ADR-002, REQ-003).

## Non-goals

- Title length limit (not in requirements).
- Checking that an excerpt really appears in the notes.
- Repairing or partially accepting a bad file.

## Success signal

Each invalid fixture makes `raid review` exit 1 with a message naming the proposal and field, shows no proposal, and leaves the log unchanged. Accepting a proposal with an empty owner prompts for one; accepting with "Priya Nair" creates the item with that owner.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_not_json_rejected` | AC-2 | Message names the parse error; exit 1; log unchanged. REQ-002. |
| `test_missing_required_field_rejected` | AC-2 | `pending.json` with no `title`: message names `title`; exit 1. REQ-002. |
| `test_bad_type_value_rejected` | AC-2 | type="Question": message names `type` and the four allowed values. REQ-002. |
| `test_one_bad_proposal_rejects_all` | AC-2 | Second proposal invalid: nothing shown; first proposal not partially accepted. REQ-002. |
| `test_extra_field_rejected` | AC-2 | Proposal with extra key `accepted: true`: rejected naming the key. ADR-002. |
| `test_impossible_date_rejected` | AC-2 edge | `due_date: "2026-13-40"`: rejected naming `due_date`. REQ-002. |
| `test_partial_file_rejected` | AC-2 edge | File truncated mid-JSON: reported as a parse error. REQ-002. |
| `test_valid_fixture_passes_and_shows_proposal` | AC-1 | `valid_two.json` validates; first proposal is displayed. REQ-002. |
| `test_accept_with_empty_owner_prompts` | AC-1 | Proposal with `owner: null`: prompt shown; providing "Priya Nair" creates I-001 with that owner. REQ-006. |
| `test_empty_owner_prompt_repeats` | AC-4 | Empty Enter at owner prompt: prompt repeats; no item created yet. REQ-006. |
| `test_reject_after_owner_prompt_adds_nothing` | AC-2 | `r` at owner prompt: log unchanged. REQ-003. |
| `test_edit_type_and_accept` | AC-3 | Edit type Risk→Issue, accept: item is I-001. REQ-003. |
| `test_edit_bad_type_refused` | AC-3 | Edit type to "Question": refused with four allowed values; proposal still pending. REQ-003. |
| `test_edit_invalid_date_refused` | AC-3 edge | Edit `due_date` to "2026-13-40": refused with format; value unchanged. |

**Test data:** Fixtures in `tests/fixtures/pending/`: `not_json.json`, `missing_title.json`, `bad_type.json`, `second_invalid.json`, `extra_field.json`, `bad_date.json`, `truncated.json`, `null_owner.json` (P2 with owner=null).

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ or ADR.
- The schema file and the contract table in SPEC-EPIC-1-05 agree key-for-key; a test asserts the schema key list.
- HIGH tier gate 1 and gate 2 apply.
