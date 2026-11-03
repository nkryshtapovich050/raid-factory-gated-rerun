# SPEC-EPIC-5-04 — File permissions: data files created 0600 on POSIX

**Story:** EPIC-5-04 · **Covers:** REQ-022, NFR-004 · **Components:** COMP-05
**Build order:** 4 of 25 · **Risk tier:** HIGH (File system security; touches the save routine from SPEC-EPIC-5-01.) · **Depends on:** SPEC-EPIC-5-01

## Why

As a delivery manager, I want data files to be readable only by me, so that other users on the same machine cannot access project log data.

REQ-022 requires mode 0600 on POSIX (NEED-07, NEED-16).

## Capabilities

- `src/raid/store.py`: in `_save()`, before the final `os.rename`, call `os.chmod(tmp_path, 0o600)`. This means every write — whether to a new file or an update — leaves the file at mode 0600. A file with a wider mode set by hand-editing becomes 0600 on the next write.
- Tests for Windows: `pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")` applied to all mode-checking tests.

## Constraints

- Mode is set on the temp file before rename (REQ-022, ADR-001): the rename atomically delivers a 0600 file.
- Windows is skipped; the test should still run on Linux/macOS (NFR-008).

## Non-goals

- Changing file ownership.
- Encrypting the log.

## Success signal

On a POSIX system, after `raid review` creates `raid-log.json` for the first time, `stat().st_mode & 0o777 == 0o600`.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_new_log_is_mode_0600` | 1 | After first write: `st_mode & 0o777 == 0o600`. Skipped on Windows. REQ-022. |
| `test_wider_mode_corrected_on_write` | 2 | Hand-set 0o644; after `raid update` write: mode is 0o600. Skipped on Windows. REQ-022. |
| `test_internal_counter_file_is_0600` | 3 | Any internal file the CLI creates (e.g. `.tmp` before rename) is not left with wider permissions. Skipped on Windows. REQ-022. |
| `test_mode_check_skipped_on_windows` | — | The skip condition is correct: on POSIX the test runs; on Windows it is skipped. |

**Test data:** Temporary folders created by tests.

## Definition of done

- All tests pass on POSIX; mode-check tests are skipped on Windows.
- Every test cites REQ-022.
- HIGH tier gate 1 and gate 2 apply.
