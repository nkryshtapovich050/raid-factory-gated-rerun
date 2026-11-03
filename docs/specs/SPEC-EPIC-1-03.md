# SPEC-EPIC-1-03 — Source excerpt stored and immutable

**Story:** EPIC-1-03 · **Covers:** REQ-017 · **Components:** COMP-04, COMP-05
**Build order:** 6 of 25 · **Risk tier:** MEDIUM (Adds an immutability rule to the store.) · **Depends on:** SPEC-EPIC-1-01

## Why

As a delivery manager, I want every accepted item to store the exact text it came from and for that text to be locked, so that I can show the client what was actually said when they challenge an item.

REQ-017 requires `source_excerpt` to be immutable after acceptance (NEED-03).

## Capabilities

- `src/raid/store.py`: `add_item` stores `source_excerpt` from the accepted proposal exactly as given. `update_item` refuses any attempt to change `source_excerpt`, returning an error with "source_excerpt is immutable".
- `cli.py`: `raid update <ID> --source-excerpt "..."` is refused with code 1 before the store is called.

## Constraints

- `source_excerpt` is required and non-empty in `pending.json` (ADR-004, REQ-002).
- It cannot be set to empty or changed via any CLI command (REQ-017).

## Non-goals

- Displaying `source_excerpt` in `raid show` (SPEC-EPIC-2-02).
- Validating that the excerpt appears in the notes (the CLI never reads notes).

## Success signal

After accepting a proposal, `raid update R-001 --source-excerpt "changed"` exits 1 and `raid-log.json` still contains the original excerpt.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_excerpt_stored_exactly` | 1 | R-001's `source_excerpt` in the log equals P1's excerpt character-for-character. REQ-017. |
| `test_update_source_excerpt_refused` | 2 | `raid update R-001 --source-excerpt "X"`: exit 1; message says immutable; excerpt unchanged. REQ-017. |
| `test_show_does_not_change_log` | 3 | After `raid show R-001`: `raid-log.json` byte-identical. REQ-017. |
| `test_store_refuses_excerpt_update` | 2 | Direct call to `store.update_item` with `source_excerpt` in changes: raises an error. REQ-017. |

**Test data:** `valid_two.json` from SPEC-EPIC-1-01.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-017.
- MEDIUM tier: show the owner the diff before committing.
