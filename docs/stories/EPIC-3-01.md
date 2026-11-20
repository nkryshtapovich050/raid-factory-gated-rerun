# EPIC-3-01 — Automatic flag display

**Story:** As a project manager, I want `raid list` and `raid flag` to visually mark items that are unowned, overdue, or stale, so that I can see at a glance what needs attention without reading every record.

**Parent epic:** EPIC-3

**Covers:** REQ-008, REQ-017

**Size:** S

**Dependencies:** EPIC-2-01

---

## Acceptance criteria

**AC1 — OVERDUE flag in raid list**
Given I-001 "Test environment down" with `due_date`=yesterday and `status="Open"`,
when `raid list` runs,
then I-001 is shown with the `[OVERDUE]` label.

**AC2 — STALE flag in raid list**
Given R-001 with `last_updated_date`=15 days ago and `status="Open"`,
when `raid list` runs,
then R-001 is shown with the `[STALE]` label.

**AC3 — UNOWNED flag in raid list**
Given A-001 with `owner=""` (empty) and `status="Open"`,
when `raid list` runs,
then A-001 is shown with the `[UNOWNED]` label.

**AC4 — Multiple flags on one item**
Given D-001 with `owner=""`, `due_date`=yesterday, `last_updated_date`=20 days ago, `status="Open"`,
when `raid list` runs,
then D-001 is shown with all three labels: `[UNOWNED]`, `[OVERDUE]`, `[STALE]`.

**AC5 — Closed items are not flagged**
Given R-002 with `due_date`=yesterday and `status="Closed"`,
when `raid list --all` runs,
then R-002 is not marked `[OVERDUE]`.

**AC6 — raid flag: only flagged items shown**
Given a log with 3 flagged items and 10 unflagged items,
when `raid flag` runs,
then exactly the 3 flagged items are listed with their flag labels; the 10 unflagged items are not shown.
