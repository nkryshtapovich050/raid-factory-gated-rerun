# SPEC-EPIC-2-02 — Update item fields

**Story:** EPIC-2-02
**Covers:** REQ-011, NFR-004

## Why

Implement `raid update <id> <field>=<value>` so that project managers can keep items current and every change is recorded in `change_history` for the client PMO audit trail (REQ-011, NFR-004).

## Capabilities

- **COMP-02** (`src/raid/cli.py`) → `raid update <id> <field>=<value> [<field>=<value> ...]`: parses one or more `field=value` pairs; rejects Closed items (exits non-zero); for each pair, records `{field, old_value, new_value, changed_date=today}`; sets `last_updated_date=today`; calls COMP-06 `append_history` and `save`.

- **COMP-06** (`src/raid/store.py`) → `append_history(item: dict, change: dict)`: appends the change dict to `item["change_history"]` in memory. `save(items)` writes atomically.

## Constraints

- Atomic write on every save — ADR-001 / NFR-002
- Full change history preserved; no history entry may be deleted — NFR-004
- Closed items cannot be updated (OQ-07 resolved: block with non-zero exit) — NFR-004

## Non-goals

- Closing items (`raid close`) — SPEC-EPIC-2-03
- Updating `id`, `created_date`, `change_history` directly (these are system-managed fields)

## Success signal

After `raid update R-001 severity=Medium`: `raid show R-001` shows `severity=Medium`, `last_updated_date=today`, `change_history` has one entry with `{field:"severity", old_value:"High", new_value:"Medium", changed_date:today}`. A second update appends a second entry.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_update_field_stored | Update severity → new value persisted | happy |
| T02 | test_update_history_recorded | Update → change_history has one entry with correct fields | happy |
| T03 | test_update_second_update_appends_history | Two updates → change_history has two entries in order | happy |
| T04 | test_update_only_named_field_changes | Update severity → no other field changes | edge |
| T05 | test_update_last_updated_date_is_today | Update any field → last_updated_date = today | happy |
| T06 | test_update_unknown_id_exits_nonzero | Unknown ID → non-zero exit, log unchanged | failure |
| T07 | test_update_closed_item_exits_nonzero | Closed item → non-zero exit, log unchanged | failure |

**Test data:** `tests/fixtures/log_one_open_item.json` (R-001 severity=High, status=Open, change_history=[]); `tests/fixtures/log_one_closed_item.json`.

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` ≥80% for new COMP-02 update path and COMP-06 append_history
- [ ] No item ever loses a change_history entry (verified by T03)
