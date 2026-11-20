# SPEC-EPIC-3-01 — Automatic flag display

**Story:** EPIC-3-01
**Covers:** REQ-008, REQ-017

## Why

Implement the Flagger and wire it into `raid list` and `raid flag` so that unowned, overdue, and stale items are visually marked without manual scanning (REQ-008, REQ-017).

## Capabilities

- **COMP-07** (`src/raid/flagger.py`): `compute_flags(item: dict, today: date) -> set[str]`. Returns the subset of `{"UNOWNED", "OVERDUE", "STALE"}` where:
  - `UNOWNED`: `item["owner"]` is `None` or `""`.
  - `OVERDUE`: `item["due_date"]` is not null, parses to a date < `today`, and `item["status"] != "Closed"`.
  - `STALE`: `item["last_updated_date"]` parses to a date more than 14 days before `today`, and `item["status"] != "Closed"`.

- **COMP-02** (`src/raid/cli.py`) → `raid list`: calls `compute_flags(item, today)` for each non-Closed item; appends flag labels `[UNOWNED]`, `[OVERDUE]`, `[STALE]` to the item's row.

- **COMP-02** → `raid flag`: calls COMP-06 `load()`; calls `compute_flags(item, today)` for each item; displays only items where the flag set is non-empty, with their flag labels.

## Constraints

- Closed items are never flagged regardless of field values — REQ-008
- An item can carry multiple flags simultaneously — REQ-008
- Flagger is a pure function; no side effects, no writes — NFR-006

## Non-goals

- Notifications or alerts (brief non-goal: no notifications)
- Owner filter (`--owner`) — SPEC-EPIC-3-02

## Success signal

`raid flag` on a 13-item log (3 flagged, 10 clean) lists exactly 3 items with their labels; `raid list` shows all 10 open items with flag labels on the 3 that need them; a Closed item with due_date=yesterday shows no `[OVERDUE]` flag.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_flagger_unowned | owner="" → {"UNOWNED"} | happy |
| T02 | test_flagger_overdue | due_date=yesterday, Open → {"OVERDUE"} | happy |
| T03 | test_flagger_stale | last_updated=15 days ago, Open → {"STALE"} | happy |
| T04 | test_flagger_multiple_flags | No owner + overdue + stale → all three flags | edge |
| T05 | test_flagger_closed_not_flagged | Closed item with due_date=yesterday → empty set | edge |
| T06 | test_flagger_no_flags_clean_item | Owner set, not overdue, updated yesterday → empty set | happy |
| T07 | test_flag_command_shows_only_flagged | 3 flagged + 10 clean → `raid flag` shows exactly 3 | happy |
| T08 | test_list_shows_flag_labels | Flagged item in `raid list` → label appears in row | happy |

**Test data:** `tests/fixtures/log_flag_scenarios.json` (items covering each flag condition and a Closed item with past due_date). Tests use a fixed `today` date injected via parameter.

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` ≥80% for COMP-07 and new COMP-02 flag paths
- [ ] Flagger has no imports that could make network calls
