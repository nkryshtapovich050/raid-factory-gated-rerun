# SPEC-EPIC-3-04 — `raid flag` — grouped output and no-flags message

**Story:** EPIC-3-04 · **Covers:** REQ-012 (complete command) · **Components:** COMP-07, COMP-03
**Build order:** 21 of 25 · **Risk tier:** LOW (Assembles three flag categories into one output format.) · **Depends on:** SPEC-EPIC-3-01, SPEC-EPIC-3-02, SPEC-EPIC-3-03

## Why

As a delivery manager, I want all flagged items grouped by category with a clear message when there are none, so that the output is easy to scan and act on.

REQ-012 requires the output to group findings by flag type (NEED-11). An item may appear in multiple groups.

## Capabilities

- `cli.py`: `raid flag` prints output in three labeled sections: "Unowned", "Overdue", "Stale (no update in 14+ days)". Each section lists flagged items by ID and title. An item that is both overdue and stale appears in both sections.
- When no item qualifies for any section, output is "No items require attention." and exit 0.
- `raid flag` never writes.

## Constraints

- Output format must include all three section labels even when a section is empty (for consistent parsing).
- Actually: an empty section is omitted to keep output concise. When ALL are empty, print the no-flags message.
- Items can appear in multiple sections (EPIC-3-04 story AC-3, AC-4).

## Non-goals

- Sorted output within sections.
- Any write operation.

## Success signal

A log with one stale item, one overdue item, and one unowned item produces output with three labeled sections. A log with no flagged items produces "No items require attention."

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_three_sections_all_present` | 1 | Log with stale + overdue + unowned: all three labels in output. REQ-012. |
| `test_no_flags_message` | 2 | No flagged items: "No items require attention."; exit 0. REQ-012. |
| `test_item_in_both_overdue_and_stale` | 3 | One item past due and last_updated 20 days ago: appears in both sections. REQ-012. |
| `test_item_in_both_overdue_and_unowned` | 4 | One item past due and owner="": appears in both sections. REQ-012. |
| `test_flag_does_not_write` | — | Log byte-identical after `raid flag`. ADR-001. |
| `test_empty_section_omitted` | — | Only unowned items: output shows only "Unowned" section; no empty "Overdue" or "Stale" labels. |

**Test data:** Logs with controlled combinations of stale, overdue, and unowned items; today fixed at 2026-10-29.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites REQ-012.
- LOW tier: proceed once tests are green, then commit.
