# SPEC-EPIC-3-01 — `raid flag` — stale items

**Story:** EPIC-3-01 · **Covers:** REQ-012(c) · **Components:** COMP-07, COMP-03
**Build order:** 18 of 25 · **Risk tier:** LOW (Pure function; read-only output.) · **Depends on:** SPEC-EPIC-2-03

## Why

As a project manager, I want items that have not been updated in 14 days to be flagged, so that old risks do not quietly rot.

REQ-012(c) requires stale detection (NEED-11). Stale = `last_updated` strictly more than 14 calendar days before today.

## Capabilities

- `src/raid/flagger.py`: `flags(items, today)` returns a dict `{id: set_of_flags}` where flags ∈ `{"unowned", "overdue", "stale"}`. Pure function, no file I/O.
- Stale: `(today - last_updated).days > 14` and `status != "Closed"`.
- `cli.py`: `raid flag` loads the log, calls `flags()`, prints each flagged item with its flags. If nothing qualifies, "No items require attention" and exit 0. `flag` never writes.

## Constraints

- Closed items receive no flags (EPIC-3-03 notes, REQ-012).
- Today is passed in (NFR-008).
- `raid flag` never writes (ADR-001).
- Stale boundary: strictly > 14 days (not ≥ 14); day 15 is stale, day 14 is not (EPIC-3-01 story AC).

## Non-goals

- Overdue and unowned flags (SPEC-EPIC-3-02, SPEC-EPIC-3-03).
- Any notification mechanism.

## Success signal

On 2026-10-29, `raid flag` flags R-001 last_updated=2026-10-14 (15 days ago) as stale; A-001 last_updated=2026-10-16 (13 days ago) is not flagged.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_stale_at_15_days` | 1 | last_updated 2026-10-14, today 2026-10-29: stale. REQ-012. |
| `test_not_stale_at_13_days` | 2 | last_updated 2026-10-16, today 2026-10-29: not stale. REQ-012. |
| `test_closed_item_not_stale` | 3 | Closed item last_updated 28 days ago: not flagged. REQ-012. |
| `test_flag_does_not_write` | 4 | Log byte-identical after `raid flag`. ADR-001. |
| `test_no_stale_items_no_output` | — | No stale items: "No items require attention"; exit 0. REQ-012. |
| `test_pure_function_no_io` | — | `flags()` can be called with a list of item dicts, no filesystem. |

**Test data:** Items with `last_updated` set by tests; today fixed at 2026-10-29.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-012.
- LOW tier: proceed once tests are green, then commit.
