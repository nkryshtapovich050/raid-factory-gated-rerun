# SPEC-EPIC-3-03 — `raid flag` — unowned items

**Story:** EPIC-3-03 · **Covers:** REQ-012(a) · **Components:** COMP-07
**Build order:** 20 of 25 · **Risk tier:** LOW (Extends the pure flag function.) · **Depends on:** SPEC-EPIC-3-01

## Why

As a delivery manager, I want items with no owner to be flagged, so that every log entry has someone accountable.

REQ-012(a): unowned = owner is null, empty, or whitespace-only (NEED-04). This is a safety net; REQ-006 should have prevented unowned items, but direct file editing can bypass it.

## Capabilities

- `flagger.py`: extend `flags()` to add `"unowned"` when `not item.get("owner", "").strip()` and `item["status"] != "Closed"`.

## Constraints

- Whitespace-only owner counts as unowned (REQ-012).
- Closed items not flagged (REQ-012).

## Non-goals

- The flag command writing anything.
- This being the primary enforcement mechanism (REQ-006 does that).

## Success signal

`raid flag` shows R-002 with owner="" in the "Unowned" section; R-001 with owner="Sean Murphy" is not in that section.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_empty_owner_unowned` | 1 | owner="": appears in unowned section. REQ-012. |
| `test_whitespace_owner_unowned` | 1 | owner="   ": unowned. REQ-012. |
| `test_non_empty_owner_not_unowned` | 2 | owner="Sean Murphy": not in unowned section. REQ-012. |
| `test_closed_unowned_not_flagged` | 3 | Closed item with empty owner: not flagged. REQ-012. |

**Test data:** Items with controlled owner values.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-012.
- LOW tier: proceed once tests are green, then commit.
