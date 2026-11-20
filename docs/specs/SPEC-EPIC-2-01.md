# SPEC-EPIC-2-01 — List and show items

**Story:** EPIC-2-01
**Covers:** REQ-013

## Why

Implement `raid list` and `raid show <id>` so that a project manager can view open items and inspect any item in full detail including its source excerpt and change history (REQ-013).

## Capabilities

- **COMP-02** (`src/raid/cli.py`) → `raid list [--all]`: calls COMP-06 `load()`; filters out items with `status == "Closed"` unless `--all` passed; prints a table with columns: ID, type, title, owner, severity, status. (Flag labels are added in SPEC-EPIC-3-01.)

- **COMP-02** → `raid show <id>`: calls COMP-06 `load()`; finds item by exact ID match; prints all fields including `source_excerpt`, `change_history`, `validation_method` (Assumption), `waiting_on` (Dependency). Exits non-zero with a message if ID not found.

## Constraints

- Closed items excluded by default to reduce noise — REQ-013
- Items are never deleted; `--all` always retrieves the full history — NFR-004
- Read-only operations; no writes — ADR-001

## Non-goals

- Flag display (`[UNOWNED]` etc.) — SPEC-EPIC-3-01
- Owner filter (`--owner`) — SPEC-EPIC-3-02
- Pagination (out of scope for v1)

## Success signal

With a log containing R-001 (Open), A-001 (Open), I-001 (Closed): `raid list` shows 2 rows; `raid list --all` shows 3 rows; `raid show R-001` output contains the `source_excerpt` value and `change_history` array; `raid show R-999` exits non-zero.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_list_excludes_closed_by_default | 2 Open + 1 Closed → `raid list` shows 2 | happy |
| T02 | test_list_all_includes_closed | Same log + `--all` → shows 3 | happy |
| T03 | test_list_empty_log_no_error | Empty log → exits 0, no items shown | edge |
| T04 | test_show_displays_all_fields | `raid show R-001` output contains source_excerpt, change_history | happy |
| T05 | test_show_unknown_id_exits_nonzero | `raid show R-999` → exits non-zero, error message | failure |

**Test data:** `tests/fixtures/log_mixed_status.json` (2 Open items + 1 Closed item with populated source_excerpt).

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` ≥80% for new COMP-02 list/show paths
- [ ] Output columns match spec (ID, type, title, owner, severity, status)
