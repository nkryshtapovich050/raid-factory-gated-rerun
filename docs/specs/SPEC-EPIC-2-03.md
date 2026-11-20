# SPEC-EPIC-2-03 — Close items

**Story:** EPIC-2-03
**Covers:** REQ-010

## Why

Implement `raid close <id> --reason <text>` so that project managers can mark items resolved with a date and reason while preserving the full audit trail (REQ-010).

## Capabilities

- **COMP-02** (`src/raid/cli.py`) → `raid close <id> --reason <text>`: loads item; exits non-zero if already Closed or if ID unknown; sets `status="Closed"`, `closed_date=today` (ISO-8601), `close_reason=text`; calls COMP-06 `append_history(item, {field:"status", old_value:"Open", new_value:"Closed", changed_date:today})` and `save`.

## Constraints

- Item retained in log after close; never deleted — NFR-004 / ADR-001
- Atomic write — ADR-001 / NFR-002
- `--reason` is required; empty reason exits non-zero — REQ-010

## Non-goals

- Re-opening closed items (not in v1)
- Bulk close of multiple items in one command

## Success signal

After `raid close R-001 --reason "risk has passed"`: `raid show R-001` shows `status=Closed`, `closed_date=today`, `close_reason="risk has passed"`, and one new `change_history` entry. `raid list` excludes R-001; `raid list --all` includes it.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_close_sets_status_closed | Close open item → status=Closed | happy |
| T02 | test_close_records_date_and_reason | Close with reason → closed_date=today, close_reason stored | happy |
| T03 | test_close_appends_history | Close → change_history gains one entry | happy |
| T04 | test_close_item_retained_in_log | After close, item still in raid-log.json | edge |
| T05 | test_close_excluded_from_default_list | Closed item not in `raid list` output | happy |
| T06 | test_close_included_in_all_list | Closed item present in `raid list --all` | happy |
| T07 | test_close_unknown_id_exits_nonzero | Unknown ID → non-zero exit | failure |
| T08 | test_close_already_closed_exits_nonzero | Already-closed item → non-zero exit | failure |

**Test data:** `tests/fixtures/log_one_open_item.json`; `tests/fixtures/log_one_closed_item.json`.

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` ≥80% for new COMP-02 close path
- [ ] `raid list --all` shows Closed items (integration with SPEC-EPIC-2-01)
