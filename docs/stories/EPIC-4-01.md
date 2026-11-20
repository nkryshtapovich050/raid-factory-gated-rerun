# EPIC-4-01 — Generate weekly RAID summary

**Story:** As a delivery manager, I want to run `raid summary` to produce a markdown document covering the five key sections a sponsor needs, so that I can send a client-ready update in under a minute instead of 45 minutes.

**Parent epic:** EPIC-4

**Covers:** REQ-012, NFR-005

**Size:** M

**Dependencies:** EPIC-3-01

---

## Acceptance criteria

**AC1 — Five sections present**
Given a `raid-log.json` with at least one item in each category (open Risk, new item, overdue item, open Dependency with `waiting_on` set, item with `client_action=true`),
when `raid summary` runs,
then the markdown output contains five labelled sections:
(1) top open Risks by severity,
(2) items new since `last_summary_date`,
(3) overdue and stale items,
(4) open Dependencies with `waiting_on` values,
(5) items with `client_action=true`.

**AC2 — Word count ≤500**
Given any populated log,
when `raid summary` runs,
then the word count of the narrative prose sections is ≤500.

**AC3 — No IDs in prose**
Given a log with item R-001 "Security review delay",
when `raid summary` runs,
then the string "R-001" does not appear in the prose paragraphs (may appear in a reference table at the end).

**AC4 — New items section uses last_summary_date**
Given `last_summary_date`=2026-11-10 and two items created on 2026-11-12 and 2026-11-08,
when `raid summary` runs,
then section 2 lists only the item created on 2026-11-12; the older item is not in the "new" section.

**AC5 — Output written to file; last_summary_date updated**
Given no `--stdout` flag,
when `raid summary` runs,
then a markdown file named `raid-summary-<date>.md` is created in the current directory,
and `last_summary_date` metadata is updated to today.

**AC6 — Weekly workflow within 5 minutes (NFR-005)**
Given a 50-item log with realistic flag distribution,
when `raid flag`, `raid summary`, `raid update R-001 severity=Low`, and `raid update R-002 owner=Priya` are each run once in sequence,
then the total wall-clock time for all four commands combined is ≤30 seconds (the 5-minute NFR budget covers human reading and decision time; the 30-second machine-time gate ensures the tool is not the bottleneck).
