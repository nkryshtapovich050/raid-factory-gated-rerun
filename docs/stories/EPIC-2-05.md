# EPIC-2-05 — `raid add` — manual item entry without pending.json

**Epic:** EPIC-2 Log Management · **Covers:** REQ-007 · **Size:** S · **Build order:** 15 of 25
**Depends on:** EPIC-1-01, EPIC-2-02

**Story:** As a delivery manager, I want to add an item directly when it did not come from notes, so that the log is complete even when I hear something verbally.

## Acceptance criteria

1. Given `raid add --type Risk --title "Key analyst on leave in November" --owner "Sean Murphy" --severity Medium --description "Acme key analyst unavailable for UAT in November"`, then the item is stored with a system-assigned ID (e.g. R-002 if R-001 exists), `raised_date: today`, and `source_excerpt: "manually added"`.

2. Given `raid add` without `--owner`, then the command prompts for an owner; if "Lena Chen" is entered, the item is created with `owner: "Lena Chen"`; if nothing is entered, the command exits with code 1 and the log is unchanged.

3. Given the item added in criterion 1, when `raid show` is called on it, then `source_excerpt` is exactly `"manually added"`.

4. Given `raid add --type Dependency --title "Waiting on legal sign-off" --owner "Sean Murphy" --severity High --description "..."`, then the item receives the next available Dependency ID (e.g. D-001 if no Dependencies exist yet).

## Notes

`source_excerpt` is set to the literal string `"manually added"` — not prompted (ASS-06 confirmed). The same field validation and owner requirement from `raid review` apply (REQ-007). Duplicate detection is not run for `raid add`; the manager is assumed to know the item is new.
