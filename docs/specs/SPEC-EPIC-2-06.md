# SPEC-EPIC-2-06 — Malformed log detection on read commands

**Story:** EPIC-2-06 · **Covers:** REQ-023 · **Components:** COMP-05
**Build order:** 16 of 25 · **Risk tier:** MEDIUM (Touches the load path; must not write on error.) · **Depends on:** SPEC-EPIC-2-01, SPEC-EPIC-2-02

## Why

As a delivery manager, I want to be told clearly when the log file is corrupt, so that a bad file never silently produces wrong output.

REQ-023 covers three malformed-log classes; the spec ensures every read command detects them (NEED-13).

## Capabilities

- `store.py`: extend `load()` to validate each item after JSON parse. For each item, check: all required fields are present, each field value is the expected type (string where a string is required; `null` or string for optional string fields; valid status value). If any item fails, raise with a structured error naming the item's `id` (or index if id is missing), the field, and the reason.
- `cli.py`: any read command that calls `load()` and catches this error prints a human-readable message (item ID and field) and exits 1. No command writes after a failed load.

## Constraints

- The log is never overwritten after a failed load (REQ-023, ADR-001).
- Detection covers: missing required field, non-string value where string expected, unknown status value (REQ-023).

## Non-goals

- Auto-repairing the log.
- Detecting every possible corruption (only the three classes in REQ-023).

## Success signal

Given `raid-log.json` where item R-003 has `title: 42`, `raid list` exits 1 and the message names R-003 and the `title` field.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_numeric_title_detected` | 1 | title=42: exit 1; message names R-003 and "title". REQ-023. |
| `test_missing_description_detected` | 2 | A-001 missing `description`: exit 1; message names the field. REQ-023. |
| `test_unknown_status_detected` | 3 | I-001 with status="Suspended": exit 1; message names I-001 and "status". REQ-023. |
| `test_log_not_modified_on_error` | 4 | Log byte-identical after each of the above. REQ-023. |
| `test_detection_in_raid_show` | 2 | Same malformed log: `raid show A-001` also exits 1 with the message. REQ-023. |
| `test_detection_in_raid_flag` | 3 | Same malformed log: `raid flag` exits 1. REQ-023. |
| `test_valid_log_loads_fine` | — | A well-formed log with all optional fields null: loads without error. |

**Test data:** Malformed log fixtures in `tests/fixtures/logs/`: `numeric_title.json`, `missing_description.json`, `bad_status.json`.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-023.
- MEDIUM tier: show the owner the diff before committing.
