# SPEC-EPIC-2-02 — `raid show` — all fields and full history

**Story:** EPIC-2-02 · **Covers:** REQ-009, REQ-019 (display history entries) · **Components:** COMP-03, COMP-05
**Build order:** 8 of 25 · **Risk tier:** LOW (Read-only output.) · **Depends on:** SPEC-EPIC-1-01, SPEC-EPIC-1-03

## Why

As a delivery manager, I want to see all fields and the complete change history of any item, so that I can answer challenges from the client.

REQ-009 requires showing all fields including `source_excerpt` and full history (NEED-03, NEED-15).

## Capabilities

- `cli.py`: `raid show <ID>` prints: all item fields (id, type, title, description, owner, severity, status, due_date, source_excerpt, raised_date, last_updated, closed_date, close_reason, validation_method, blocking_party), then the history list oldest-first, each entry showing field, old_value, new_value, changed_at.
- `store.py`: `get(id)` returns the item; an unknown ID raises an error the CLI prints with exit code 1.
- ID lookup is case-insensitive (`r-001` finds R-001).

## Constraints

- `raid show` never writes (ADR-001).
- History is displayed, never edited (ADR-005).

## Non-goals

- Filtering or searching history.
- Any format other than plain text.

## Success signal

`raid show R-001` prints the item's `source_excerpt` and the log is byte-identical afterwards.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_show_all_fields_and_excerpt` | 1 | Output includes all non-null fields and the exact source_excerpt. REQ-009. |
| `test_show_history_oldest_first` | 2 | Two history entries in chronological order, each with field, old_value, new_value, changed_at. REQ-019. |
| `test_show_unknown_id_exits_1` | 3 | R-999: exit 1; message names R-999 as not found. REQ-009. |
| `test_show_does_not_write_log` | 4 | Log byte-identical after command. ADR-001. |
| `test_show_case_insensitive_id` | edge | `r-001` finds R-001. REQ-009. |
| `test_show_no_history_says_so` | edge | A newly accepted item with empty history: output says "No history". REQ-019. |

**Test data:** A log with R-001 accepted from `valid_two.json`; after that, one `raid update R-001 --severity Medium` to create a history entry.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- LOW tier: proceed once tests are green, then commit.
