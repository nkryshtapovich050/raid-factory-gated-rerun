# EPIC-3-02 — `raid flag` — overdue items (past due_date, not Closed)

**Epic:** EPIC-3 Flags & Alerts · **Covers:** REQ-012(b) · **Size:** S · **Build order:** 19 of 25
**Depends on:** EPIC-3-01

**Story:** As a delivery manager, I want items that have passed their due date to be flagged, so that nothing misses its deadline without being noticed.

## Acceptance criteria

1. Given today is 2026-10-29 and D-001 "Cutover depends on Acme finance year-end close" has `due_date: 2026-10-25` and `status: Open`, when `raid flag` is run, then D-001 appears in the overdue section.

2. Given today is 2026-10-29 and R-001 has `due_date: 2026-10-29` (today), when `raid flag` is run, then R-001 does not appear as overdue (overdue means strictly before today, not including today).

3. Given I-001 has `due_date: 2026-10-01` and `status: Closed`, when `raid flag` is run, then I-001 does not appear as overdue (Closed items excluded).

4. Given A-001 has no `due_date`, when `raid flag` is run, then A-001 does not appear as overdue.

## Notes

Overdue boundary: `due_date < today` (strictly). Items with no `due_date` are never overdue. The dependency D-001 from the 7 Oct sample notes (due 2026-10-25) is a natural fixture for this story.
