# SPEC-EPIC-4-02 — `raid summary` — overdue, unowned, and needs-decision sections

**Story:** EPIC-4-02 · **Covers:** REQ-013 (remaining sections) · **Components:** COMP-08
**Build order:** 23 of 25 · **Risk tier:** LOW (Additional sections in the pure render function; no new writes.) · **Depends on:** SPEC-EPIC-4-01, SPEC-EPIC-3-04

## Why

As a client sponsor, I want the summary to show overdue items, unowned items, and things that need a decision, so that I know what needs action without reading the full log.

REQ-013 requires all five sections; this spec adds the three remaining ones (NEED-14, OQ-003 resolved).

## Capabilities

- `summary.py`: extend `render()` to fill the three remaining sections.
- Overdue: items where `flagger.flags()` returns "overdue" for that item.
- Unowned Items: items where `flagger.flags()` returns "unowned".
- Needs a Decision: items with status Open or Mitigating that have at least one active flag (unowned, overdue, or stale) — the resolved definition of OQ-003.
- Each item line shows ID, title, and severity in plain text (no acronyms: "High" not "H").
- Empty sections print "None."

## Constraints

- "Needs a Decision" = flagged items with Open/Mitigating status (OQ-003, epics.md).
- Closed items appear in none of these sections.
- Reuses `flagger.flags()` rather than duplicating the overdue rule (REQ-013, NFR).

## Non-goals

- Owner and ≤50 lines constraint (SPEC-EPIC-4-03).

## Success signal

Given D-001 (Open, overdue), R-002 (Open, unowned), and R-001 (Open, stale): overdue section shows D-001; unowned shows R-002; needs-decision shows D-001, R-002, and R-001. Given I-001 (Closed, overdue): it does not appear in any section.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_overdue_in_summary` | 1 | D-001 overdue: appears in "Overdue" section. REQ-013. |
| `test_unowned_in_summary` | 2 | R-002 unowned: appears in "Unowned Items" section. REQ-013. |
| `test_needs_decision_is_flagged_open` | 3 | R-001 (Open, stale): appears in "Needs a Decision". REQ-013. |
| `test_closed_not_in_any_section` | 4 | I-001 (Closed, overdue): not in Overdue, not in Needs a Decision. REQ-013. |
| `test_needs_decision_excludes_closed` | 4 | Closed flagged item: not in Needs a Decision. REQ-013. |
| `test_empty_sections_say_none` | 5 | No overdue or unowned items: both sections say "None." REQ-013. |

**Test data:** Logs built by tests; today fixed at 2026-10-29.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-013.
- LOW tier: proceed once tests are green, then commit.
