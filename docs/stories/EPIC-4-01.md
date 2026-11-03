# EPIC-4-01 — `raid summary` — top risks by severity and new-this-week section

**Epic:** EPIC-4 Weekly Summary · **Covers:** REQ-013 (top risks, new items) · **Size:** S · **Build order:** 22 of 25
**Depends on:** EPIC-3-01, EPIC-2-04

**Story:** As a delivery manager, I want one command to generate a RAID summary with the top risks and items raised this week, so that Friday's update takes minutes instead of 45.

## Acceptance criteria

1. Given a log with R-001 (Risk, High, Open, raised 2026-10-07), R-002 (Risk, Medium, Open, raised 2026-10-07), and A-001 (Assumption, High, Open, raised 2026-10-07), when `raid summary` is run, then the "Top Risks" section lists R-001 before R-002 (High before Medium); A-001 does not appear in "Top Risks" because it is not a Risk type.

2. Given today is 2026-10-14 and items have `raised_date: 2026-10-07` (7 days ago) and `raised_date: 2026-10-06` (8 days ago), when `raid summary` is run, then only the 2026-10-07 items appear under "New This Week" (ASS-02: last 7 calendar days includes today and 6 prior days).

3. Given a log where no Risk items exist (only Assumptions and Issues), when `raid summary` is run, then the "Top Risks" section is present and says "None".

4. When `raid summary` is run, then `raid-log.json` is byte-identical before and after.

## Notes

"New This Week" = `raised_date` within the last 7 calendar days (ASS-02 confirmed). "Top Risks" = non-Closed Risk items, sorted by severity (High first, then Medium, then Low). The summary is written to stdout (or a named file); exact format is finalized in EPIC-4-03.
