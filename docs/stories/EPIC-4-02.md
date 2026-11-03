# EPIC-4-02 — `raid summary` — overdue, unowned, and needs-decision sections

**Epic:** EPIC-4 Weekly Summary · **Covers:** REQ-013 (remaining sections) · **Size:** S · **Build order:** 23 of 25
**Depends on:** EPIC-4-01, EPIC-3-04

**Story:** As a client sponsor, I want the summary to show overdue items, unowned items, and things that need a decision, so that I know what needs action without reading the full log.

## Acceptance criteria

1. Given today is 2026-10-29 and D-001 "Cutover depends on Acme finance year-end close" has `due_date: 2026-10-25` (overdue) and `status: Open`, when `raid summary` is run, then D-001 appears in the "Overdue" section.

2. Given R-002 has `owner: ""` (unowned), when `raid summary` is run, then R-002 appears in the "Unowned Items" section.

3. Given R-001 (Open, stale — `last_updated` 15 days ago) and D-001 (Open, overdue), when `raid summary` is run, then both appear under "Needs a Decision" because they have Open status and appear in `raid flag` output (OQ-003 resolved: flagged Open/Mitigating items).

4. Given I-001 (Closed, overdue), when `raid summary` is run, then I-001 does not appear under "Needs a Decision" (Closed items excluded).

5. Given a log where no items are overdue or unowned, then the "Overdue" and "Unowned Items" sections are present and each says "None".

## Notes

"Needs a Decision" = items with status Open or Mitigating that have at least one active flag (unowned, overdue, or stale). This reuses the flag logic from EPIC-3 (OQ-003 resolved in epics.md).
