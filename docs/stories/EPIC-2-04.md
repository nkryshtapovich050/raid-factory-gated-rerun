# EPIC-2-04 — `raid close` — status lifecycle and mandatory close reason

**Epic:** EPIC-2 Log Management · **Covers:** REQ-011 · **Size:** S · **Build order:** 11 of 25
**Depends on:** EPIC-2-02, EPIC-2-03

**Story:** As a project manager, I want to close an item with a reason and have status transitions enforced, so that "Closed" in the log can be trusted.

## Acceptance criteria

1. Given a newly accepted item, then its status is `Open`.

2. Given open item R-001, when `raid close R-001 --reason "Risk has passed; security review completed on time"` is run, then R-001 has `status: Closed`, `closed_date: today`, `close_reason: "Risk has passed; security review completed on time"`, and a history entry records the closure.

3. Given `raid close R-001` without `--reason`, then the command exits with code 1 with a message that `--reason` is required; R-001 is unchanged.

4. Given Closed item R-001, when `raid list` is run without filters, then R-001 does not appear; when `raid list --status Closed` is run, then R-001 does appear.

5. Given `raid update R-001 --status Closed` is run on an open item, then the command exits with code 1 with a message directing the user to use `raid close`.

## Notes

`raid close` is the only command that transitions an item to Closed (REQ-011). Closed items remain in the log permanently (REQ-016). The status transitions are Open → Mitigating → Closed; items can also move from Open directly to Closed.
