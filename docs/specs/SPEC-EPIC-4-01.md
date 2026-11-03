# SPEC-EPIC-4-01 — `raid summary` — top risks by severity and new-this-week section

**Story:** EPIC-4-01 · **Covers:** REQ-013 (top risks, new items) · **Components:** COMP-08, COMP-03
**Build order:** 22 of 25 · **Risk tier:** MEDIUM (A new file is written to the project folder.) · **Depends on:** SPEC-EPIC-3-01, SPEC-EPIC-2-04

## Why

As a delivery manager, I want one command to generate a summary with top risks and items raised this week, so that Friday's update takes minutes instead of 45.

REQ-013 requires `raid summary` to produce markdown with five sections; this spec delivers two of them (NEED-06).

## Capabilities

- `src/raid/summary.py`: `render(items, today)` → markdown string. Pure function.
- Sections in order: `## Top Risks`, `## New This Week`, `## Overdue`, `## Unowned Items`, `## Needs a Decision`. This spec fills Top Risks and New This Week; the others print "None." until SPEC-EPIC-4-02.
- Top Risks: non-Closed Risk items sorted by severity (High, Medium, Low), then by raised_date oldest-first within each severity.
- New This Week: items with `raised_date >= today - 6 days` (last 7 days including today) and status not Closed.
- `cli.py`: `raid summary` writes `raid-summary-YYYY-MM-DD.md` in the project folder and prints the filename. Running it again on the same day replaces the file. The log is not modified.

## Constraints

- Five fixed section headers (REQ-013).
- "This week" = last 7 calendar days including today (ASS-02, EPIC-4-01 story).
- Top Risks = Risk type only, non-Closed (REQ-013).
- `raid summary` never modifies the log (ADR-001).
- No source excerpts in the summary.

## Non-goals

- Overdue, unowned, and needs-decision sections (SPEC-EPIC-4-02).
- ≤50 lines constraint (SPEC-EPIC-4-03).
- PDF output.

## Success signal

On 2026-10-14, a log with R-001 (High, raised 2026-10-07) and R-002 (Medium, raised 2026-10-07): "Top Risks" lists R-001 before R-002; both appear under "New This Week"; the log is unchanged.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_top_risks_high_before_medium` | 1 | R-001 (High) before R-002 (Medium) in Top Risks. REQ-013. |
| `test_assumption_not_in_top_risks` | 1 | A-001 (High Assumption) not in Top Risks. REQ-013. |
| `test_closed_risk_not_in_top_risks` | AC-1 | Closed R-003 (High) not in Top Risks. REQ-013. |
| `test_new_this_week_boundary` | 2 | raised_date=2026-10-07 listed on 2026-10-14 (7 days); 2026-10-06 not listed (8 days). REQ-013. |
| `test_new_this_week_includes_today` | — | raised_date=today: listed under New This Week. REQ-013. |
| `test_summary_writes_file` | 4 | `raid-summary-2026-10-14.md` written; log byte-identical. REQ-013. |
| `test_summary_replaces_same_day` | — | Second run same day: still one file with newer content. REQ-013. |
| `test_empty_sections_say_none` | 3 | No new items: "New This Week" section says "None." REQ-013. |

**Test data:** Logs built by tests; today fixed at 2026-10-14.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- MEDIUM tier: show the owner the diff before committing.
