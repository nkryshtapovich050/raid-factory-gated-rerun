# SPEC-EPIC-1-06 — Type-specific fields: validation_method and blocking_party

**Story:** EPIC-1-06 · **Covers:** REQ-020, REQ-021 · **Components:** COMP-05, COMP-03
**Build order:** 14 of 25 · **Risk tier:** MEDIUM (Adds type-specific validation rules to the update path.) · **Depends on:** SPEC-EPIC-1-01, SPEC-EPIC-2-03

## Why

As a delivery manager, I want every assumption to say how it will be checked and every dependency to say who we are waiting on, so that they do not stagnate without action.

REQ-020 (validation_method for Assumptions) and REQ-021 (blocking_party for Dependencies) are both optional fields (NEED-08, NEED-09).

## Capabilities

- `store.py`: Assumption items have an optional `validation_method` string field. Dependency items have an optional `blocking_party` string field. Both default to null.
- `cli.py`: `raid update <ID> --validation-method "..."` — only valid for Assumption items; refused for other types. `raid update <ID> --blocking-party "..."` — only valid for Dependency items; refused for other types.
- `raid show <ID>` prints `validation_method` when set on an Assumption, and `blocking_party` when set on a Dependency.
- Setting either field appends one history entry per change (REQ-019).

## Constraints

- `--validation-method` on a non-Assumption: exit 1 with a message (REQ-020).
- `--blocking-party` on a non-Dependency: exit 1 with a message (REQ-021).
- Both fields are optional; items without them are valid (REQ-020, REQ-021).
- Each successful change appends a history entry (ADR-005, REQ-019).

## Non-goals

- Making `validation_method` mandatory (it is optional in v1).
- Making `blocking_party` mandatory.
- These fields in `pending.json` (not in the extraction contract; set via `raid update`).

## Success signal

`raid update A-001 --validation-method "Confirm with vendor by 15 Nov 2026"` stores the value; `raid show A-001` displays it. The same flag on R-001 exits 1.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_set_validation_method_on_assumption` | 1 | `raid show A-001` displays the new value; history entry added. REQ-020. |
| `test_set_blocking_party_on_dependency` | 2 | `raid show D-001` displays "Acme Finance Team"; history entry added. REQ-021. |
| `test_validation_method_on_risk_refused` | 3 | `raid update R-001 --validation-method "..."`: exit 1; message says Assumption only; R-001 unchanged. REQ-020. |
| `test_blocking_party_on_assumption_refused` | 4 | `raid update A-001 --blocking-party "..."`: exit 1; message says Dependency only. REQ-021. |
| `test_absent_validation_method_still_valid` | 5 | Assumption with no `validation_method`: `raid show` displays it as absent; item is listed and valid. REQ-020. |
| `test_update_validation_method_appends_history` | 1 | Two updates: two history entries for `validation_method`. REQ-019. |

**Test data:** A log with A-001 (Assumption, "Legacy ERP export in CSV format") and D-001 (Dependency, "Cutover depends on Acme finance year-end close") and R-001 (Risk).

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- MEDIUM tier: show the owner the diff before committing.
