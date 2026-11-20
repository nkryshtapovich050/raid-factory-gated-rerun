# EPIC-3-03 — Duplicate detection in review

**Story:** As a delivery manager, I want `raid review` to detect when a proposal is likely a duplicate of an existing log item and show them side-by-side so I can merge, keep both, or reject the proposal.

**Parent epic:** EPIC-3

**Covers:** REQ-007

**Size:** M

**Dependencies:** EPIC-1-02

---

## Acceptance criteria

**AC1 — Similar title detected: user prompted to merge, keep-both, or reject**
Given `raid-log.json` contains R-001 titled "Security review delay",
and `pending.json` contains a Risk proposal titled "Security review still delayed" (≥80% similar),
when `raid review` processes that proposal,
then both R-001 and the proposal are displayed side-by-side,
and the user is prompted: merge / keep-both / reject.

**AC2 — Merge: existing item updated, no new entry created**
Given the duplicate scenario from AC1,
when the user chooses merge,
then only R-001 exists (possibly with its description updated from the proposal);
no new Risk entry is created.

**AC3 — Keep-both: new entry created alongside existing**
Given the same scenario,
when the user chooses keep-both,
then R-001 is unchanged and a new Risk entry R-NNN is created for the proposal.

**AC4 — Reject: neither item modified**
Given the same scenario,
when the user rejects the proposal,
then R-001 is unchanged and no new entry is created.

**AC5 — No duplicate: proposal proceeds normally**
Given a proposal titled "Budget overrun risk" with no similar title in the log (< 80% similarity to all existing items),
when `raid review` processes it,
then no duplicate warning is shown; the user accepts or rejects it as normal.

**AC6 — Type boundary: same title but different type does not trigger duplicate**
Given R-001 titled "ERP CSV format" (Risk) and a proposal titled "ERP CSV format" (Assumption),
when `raid review` processes the Assumption proposal,
then no duplicate warning is shown (types differ).

**AC7 — Multiple matches: all shown**
Given two existing items R-001 "Supplier delay" and R-002 "Supplier lead time delay",
and a proposal "Supplier delivery delay" (Risk),
when `raid review` processes the proposal,
then both R-001 and R-002 are shown as candidates.
