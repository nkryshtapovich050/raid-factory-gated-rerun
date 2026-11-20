# EPIC-1-02 — Review proposals: accept, edit, reject

**Story:** As a delivery manager, I want to run `raid review` to work through each proposal in `pending.json` and accept, edit, or reject each one, so that only confirmed items enter `raid-log.json` with stable IDs, all required fields, and a crash-safe atomic write.

**Parent epic:** EPIC-1

**Covers:** REQ-002, REQ-003, REQ-004, REQ-005, REQ-015

**Size:** M

**Dependencies:** EPIC-1-01

---

## Acceptance criteria

**AC1 — Schema validation: invalid pending.json rejected before review**
Given `pending.json` where one proposal is missing the required `type` field,
when `raid review` is invoked,
then the CLI exits non-zero, prints a message naming `type` as the missing field,
and `raid-log.json` is not modified.

**AC2 — Accept: item stored with all required fields**
Given valid `pending.json` containing the security-review-delay Risk from the 7 Oct meeting,
when the user accepts it in `raid review`,
then `raid-log.json` gains an entry with:
`id="R-001"`, `type="Risk"`, `title` referencing the security review, `source_excerpt` containing text from the notes, `created_date`=today (ISO-8601), `status="Open"`, `change_history=[]`, `client_action=false`.

**AC3 — Edit then accept: edited field stored**
Given a proposal with `owner` empty,
when the user changes `owner` to "Sean Murphy" and accepts,
then the stored item has `owner="Sean Murphy"`.

**AC4 — Reject: item absent from log**
Given a proposal,
when the user rejects it in `raid review`,
then no new entry with that title appears in `raid-log.json`.

**AC5 — Full session: exact count in log**
Given `pending.json` with 6 proposals (representing the 7 Oct meeting items),
when the user accepts 3, edits-then-accepts 2, and rejects 1,
then `raid-log.json` has exactly 5 new entries; the rejected item is absent.

**AC6 — Stable IDs: monotonically increasing per type, never reused**
Given `raid-log.json` already contains R-001 and R-002,
when two new Risk proposals are accepted,
then they receive IDs R-003 and R-004 in order;
R-001 and R-002 retain their original values.

**AC7 — Atomic write: crash leaves log intact**
Given a mock that raises an exception after the temp file is written but before `os.replace()` completes,
when `raid review` is rerun on the same `pending.json`,
then `raid-log.json` is in its prior complete state (not truncated or partially written).
