# EPIC-3-01 — `raid flag` — stale items (not updated in 14+ days)

**Epic:** EPIC-3 Flags & Alerts · **Covers:** REQ-012(c) · **Size:** S · **Build order:** 18 of 25
**Depends on:** EPIC-2-03

**Story:** As a project manager, I want items that have not been updated in two weeks to be flagged, so that old risks do not quietly rot without anyone noticing.

## Acceptance criteria

1. Given today is 2026-10-29 and item R-001 has `last_updated: 2026-10-14` (15 days ago) and `status: Open`, when `raid flag` is run, then R-001 appears with a "stale" label.

2. Given today is 2026-10-29 and item A-001 has `last_updated: 2026-10-16` (13 days ago) and `status: Open`, when `raid flag` is run, then A-001 does not appear as stale (14 days is the boundary; stale means strictly more than 14 days).

3. Given item I-001 has `last_updated: 2026-10-01` (28 days ago) and `status: Closed`, when `raid flag` is run, then I-001 does not appear as stale (Closed items are excluded from all flag categories).

4. When `raid flag` runs, then `raid-log.json` is byte-identical before and after.

## Notes

`last_updated` is set by `raid update` and `raid close` (EPIC-2-03, EPIC-2-04). For a newly accepted item, `last_updated = raised_date`. Stale boundary: strictly greater than 14 calendar days. The EPIC-3-04 story adds the grouped output format.
