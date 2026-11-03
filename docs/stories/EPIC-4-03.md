# EPIC-4-03 — `raid summary` — output constraints: ≤50 lines, plain English, valid markdown

**Epic:** EPIC-4 Weekly Summary · **Covers:** REQ-013 (≤50 lines), REQ-014, NFR-009 · **Size:** S · **Build order:** 24 of 25
**Depends on:** EPIC-4-02

**Story:** As a client sponsor, I want the summary to always fit one page in plain English without jargon, so that I can read it on my phone and forward it without editing.

## Acceptance criteria

1. Given a log with 100 items, when `raid summary` is run, then `len(output.splitlines()) <= 50`.

2. Given the summary output for any log, when it is checked for bare type-prefix labels (e.g. "R-" or "D-" used as item-type labels rather than as part of an ID), then no such pattern is found; all item types are written as full words ("Risk", "Assumption", "Issue", "Dependency") and all statuses are written in full ("Open", "Mitigating", "Closed").

3. Given any log, when `raid summary` is run, then the output is valid markdown: section headers use `##`, list items use `-`, no broken markdown syntax.

4. Given a log with only 3 items, when `raid summary` is run, then the output is under 50 lines and all three items appear (no truncation when the log is small).

## Notes

The ≤50-line cap is absolute; when many items qualify for a section, show the highest-priority ones and add a "N more items in the log" line to stay within the limit. Severity (High first) determines priority within each section.
