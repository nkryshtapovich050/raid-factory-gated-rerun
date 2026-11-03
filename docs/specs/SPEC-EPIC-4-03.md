# SPEC-EPIC-4-03 — `raid summary` — output constraints: ≤50 lines, plain English, valid markdown

**Story:** EPIC-4-03 · **Covers:** REQ-013 (≤50 lines), REQ-014, NFR-009 · **Components:** COMP-08
**Build order:** 24 of 25 · **Risk tier:** MEDIUM (The line-count cap is the hardest logic; plain-English check is manual.) · **Depends on:** SPEC-EPIC-4-02

## Why

As a client sponsor, I want the summary to always fit one page and use plain English, so that I can read it on my phone and forward it without editing.

REQ-013 (≤50 lines), REQ-014 (plain English, no unexplained acronyms), NFR-009 (NEED-14).

## Capabilities

- `summary.py`: after rendering all sections, count output lines. While `len(lines) > 50`, drop the lowest-ranked shown item across all sections (lowest severity, then newest raised_date; between equals, from the section currently showing the most items) and append "N more items in the log" to that section. Ranking within sections: severity (High, Medium, Low), then oldest raised_date first.
- Each section shows at most 5 items before any line-count trimming; "N more items in the log" is appended when items are left out for either the cap or the line limit.
- Item type names and status values are written in full ("Risk", "Open") — no bare abbreviations like "R-" or "H" as labels.
- `cli.py`: the summary is written to stdout and to the `.md` file.

## Constraints

- 50 lines is a hard limit (REQ-013, NFR-009).
- No unexplained acronyms; full type names and status values in output (REQ-014).
- Plain-English compliance is verified by Stage 6 manual read-through (REQ-014 note from Stage 1 review m-02).

## Non-goals

- Shortening titles.
- A configurable line limit.
- Automated plain-English checking.

## Success signal

A summary rendered from a 100-item log is ≤50 lines; a 3-item log shows all items with no "more items" line.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_output_leq_50_lines_large_log` | 1 | 100-item log: `len(output.splitlines()) <= 50`. NFR-009. |
| `test_no_truncation_small_log` | 4 | 3-item log: all items shown; no "more items" line; ≤50 lines. NFR-009. |
| `test_more_line_counts_exact` | — | For each section that left out items, "N more items" where N = qualifying − shown. REQ-013. |
| `test_full_type_names_in_output` | 2 | Output: "Risk" not "R-", "High" not "H", "Open" not "O". REQ-014. |
| `test_valid_markdown_structure` | 3 | `##` section headers present; list items use `-`; no broken markdown. REQ-013. |
| `test_dropped_items_are_lowest_ranked` | — | No shown item ranks lower than an omitted item in the same section. REQ-013. |
| `MANUAL-plain-english-read` | — | At the Stage 6 demo, the delivery manager reads the generated summary and confirms plain English. REQ-014. |

**Test data:** `tests/helpers.py`: `make_log(n)` that creates n open Risk items with varied severity, raised_date, and due_date; today fixed at 2026-10-30.

## Definition of done

- Automated tests pass; the MANUAL check is recorded at Stage 6.
- Every automated test cites its REQ/NFR.
- MEDIUM tier: show the owner the diff before committing.
