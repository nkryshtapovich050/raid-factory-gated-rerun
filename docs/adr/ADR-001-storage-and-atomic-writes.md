# ADR-001: One JSON file per project, saved by write-then-replace

**Status:** Accepted (2026-10-30, with the approval of stage 3)
**Owner:** Project owner · **Date:** 2026-10-30
**Driven by:** REQ-004, REQ-015, REQ-016, REQ-019, NFR-002, NFR-010; brief ("JSON file per project")
**Review trigger:** a log is expected to exceed a few thousand items, or a later version must let more than one person write to the same log at once.

## Context

The brief requires a local JSON file per project that "must survive a crash mid-write and never lose accepted items." The delivery manager wants local files with no new system to install. Log size is unknown; nothing in the brief or interviews suggests more than hundreds of items for v1.

## Alternatives considered

| # | Option | For | Against |
|---|--------|-----|---------|
| 1 | **One JSON file, whole file rewritten on each change: write to a temporary file in the same folder, flush, then replace the log in one OS-level rename** | Matches the brief. Human-readable; diff-able. Replace is all-or-nothing: a crash leaves either the old or the new complete file | Rewrites everything on every change. No protection if two writers run concurrently |
| 2 | SQLite database | Real transactions; in stdlib; handles two writers | Binary, not human-readable. Not what the brief asks for |
| 3 | Append-only file (one event per line) | Natural audit trail; appends are cheap | State must be rebuilt by replaying on every read; torn last line needs handling; harder to read by eye |
| 4 | Write in place, keep a `.bak` copy | Simplest code | A window exists where the file is truncated or half-written; recovery requires manual intervention |

## Decision

Option 1. `raid-log.json` holds a schema version, a per-type ID counter (`"counters": {"R": n, "A": n, "I": n, "D": n}`), and the list of items. One save routine in COMP-05 (Log store) is the only code that writes it: serialise the new state, write to a temp file alongside the log, flush to disk, replace by rename. Before replacing, a save guard verifies that no existing item ID and no existing history entry is missing or changed; if the check fails, the save is aborted and the log is untouched.

## Consequences

- Good: REQ-015 (crash-safe writes) and NFR-002 are met by a standard, testable technique.
- Good: the per-type counter ensures a closed item's ID is never reused (REQ-004, NFR-010).
- Good: the file stays human-readable; the delivery manager can open it in any text editor.
- Bad: every change rewrites the whole file. Acceptable at hundreds of items (NFR-001 at 500 items); not acceptable at tens of thousands — a multi-user successor ADR would revisit.
- Bad: two simultaneous saves means the last one wins and the other's change is lost silently. v1 is single-user (ASS-03) and this is a listed known limitation.
- Bad: a crash can leave a stray temp file in the project folder. It is harmless and overwritten by the next save.

## Agent-readable summary

Only the log store writes `raid-log.json`, always through the single write-temp-flush-rename routine with its save guard. Do not write the log in place, do not add a second writer, and do not introduce a database.
