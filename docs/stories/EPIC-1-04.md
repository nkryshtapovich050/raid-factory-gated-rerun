# EPIC-1-04 — Duplicate detection during review

**Epic:** EPIC-1 Extraction & Review · **Covers:** REQ-005 · **Size:** S · **Build order:** 12 of 25
**Depends on:** EPIC-1-01, EPIC-1-02

**Story:** As a delivery manager, I want to be warned when a proposal looks like an existing log item, so that the same risk is not recorded multiple times.

## Acceptance criteria

1. Given a log with R-001 "Cloud security review may delay cutover" (Risk), when `raid review` processes a proposal with title "Security review for new cloud tenant not yet started" (type=Risk, SequenceMatcher ratio ≥ 0.80), then R-001 is shown as a likely duplicate with its ID and title before the reviewer decides what to do.

2. Given the likely-duplicate warning, when the reviewer chooses "merge", then R-001's description is updated to the proposal's description, a history entry is appended to R-001 recording the merge, no new item is created, and `pending.json` is cleared.

3. Given the likely-duplicate warning, when the reviewer chooses "accept as new", then both R-001 and a new R-002 (the accepted proposal) are in the log.

4. Given the likely-duplicate warning, when the reviewer chooses "reject", then R-001 is unchanged and no new item is added.

5. Given a log with R-001 "Cloud security review may delay cutover" (Risk) and an incoming proposal with the same title but type=Issue, when `raid review` processes it, then no duplicate warning is shown (different type).

## Notes

Duplicate detection uses Python `difflib.SequenceMatcher` with ratio ≥ 0.80 and same type (OQ-001, resolved). This mirrors the real scenario: the 7 Oct sample notes mention the security review delay on two lines. The second mention would be deduplicated here if both were extracted.
