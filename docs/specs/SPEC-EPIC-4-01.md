# SPEC-EPIC-4-01 — Generate weekly RAID summary

**Story:** EPIC-4-01
**Covers:** REQ-012, NFR-005

## Why

Implement `raid summary` so the delivery manager can generate a client-ready markdown report covering all five stakeholder-required sections in one command, replacing a 45-minute manual process (REQ-012, NFR-005).

## Capabilities

- **Summary Generator** (`src/raid/summary.py` — COMP-08):
  - Loads items from COMP-06 `load()`.
  - Loads `raid-meta.json` from the working directory (returns `{}` if absent; treats `last_summary_date` as null if missing).
  - Calls COMP-07 `compute_flags(item, today)` per item for sections 3 and 4.
  - Assembles five prose sections:
    1. **Top risks** — open Risk items sorted High > Medium > Low.
    2. **New this week** — items with `created_date` after `last_summary_date` (all items if `last_summary_date` is null).
    3. **Overdue and stale** — items flagged OVERDUE or STALE.
    4. **Blocked dependencies** — open Dependency items with non-empty `waiting_on`.
    5. **Client action required** — items with `client_action=true`.
  - Prose uses item titles and owners; item IDs (e.g. R-001) must not appear in prose paragraphs.
  - Appends a compact reference table (ID | Title | Status) at the end.
  - Total narrative word count ≤500.
  - By default writes `raid-summary-<YYYY-MM-DD>.md` in the working directory. With `--stdout` writes to stdout instead.
  - Updates `last_summary_date` to today in `raid-meta.json` using atomic write.

## Constraints

- Output file and `raid-meta.json` written atomically — ADR-001
- No network calls — NFR-003
- Item IDs absent from prose sections — REQ-012
- Prose word count ≤500 — REQ-012

## Non-goals

- PDF output (ASM-04)
- Email delivery
- Filtering the summary by owner or project

## Success signal

`raid summary` on a fixture log with ≥1 item in each category: output file contains all 5 labelled sections; word count of prose ≤500; "R-001" string absent from prose; `raid-meta.json` has `last_summary_date`=today; a second run lists the section-2 "new" items using the updated cutoff.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_summary_has_five_sections | Full fixture log → all 5 section headings present | happy |
| T02 | test_summary_word_count_under_500 | 20-item log → prose ≤500 words | edge |
| T03 | test_summary_no_ids_in_prose | R-001 absent from prose paragraphs | edge |
| T04 | test_summary_new_items_since_cutoff | last_summary_date=2026-11-10; item from 2026-11-12 in section 2, item from 2026-11-08 not | happy |
| T05 | test_summary_client_action_section | Item with client_action=true appears in section 5 | happy |
| T06 | test_summary_updates_meta_date | After run, raid-meta.json has today as last_summary_date | happy |
| T07 | test_summary_stdout_flag | `--stdout` → markdown written to stdout, no file created | edge |
| T08 | test_summary_command_time_under_30s | 50-item fixture → four workflow commands complete in ≤30 s total | happy |

**Test data:** Fixture `raid-log.json` with one item per category: a High Risk, an Assumption added this week, an Overdue Issue, a Dependency with `waiting_on` set, and an item with `client_action=true`. `raid-meta.json` with `last_summary_date="2026-11-10"`.

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` branch coverage ≥80% for new code
- [ ] No new network calls (grep clean)
- [ ] Generated file readable in a markdown viewer; no raw IDs in prose
