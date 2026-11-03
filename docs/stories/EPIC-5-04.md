# EPIC-5-04 — File permissions: data files created 0600 on POSIX

**Epic:** EPIC-5 Data Safety & Reliability · **Covers:** REQ-022, NFR-004 · **Size:** S · **Build order:** 4 of 25
**Depends on:** EPIC-1-01

**Story:** As a delivery manager, I want data files to be readable only by me, so that other users on the same machine cannot access project log data.

## Acceptance criteria

1. On a POSIX system, given `raid review` creating `raid-log.json` for the first time, when the file mode is checked after creation, then it is 0600 (owner read/write only).

2. On a POSIX system, given `raid-log.json` already exists with a wider mode (e.g. 0644, set by a direct file edit), when `raid update` writes a change, then the file mode after the write is 0600.

3. On a POSIX system, given any internal ID-counter or state file created by the CLI, when its mode is checked, then it is 0600.

## Notes

Mode 0600 is set just before the rename step (so an existing wider-mode file becomes private at the next write). On Windows, `os.stat` mode checks behave differently; the test is skipped on non-POSIX platforms via `pytest.mark.skipif(sys.platform == 'win32', ...)`.
