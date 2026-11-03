# SPEC-EPIC-2-04 — `raid close` — status lifecycle and mandatory close reason

**Story:** EPIC-2-04 · **Covers:** REQ-011 · **Components:** COMP-03, COMP-05
**Build order:** 11 of 25 · **Risk tier:** MEDIUM (Makes "Closed" trustworthy; the only terminal state.) · **Depends on:** SPEC-EPIC-2-02, SPEC-EPIC-2-03

## Why

As a project manager, I want to close an item with a reason and have status transitions enforced, so that "Closed" in the log can be trusted.

"If your tool says something is closed and it isn't, that's worse than no tool" (NEED-15, Tom Brennan). REQ-011: close requires a reason; `raid update` cannot set status=Closed.

## Capabilities

- `cli.py`: `raid close <ID> --reason "..."`. `--reason` is required; omitting it exits 1 with a message.
- `store.py`: `close_item(id, reason, today)` — sets `status: "Closed"`, `closed_date: today`, `close_reason: reason`, appends a history entry `{field: "status", old_value: <prev>, new_value: "Closed", changed_at: today}`, and updates `last_updated`.
- `raid update <ID> --status Closed` is refused with "use `raid close`".
- Closing an already-Closed item is refused.
- After closing, `raid list` (default) does not show the item; `raid list --status Closed` does.

## Constraints

- `raid close` is the only path to status=Closed (REQ-011).
- Closed items stay in the log permanently (REQ-016).
- Close reason is mandatory (REQ-011).
- Status transitions: Open → Mitigating (via update), Open → Closed (via close), Mitigating → Closed (via close). v1 has no reopen.

## Non-goals

- Reopening a Closed item (not in v1 requirements).
- Archiving or exporting Closed items.

## Success signal

`raid close R-001 --reason "Risk has passed"` on 2026-10-30 sets status=Closed, closed_date=2026-10-30, close_reason set; closing without `--reason` is refused.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_new_item_is_open` | 1 | Accepted item has status=Open. REQ-011. |
| `test_close_with_reason` | 2 | status=Closed, closed_date=today, close_reason stored; history entry appended. REQ-011. |
| `test_close_without_reason_refused` | 3 | Exit 1; message says --reason required; R-001 still Open. REQ-011. |
| `test_closed_item_not_in_default_list` | 4 | `raid list` after close: R-001 not shown. REQ-008. |
| `test_closed_item_in_status_closed_list` | 4 | `raid list --status Closed`: R-001 shown. REQ-008. |
| `test_update_status_closed_refused` | 5 | `raid update R-001 --status Closed`: exit 1 with pointer to `raid close`. REQ-011. |
| `test_close_already_closed_refused` | — | Closing a Closed item: exit 1; no new history entry. REQ-011. |

**Test data:** R-001 (Open); today fixed at 2026-10-30.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- MEDIUM tier: show the owner the diff before committing.
