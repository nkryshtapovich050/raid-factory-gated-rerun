# EPIC-5-01 — Atomic writes — crash safety

**Epic:** EPIC-5 Data Safety & Reliability · **Covers:** REQ-015, NFR-002 · **Size:** S · **Build order:** 2 of 25
**Depends on:** EPIC-1-01

**Story:** As a delivery manager, I want the log to survive a crash in the middle of a save, so that I never lose items I have already accepted.

## Acceptance criteria

1. Given a log holding R-001 and R-002, when a write that adds R-003 is interrupted after the temporary file is written but before the rename replaces the log, then `raid-log.json` parses as valid JSON and contains exactly R-001 and R-002.

2. Given any write operation (`raid review`, `raid update`, `raid close`), when a crash is injected at each step of the write (before temp write, after temp write, after rename), then `raid-log.json` is always either the complete before state or the complete after state — never partial, never empty.

3. Given a successful `raid review` run that accepts two proposals, when it completes, then no temporary file remains in the project folder.

## Notes

The implementation writes to a temp file in the same directory then renames it (atomic on POSIX). Criterion 2 is tested by monkeypatching `os.rename` to raise an exception. Criterion 1 is a special case of criterion 2 for the specific failure point described in REQ-015.
