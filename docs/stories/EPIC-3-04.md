# EPIC-3-04 — `raid flag` — grouped output and no-flags message

**Epic:** EPIC-3 Flags & Alerts · **Covers:** REQ-012 (complete command) · **Size:** S · **Build order:** 21 of 25
**Depends on:** EPIC-3-01, EPIC-3-02, EPIC-3-03

**Story:** As a delivery manager, I want all flagged items grouped by category and a clear message when there are none, so that the output is easy to scan and act on.

## Acceptance criteria

1. Given a log with items in all three flag states (stale: R-001, overdue: D-001, unowned: R-002), when `raid flag` is run, then the output has three labeled sections: "Unowned", "Overdue", and "Stale (no update in 14+ days)", each containing the appropriate item(s).

2. Given a log where no item qualifies for any flag category, when `raid flag` is run, then the output says "No items require attention" and the exit code is 0.

3. Given an item that is both overdue AND stale (e.g. past its due date AND last updated 20 days ago), when `raid flag` is run, then it appears in both the "Overdue" and "Stale" sections.

4. Given an item that is both overdue AND unowned, then it appears in both the "Overdue" and "Unowned" sections.

## Notes

Items can appear in multiple flag sections simultaneously. The exit code is 0 whether or not items are flagged — the purpose is informational, not a build-breaking error signal.
