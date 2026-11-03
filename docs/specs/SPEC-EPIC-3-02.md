# SPEC-EPIC-3-02 — `raid flag` — overdue items

**Story:** EPIC-3-02 · **Covers:** REQ-012(b) · **Components:** COMP-07
**Build order:** 19 of 25 · **Risk tier:** LOW (Extends the pure flag function.) · **Depends on:** SPEC-EPIC-3-01

## Why

As a delivery manager, I want items that have passed their due date to be flagged, so that nothing misses its deadline without notice.

REQ-012(b) requires overdue detection: `due_date < today` and status not Closed (NEED-11).

## Capabilities

- `flagger.py`: extend `flags()` to add `"overdue"` when `item["due_date"] is not None` and `date.fromisoformat(item["due_date"]) < today` and `item["status"] != "Closed"`.
- Items with no `due_date` are never overdue.
- `raid flag` already prints grouped flags; this adds to the same output.

## Constraints

- Overdue means strictly before today; due today is not overdue (EPIC-3-02 story AC).
- Closed items not flagged (REQ-012).
- Pure function; today is passed in (NFR-008).

## Non-goals

- A configurable due-date grace period.

## Success signal

On 2026-10-29, D-001 with due_date=2026-10-25 (4 days ago) and status=Open is flagged overdue; R-001 with due_date=2026-10-29 (today) is not.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_overdue_past_due_date` | 1 | due_date=2026-10-25, today=2026-10-29: overdue. REQ-012. |
| `test_not_overdue_today` | 2 | due_date=2026-10-29, today=2026-10-29: not overdue. REQ-012. |
| `test_closed_not_overdue` | 3 | Closed item with past due_date: not flagged. REQ-012. |
| `test_no_due_date_not_overdue` | 4 | Item with null due_date: not flagged. REQ-012. |
| `test_item_both_stale_and_overdue` | — | Item that is both stale and overdue: both flags returned. REQ-012. |

**Test data:** Items with controlled `due_date` and `last_updated`; today fixed at 2026-10-29.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-012.
- LOW tier: proceed once tests are green, then commit.
