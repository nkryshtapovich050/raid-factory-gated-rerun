# SPEC-EPIC-2-05 — `raid add` — manual item entry without pending.json

**Story:** EPIC-2-05 · **Covers:** REQ-007 · **Components:** COMP-03, COMP-05
**Build order:** 15 of 25 · **Risk tier:** MEDIUM (Creates items by a second route, with its own required fields.) · **Depends on:** SPEC-EPIC-1-01, SPEC-EPIC-2-02

## Why

As a delivery manager, I want to add an item directly when it did not come from notes, so that the log is complete even for verbally raised items.

REQ-007 requires `raid add` with the same validation and owner enforcement as `raid review` (NEED-01).

## Capabilities

- `cli.py`: `raid add --type <type> --title "..." [--description "..."] [--owner "..."] [--severity <H/M/L>] [--due-date YYYY-MM-DD]`.
- `store.py`: item is created with `source_excerpt: "manually added"`, `raised_date: today`, `last_updated: today`, `status: Open`, and a `created` history entry. Field validation from `rules.py` applies (REQ-001).
- Owner enforcement: same as in review — if `--owner` is not given, the CLI prompts interactively. An empty answer repeats the prompt; if cancelled (empty Enter three times), the command exits 1 without writing.
- No duplicate check is run (EPIC-1-04 notes).
- The next available ID for the given type is assigned.

## Constraints

- `source_excerpt` is always `"manually added"` (ASS-06, REQ-007).
- Same field validation as review (REQ-007, REQ-001).
- Owner required (REQ-006).
- No duplicate check (EPIC-1-04, known limitation).

## Non-goals

- Duplicate warnings on `raid add`.
- Importing items in bulk.
- type-specific field prompts on add (use `raid update` after adding).

## Success signal

`raid add --type Risk --title "Key analyst on leave in November" --owner "Sean Murphy" --severity Medium` creates R-002 (if R-001 exists) with `source_excerpt: "manually added"` and status=Open.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_add_creates_next_id` | 1 | R-002 with the title, status=Open, raised_date=today. REQ-007. |
| `test_add_source_excerpt_is_manually_added` | 3 | `raid show R-002`: source_excerpt exactly "manually added". REQ-007. |
| `test_add_assigns_correct_type_id` | 4 | `--type Dependency`: D-001 (no Dependencies exist yet). REQ-004. |
| `test_add_without_owner_prompts` | 2 | No `--owner`: prompt shown; after "Lena Chen", item created with that owner. REQ-006. |
| `test_add_empty_owner_prompt_repeats` | 2 | Empty Enter: prompt repeats. REQ-006. |
| `test_add_no_type_refused` | — | Omitting `--type`: exit 1; log unchanged. REQ-007. |
| `test_add_no_duplicate_check` | — | Add with same title as existing item: accepted without duplicate warning. EPIC-1-04. |

**Test data:** A log with R-001 "Cloud security review may delay cutover"; today 2026-10-30.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- MEDIUM tier: show the owner the diff before committing.
