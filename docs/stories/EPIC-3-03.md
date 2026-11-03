# EPIC-3-03 — `raid flag` — unowned items

**Epic:** EPIC-3 Flags & Alerts · **Covers:** REQ-012(a) · **Size:** S · **Build order:** 20 of 25
**Depends on:** EPIC-3-01

**Story:** As a delivery manager, I want items with no owner to be flagged, so that every log entry has someone accountable.

## Acceptance criteria

1. Given a log where R-002 has `owner: ""` (e.g. set by direct file edit, bypassing the CLI owner check — this flag is a safety net), when `raid flag` is run, then R-002 appears in an "Unowned" section.

2. Given R-001 with `owner: "Sean Murphy"`, when `raid flag` is run, then R-001 does not appear as unowned.

3. Given a Closed item with `owner: ""`, when `raid flag` is run, then it does not appear as unowned (Closed items excluded from all flag categories).

## Notes

REQ-006 prevents unowned items from entering the log through `raid review` or `raid add`, so in normal operation this section should be empty. The flag is a safety net for direct file edits or future data import paths.
