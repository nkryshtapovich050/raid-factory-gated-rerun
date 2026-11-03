# EPIC-1-01 — Validate pending.json and accept proposals into the log (thin slice)

**Epic:** EPIC-1 Extraction & Review · **Covers:** REQ-001 (core fields), REQ-002, REQ-003, REQ-004 · **Size:** M · **Build order:** 1 of 25
**Depends on:** nothing (thin slice) · **Resolves:** —

**Story:** As a delivery manager, I want to run `raid review` against a valid `pending.json` and accept proposals, so that reviewed items enter the log with stable IDs and I have a working end-to-end flow.

## Acceptance criteria

1. Given a fixture `pending.json` with two proposals from the 7 Oct sample notes — P1 (Risk, title="Cloud security review may delay cutover", owner="Tom Brennan", severity=High, source_excerpt="Tom said the client security review for the new cloud tenant hasn't started; Lena thinks it could take 3-4 weeks") and P2 (Issue, title="Test environment down since Monday", owner="Priya Nair", severity=Medium) — when `raid review` is run and the user accepts both, then `raid-log.json` contains exactly R-001 and I-001 with those titles, status=Open, and a `raised_date` equal to today.

2. Given the log from criterion 1, when `raid list` is run, then both items appear with ID, type, title, owner, severity, and status; no other items are shown.

3. Given a log holding R-001, when a later `raid review` accepts one more Risk, then it receives R-002 and R-001 is unchanged.

4. Given a `pending.json` with two proposals where the reviewer accepts the first and rejects the second, then `raid-log.json` contains exactly the accepted item; the rejected proposal does not appear in any output file.

5. Given a project folder with no `pending.json`, when `raid review` is run, then the command exits with code 0 and prints a message that there is nothing to review; the log is unchanged (or not created if it did not already exist).

## Notes

This is the first story to build; it delivers the whole path from a fixture file to a listed log entry. `pending.json` is cleared (proposals removed) once review is complete. The items in the fixture correspond to lines from `inputs/sample-meeting-notes.md`; each test that cites a REQ ID names that ID in a comment.
