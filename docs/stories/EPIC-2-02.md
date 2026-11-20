# EPIC-2-02 — Update item fields

**Story:** As a project manager, I want to run `raid update <id> <field>=<value>` to change a field on an open item, so that the log stays current and every change is recorded in the item's history.

**Parent epic:** EPIC-2

**Covers:** REQ-011, NFR-004

**Size:** S

**Dependencies:** EPIC-2-01

---

## Acceptance criteria

**AC1 — Single field update: stored and history recorded**
Given R-001 with `severity="High"`,
when `raid update R-001 severity=Medium` runs,
then R-001 has `severity="Medium"`, `last_updated_date`=today (ISO-8601),
and `change_history` contains exactly one entry: `{field:"severity", old_value:"High", new_value:"Medium", changed_date:today}`.

**AC2 — Auditability: second update appends to history (NFR-004)**
Given R-001 after AC1 (severity=Medium, one history entry),
when `raid update R-001 owner=Priya` runs,
then `change_history` has two entries in order; the new entry records the owner change;
no other fields change.

**AC3 — Only named fields change**
Given R-001 with five fields,
when `raid update R-001 severity=Low` runs,
then only `severity` and `last_updated_date` are different from before; all other fields are unchanged.

**AC4 — Unknown ID returns error**
Given no item with ID R-999,
when `raid update R-999 severity=Low` runs,
then the CLI exits non-zero with a message; `raid-log.json` is not modified.
