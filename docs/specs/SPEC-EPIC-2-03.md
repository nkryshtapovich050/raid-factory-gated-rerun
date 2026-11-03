# SPEC-EPIC-2-03 — `raid update` — edit fields and append history

**Story:** EPIC-2-03 · **Covers:** REQ-010, REQ-019 · **Components:** COMP-03, COMP-05
**Build order:** 9 of 25 · **Risk tier:** MEDIUM (Writes to the log through the update path; introduces history appending.) · **Depends on:** SPEC-EPIC-2-01, SPEC-EPIC-2-02

## Why

As a project manager, I want to update any field of an existing item and have every change recorded automatically, so that the log is current and the audit trail is complete.

REQ-010 requires `raid update` to modify fields and append history entries (NEED-12, NEED-13).

## Capabilities

- `cli.py`: `raid update <ID> [--title] [--description] [--owner] [--severity] [--due-date]`. Multiple flags allowed.
- `store.py`: `update_item(id, changes)` — validates each changed value against field rules, then for each valid change appends one history entry `{field, old_value, new_value, changed_at}` and updates the field. If any change is invalid, nothing is applied and no history entry is added.
- Updates to `source_excerpt` are refused (REQ-017, SPEC-EPIC-1-03).
- `--status Closed` is refused with "use `raid close`" (REQ-011).
- Updating a Closed item is refused with "item is Closed; use `raid close` to reopen... wait, there is no reopen in v1; this item cannot be updated while Closed".
- `last_updated` is set to today on every successful update.

## Constraints

- Each successful field change appends exactly one history entry (REQ-019, ADR-005).
- A refused change appends no entry (ADR-005).
- A Closed item cannot be updated (REQ-011).
- Source excerpt is immutable (REQ-017, SPEC-EPIC-1-03).

## Non-goals

- Status lifecycle and closing (SPEC-EPIC-2-04).
- Type-specific fields validation_method and blocking_party (SPEC-EPIC-1-06).
- Bulk updates.

## Success signal

`raid update R-001 --status Mitigating` changes status, sets `last_updated` to today, and appends a history entry with old_value=Open, new_value=Mitigating.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_update_status_mitigating` | 1 | R-001 status=Mitigating; last_updated=today; history entry field=status, old=Open, new=Mitigating. REQ-010. |
| `test_update_severity_appends_entry` | 2 | severity=Medium; history entry records High→Medium. REQ-019. |
| `test_update_closed_item_refused` | 3 | Closed R-002: exit 1; message; R-002 unchanged. REQ-010. |
| `test_update_status_closed_refused` | 4 | `--status Closed`: exit 1; message says use `raid close`. REQ-011. |
| `test_update_unknown_id_refused` | 5 | R-999: exit 1; message; log unchanged. REQ-010. |
| `test_update_invalid_value_nothing_changed` | 2 edge | Valid owner + invalid date: neither applied, no history entry. REQ-019. |
| `test_update_source_excerpt_refused` | — | `--source-excerpt "X"`: exit 1; excerpt unchanged. REQ-017. |
| `test_update_last_updated_set_to_today` | 1 | After a successful update, `last_updated` equals today. REQ-010. |

**Test data:** Log with R-001 (Open, severity=High) and Closed R-002; today fixed at 2026-10-30.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- MEDIUM tier: show the owner the diff before committing.
