# SPEC-EPIC-2-07 — No-delete enforcement

**Story:** EPIC-2-07 · **Covers:** REQ-016 · **Components:** COMP-03, COMP-05
**Build order:** 17 of 25 · **Risk tier:** LOW (Tests only; the behaviour is already absent — no delete code exists.) · **Depends on:** SPEC-EPIC-2-01

## Why

As a project manager, I want it to be impossible to delete log items through the CLI, so that the audit trail required by the client PMO is always complete.

REQ-016: no delete command; `raid close` is the only terminal state (NEED-13).

## Capabilities

- `tests/test_no_delete.py`: assertions over the finished CLI and store.
- No code is added. If a delete path exists anywhere, this spec removes it.

## Constraints

- The CLI has no `delete` or `remove` sub-command (REQ-016).
- `store.py` exposes no function whose name contains "delete" or "remove".
- `raid delete` is unknown and exits non-zero (REQ-016).

## Non-goals

- Hiding Closed items by default (they are already excluded from `raid list` default view).
- Archiving.

## Success signal

`raid --help` lists no `delete` command; `raid delete R-001` exits 1 with a message; R-001 is unchanged.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_help_has_no_delete` | 1 | `--help` output contains no "delete" or "remove" sub-command. REQ-016. |
| `test_raid_delete_exits_1` | 2 | `raid delete R-001`: exit 1; message explains items cannot be deleted. REQ-016. |
| `test_log_unchanged_after_delete_attempt` | 3 | Log byte-identical after `raid delete`. REQ-016. |
| `test_store_has_no_delete_function` | 1 | `grep -r "def delete\|def remove" src/` returns empty. REQ-016. |

**Test data:** A log with R-001.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-016.
- LOW tier: proceed once tests are green, then commit.
