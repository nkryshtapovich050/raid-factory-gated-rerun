# SPEC-EPIC-5-01 — Atomic writes — crash safety

**Story:** EPIC-5-01 · **Covers:** REQ-015, NFR-002 · **Components:** COMP-05, COMP-04
**Build order:** 2 of 25 · **Risk tier:** HIGH (The save routine: file writes and atomicity.) · **Depends on:** SPEC-EPIC-1-01

## Why

As a delivery manager, I want the log to survive a crash in the middle of a save, so that I never lose items I have already accepted.

REQ-015 requires write-then-rename so a crash leaves either the complete old file or the complete new file (NFR-002).

## Capabilities

- `src/raid/store.py`: one `_save(path, data)` used by every write: serialise to JSON, write to a temporary file (same folder, name `raid-log.json.tmp`), flush and `fsync`, then rename to replace the log.
- Save guard: before replacing, verify that every item ID present on disk also appears in the new content. If any ID is missing, abort with an error; the log is unchanged.
- `load()` on a file that is not valid JSON raises an error; the CLI prints it and exits 1. No command overwrites a log that failed to load.
- `pending.json` is rewritten by the same write-then-rename technique.
- A leftover `.tmp` file from an earlier crash is ignored on load and overwritten by the next save.

## Constraints

- Write-temp-then-rename is the only way the log is written (ADR-001, REQ-015).
- No existing item ID may disappear in a save (ADR-001).
- Each accept in review is saved before the next proposal is shown (NFR-002).

## Non-goals

- Guarding history entries against modification (SPEC-EPIC-5-02).
- File mode 0600 (SPEC-EPIC-5-04).
- Locking or detecting a concurrent second writer (known limitation L-2).

## Success signal

A test that makes the rename fail at each save step always finds the log equal to the complete before state; a test that interrupts review after the first accept finds R-001 in the log on the next run.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_failure_before_rename_keeps_old_log` | 1 | Monkeypatch `os.rename` to raise; log parses as valid JSON with R-001 and R-002; no partial state. REQ-015. |
| `test_failure_at_each_step_is_all_or_nothing` | 2 | Parametrised over write, fsync, rename: log equals before or after; never partial. NFR-002. |
| `test_interrupted_review_keeps_first_accept` | AC-3 | Accept one of three proposals then raise `KeyboardInterrupt`; R-001 is in the log; two proposals remain in `pending.json`. NFR-002. |
| `test_save_guard_refuses_dropped_id` | AC-1 | A monkeypatched save that omits an existing ID is refused; log unchanged. ADR-001. |
| `test_damaged_log_not_overwritten` | AC-1 | File containing `{bad json`: `raid review` and `raid list` exit 1 with a message; file is byte-identical. REQ-015. |
| `test_leftover_tmp_is_harmless` | AC-3 edge | A stray `.tmp` file exists before a save; it is overwritten and the save succeeds. |
| `test_no_id_lost_across_commands` | AC-2 | Run sequences of all commands built so far; the set of item IDs never shrinks. NFR-002. |

**Test data:** Logs built by tests in temporary folders; failure injection by replacing `os.rename` and `os.fsync` with functions that raise.

## Definition of done

- Every test in the test plan exists and passes; no Claude Code session, no network.
- Every test cites its REQ/NFR.
- The simple save from SPEC-EPIC-1-01 is gone; `grep -r "open.*raid-log" src/` finds exactly one location.
- HIGH tier gate 1 and gate 2 apply.
