# EPIC-5-02 — History immutability and log integrity

**Epic:** EPIC-5 Data Safety & Reliability · **Covers:** REQ-019, NFR-005, NFR-010 · **Size:** S · **Build order:** 10 of 25
**Depends on:** EPIC-2-03

**Story:** As a project manager, I want history entries to be append-only and item IDs to be unique and never reused, so that the audit trail is tamper-evident and items cannot be confused.

## Acceptance criteria

1. Given R-001 with two history entries (field=status, field=severity), when any read command (`raid list`, `raid show`, `raid flag`, `raid summary`) runs, then those two entries are byte-identical afterwards; no command removes or modifies existing history.

2. Given a log with items R-001 and R-002, when a third Risk is accepted via `raid review`, then it receives R-003; its ID equals no existing ID in the log.

3. Given R-001 and R-002 exist, R-002 is then closed, and a new Risk is accepted, then it receives R-003 — not R-002 (IDs are not recycled after closure).

4. Given R-001 with one history entry, when `raid update R-001` is refused (e.g. attempting to set `status: Closed`), then the history still contains exactly that one entry and has not grown.

5. Given a sequence of `raid review`, `raid update`, and `raid close` operations, when the item count in `raid-log.json` is checked after each write, then it is monotonically non-decreasing (items are never removed).

## Notes

NFR-010 (ID uniqueness and monotonic count) and NFR-005 (every modifying command appends history; source_excerpt immutable) are both verified here. Each test cites its REQ or NFR ID.
