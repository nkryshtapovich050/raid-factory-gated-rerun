# EPIC-3-02 — Filter list by owner

**Story:** As a project manager, I want to run `raid list --owner <name>` to see only items assigned to me, so that I can complete my weekly update in under 5 minutes without reading the whole log.

**Parent epic:** EPIC-3

**Covers:** REQ-009

**Size:** S

**Dependencies:** EPIC-3-01

---

## Acceptance criteria

**AC1 — Owner filter: only matching items shown**
Given items owned by "Priya Nair" (R-001, I-001), "Sean Murphy" (R-002), and an unowned item (A-001),
when `raid list --owner priya` runs,
then R-001 and I-001 are shown; R-002 and A-001 are not shown.

**AC2 — Case-insensitive match**
Given an item with `owner="Priya Nair"`,
when `raid list --owner PRIYA` runs,
then that item is shown.

**AC3 — Substring match**
Given an item with `owner="Priya Nair"`,
when `raid list --owner nair` runs,
then that item is shown.

**AC4 — No matches: empty result, no error**
Given no items owned by "Lena",
when `raid list --owner lena` runs,
then the command exits zero and outputs a message indicating no items matched (not an error).
