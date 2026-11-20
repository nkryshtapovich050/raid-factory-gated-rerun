# EPIC-2-03 — Close items

**Story:** As a project manager, I want to run `raid close <id> --reason <text>` to mark an item Closed with a date and reason, so that the audit trail is preserved and the sponsor can see when and why an item was resolved.

**Parent epic:** EPIC-2

**Covers:** REQ-010

**Size:** S

**Dependencies:** EPIC-2-02

---

## Acceptance criteria

**AC1 — Close: status, date, and reason stored; item retained**
Given Open item R-001 "Security review delay",
when `raid close R-001 --reason "Security review completed on 2026-10-20"` runs,
then R-001 has `status="Closed"`, `closed_date`=today (ISO-8601), `close_reason="Security review completed on 2026-10-20"`;
R-001 remains in `raid-log.json` and appears with `raid show R-001`.

**AC2 — Change history: close event recorded**
Given R-001 before closing has `change_history` with 0 entries,
when `raid close R-001 --reason "..."` runs,
then `change_history` gains one entry recording the status change to Closed.

**AC3 — Closed item excluded from default list**
Given R-001 is now Closed,
when `raid list` runs (no --all flag),
then R-001 is not shown;
when `raid list --all` runs,
then R-001 is shown with status=Closed.

**AC4 — Unknown ID returns error**
Given no item with ID R-999,
when `raid close R-999 --reason "done"` runs,
then the CLI exits non-zero with a message; `raid-log.json` is not modified.
