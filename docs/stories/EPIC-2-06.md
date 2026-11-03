# EPIC-2-06 — Malformed log detection on read commands

**Epic:** EPIC-2 Log Management · **Covers:** REQ-023 · **Size:** S · **Build order:** 16 of 25
**Depends on:** EPIC-2-01, EPIC-2-02

**Story:** As a delivery manager, I want to be told clearly when the log file is corrupt, so that a bad file never silently produces wrong output or hides an item.

## Acceptance criteria

1. Given `raid-log.json` where item R-003 has `title: 42` (a number, not a string), when `raid list` is run, then the command exits with code 1 and the message identifies item R-003 and the `title` field as malformed.

2. Given `raid-log.json` where item A-001 is missing the required `description` field, when `raid show A-001` is run, then the command exits with code 1 and the message names the missing field.

3. Given `raid-log.json` where item I-001 has `status: "Suspended"` (an unknown status value), when `raid flag` is run, then the command exits with code 1 and the message names I-001 and the invalid `status` value.

4. In each of the above cases, `raid-log.json` is byte-identical after the command exits; no modification is made on detection of a malformed item.

## Notes

This story is a safety net. A well-operated log should not have malformed items because the CLI validates on write. But direct file editing can corrupt it. Detection must cover the three error classes named in REQ-023: missing required field, wrong type, unknown status value.
