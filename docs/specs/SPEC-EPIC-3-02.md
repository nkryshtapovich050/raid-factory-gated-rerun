# SPEC-EPIC-3-02 — Filter list by owner

**Story:** EPIC-3-02
**Covers:** REQ-009

## Why

Implement `raid list --owner <name>` so a project manager can see only their own items and complete a weekly update in under 5 minutes (REQ-009).

## Capabilities

- **`raid list --owner <name>`** (`src/raid/cli.py` — COMP-02): after COMP-06 `load()` and the existing status filter, applies a case-insensitive substring match: keeps items where `item["owner"].lower()` contains `name.strip().lower()`. Combines with `--all` (apply owner filter after loading all items including Closed).

## Constraints

- Substring match, case-insensitive — REQ-009
- Owner filter is applied in COMP-02 on the result of COMP-06 `load()`; COMP-06 interface is unchanged — architecture constraint (COMP-06 has no filter parameter)
- No-match result is an empty list with exit 0, not an error — REQ-009

## Non-goals

- Filtering `raid flag` by owner
- Exact-match-only mode

## Success signal

On a log with items owned by "Priya Nair", "Sean Murphy", and one unowned: `raid list --owner priya` shows only Priya's items; `raid list --owner NAIR` also shows them (case-insensitive); `raid list --owner lena` shows zero rows and exits 0.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_owner_filter_case_insensitive | `--owner PRIYA` matches "Priya Nair" | happy |
| T02 | test_owner_filter_substring | `--owner nair` matches "Priya Nair" | happy |
| T03 | test_owner_filter_no_match_empty_ok | `--owner lena` → 0 rows, exit 0 | edge |
| T04 | test_owner_filter_excludes_other_owners | Only Priya's items shown, not Sean's | happy |
| T05 | test_owner_filter_with_all_flag | `--owner priya --all` → includes Priya's closed items | edge |

**Test data:** Fixture `raid-log.json` with 3 items: R-001 (owner="Priya Nair", Open), R-002 (owner="Sean Murphy", Open), A-001 (owner="", Open), I-001 (owner="Priya Nair", Closed).

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` branch coverage ≥80% for new code
- [ ] No new network calls (grep clean)
- [ ] COMP-06 `load()` signature unchanged
