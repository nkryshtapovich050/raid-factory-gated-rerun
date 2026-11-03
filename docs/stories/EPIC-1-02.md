# EPIC-1-02 — Reject and edit proposals; enforce owner before acceptance

**Epic:** EPIC-1 Extraction & Review · **Covers:** REQ-003 (edit/reject paths), REQ-006 · **Size:** S · **Build order:** 5 of 25
**Depends on:** EPIC-1-01

**Story:** As a delivery manager, I want to correct a proposal before accepting it and be blocked if I try to accept one with no owner, so that only valid, owned items enter the log.

## Acceptance criteria

1. Given `pending.json` with a proposal that has `owner: ""`, when the reviewer attempts to accept it, then acceptance is refused, the reviewer is prompted for an owner, and after entering "Priya Nair" the item is accepted into the log with owner="Priya Nair".

2. Given `pending.json` with two proposals, when the reviewer rejects the first and accepts the second, then `raid-log.json` contains exactly the second item; the rejected proposal does not appear in the log or any other file.

3. Given a proposal with type=Issue and owner="" during review, when the reviewer edits the type to Risk and the owner to "Sean Murphy" and then accepts it, then the log contains R-001 with type=Risk and owner="Sean Murphy".

4. Given a proposal under review where the reviewer is prompted for an owner, when the reviewer presses Enter without supplying a value, then the command refuses to proceed with an empty owner and prompts again; the log is unchanged until a non-empty owner is provided or the review is cancelled.

## Notes

Severity is High, Medium or Low only (NEED-17). `pending.json` is cleared on successful completion of review.
