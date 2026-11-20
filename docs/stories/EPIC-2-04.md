# EPIC-2-04 — Manually add an item

**Story:** As a delivery manager, I want to run `raid add --type <type> --title <title> ...` to add a RAID item without going through pending.json, so that I can capture items that come up outside of a meeting notes file.

**Parent epic:** EPIC-2

**Covers:** REQ-014

**Size:** S

**Dependencies:** EPIC-2-01

---

## Acceptance criteria

**AC1 — Required fields: item stored with stable ID**
Given `raid add --type Risk --title "Key analyst on leave in November" --owner "Sean Murphy" --severity High` runs,
then a new item R-NNN appears in `raid-log.json` with `type="Risk"`, `title="Key analyst on leave in November"`, `owner="Sean Murphy"`, `severity="High"`, `created_date`=today, `source_excerpt=""`, `status="Open"`, `change_history=[]`.

**AC2 — Optional fields: due date and description stored**
Given `raid add --type Assumption --title "ERP export is UTF-8" --due 2026-11-01 --description "Check with Lena"` runs,
then the stored item has `due_date="2026-11-01"` and `description="Check with Lena"`.

**AC3 — ID continues the sequence**
Given the highest existing Risk ID is R-003,
when a new Risk is added via `raid add`,
then it receives R-004.

**AC4 — Missing required argument returns error**
Given `raid add --type Risk` (no --title),
when the command runs,
then it exits non-zero with a message stating `--title` is required; `raid-log.json` is not modified.
