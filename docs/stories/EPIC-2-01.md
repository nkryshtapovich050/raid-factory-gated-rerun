# EPIC-2-01 — `raid list` with type / owner / status / severity filters

**Epic:** EPIC-2 Log Management · **Covers:** REQ-008 · **Size:** S · **Build order:** 7 of 25
**Depends on:** EPIC-1-01

**Story:** As a project manager, I want to see only the items assigned to me without scanning the full log, so that I can find what needs updating quickly.

## Acceptance criteria

1. Given a log with R-001 (Risk, Open, owner="Sean Murphy", severity=High), A-001 (Assumption, Open, owner="Priya Nair", severity=Medium), and I-001 (Issue, Mitigating, owner="Priya Nair", severity=Medium), when `raid list` is run, then all three rows appear (all non-Closed by default).

2. Given the same log, when `raid list --type Risk` is run, then only R-001 appears.

3. Given the same log, when `raid list --owner "Priya Nair"` is run, then A-001 and I-001 appear; R-001 does not.

4. Given the same log, when `raid list --owner "priya nair"` (all lower-case) is run, then A-001 and I-001 still appear (case-insensitive match).

5. Given the same log, when `raid list --status Mitigating` is run, then only I-001 appears.

6. Given the same log, when `raid list --severity High` is run, then only R-001 appears.

7. Given R-001 is later closed, when `raid list` is run (no filters), then R-001 does not appear.

8. Given an empty log, when `raid list` is run, then the command exits with code 0 and a message states there are no items.

## Notes

Owner filter is exact match, case-insensitive (OQ-007 resolved in epics.md). Closed items are excluded from the default view; `--status Closed` shows them.
