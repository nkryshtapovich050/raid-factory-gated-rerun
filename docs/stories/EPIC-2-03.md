# EPIC-2-03 — `raid update` — edit fields and append history

**Epic:** EPIC-2 Log Management · **Covers:** REQ-010, REQ-019 · **Size:** S · **Build order:** 9 of 25
**Depends on:** EPIC-2-01, EPIC-2-02

**Story:** As a project manager, I want to update any field of an existing item and have every change recorded automatically, so that the log is current and provides a full audit trail.

## Acceptance criteria

1. Given item R-001 with `status: Open`, when `raid update R-001 --status Mitigating` is run, then R-001 has `status: Mitigating`, `last_updated` is today, and a history entry is appended with `field: "status"`, `old_value: "Open"`, `new_value: "Mitigating"`, and a valid ISO 8601 `changed_at`.

2. Given item R-001 with `severity: High`, when `raid update R-001 --severity Medium` is run, then `severity` is `Medium` and a history entry records the change from High.

3. Given a Closed item R-002, when `raid update R-002 --description "new text"` is run, then the command exits with code 1 with a message that Closed items cannot be updated; R-002 is unchanged.

4. Given `raid update R-001 --status Closed` is run, then the command exits with code 1 with a message directing the user to use `raid close` instead.

5. Given a non-existent ID R-999, when `raid update R-999 --severity Low` is run, then the command exits with code 1 and identifies R-999 as not found; the log is unchanged.

## Notes

`source_excerpt` cannot be updated (REQ-017, EPIC-1-03). The type field cannot be changed after acceptance. Each change appends exactly one history entry per field changed.
