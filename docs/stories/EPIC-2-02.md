# EPIC-2-02 — `raid show` — all fields and full history

**Epic:** EPIC-2 Log Management · **Covers:** REQ-009, REQ-019 (history display) · **Size:** S · **Build order:** 8 of 25
**Depends on:** EPIC-1-01, EPIC-1-03

**Story:** As a delivery manager, I want to see all fields and the complete change history of any item, so that I can answer the client when they challenge it.

## Acceptance criteria

1. Given R-001 accepted with source_excerpt="Tom said the client security review for the new cloud tenant hasn't started; Lena thinks it could take 3-4 weeks", when `raid show R-001` is run, then the output shows: id, type, title, description, owner, severity, status, due_date, source_excerpt (that exact text), raised_date, and last_updated.

2. Given R-001 with two history entries recorded after two `raid update` calls, when `raid show R-001` is run, then both history entries appear in chronological order, each with `field`, `old_value`, `new_value`, and a valid ISO 8601 `changed_at` timestamp.

3. Given a non-existent ID R-999, when `raid show R-999` is run, then the command exits with code 1 and the message names R-999 as not found.

4. When `raid show R-001` runs, then `raid-log.json` is byte-identical before and after.

## Notes

History entries are appended by `raid update` and `raid close` (EPIC-2-03, EPIC-2-04). A newly accepted item may have an empty history array if no updates have been made yet; this is valid and the display shows "No history".
