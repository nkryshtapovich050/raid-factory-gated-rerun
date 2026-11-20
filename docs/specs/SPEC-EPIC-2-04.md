# SPEC-EPIC-2-04 — Manually add an item

**Story:** EPIC-2-04
**Covers:** REQ-014

## Why

Implement `raid add` so that a delivery manager can capture items that arise outside a notes file without going through `pending.json` (REQ-014).

## Capabilities

- **COMP-02** (`src/raid/cli.py`) → `raid add --type <type> --title <title> [--owner <name>] [--severity <level>] [--due <date>] [--description <text>]`: validates required args (`--type`, `--title`); validates `--type` against enum; validates `--severity` if provided; calls COMP-06 `next_id(type)` and `save`.

- **COMP-06** (`src/raid/store.py`): stores item with `source_excerpt=""`, `status="Open"`, `created_date=today`, `last_updated_date=today`, `change_history=[]`, `client_action=false`. Type-specific fields (`validation_method`, `waiting_on`) stored as `""` by default; they can be set later via `raid update`.

## Constraints

- Same ID sequence as review-accepted items — REQ-004 / REQ-014
- Atomic write — ADR-001 / NFR-002
- `--type` and `--title` are required — REQ-014

## Non-goals

- Interactive prompts for type-specific fields (those are `raid review` behaviour; `raid add` is non-interactive)
- Duplicate detection (only in `raid review`)

## Success signal

`raid add --type Risk --title "Budget overrun" --owner "Sean" --severity High` creates R-NNN in `raid-log.json` with `source_excerpt=""`, `status="Open"`, `created_date=today`, ID continuing the sequence from any existing Risk IDs.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_add_stores_item_with_stable_id | Add Risk → R-NNN appears in log with correct fields | happy |
| T02 | test_add_optional_fields | Add with --due and --description → stored correctly | happy |
| T03 | test_add_id_continues_sequence | Existing R-003; add Risk → R-004 | edge |
| T04 | test_add_source_excerpt_empty | Added item has source_excerpt="" | edge |
| T05 | test_add_missing_title_exits_nonzero | Omit --title → non-zero exit, log unchanged | failure |
| T06 | test_add_invalid_type_exits_nonzero | --type=Bogus → non-zero exit, log unchanged | failure |
| T07 | test_add_invalid_severity_exits_nonzero | --severity=Critical → non-zero exit, log unchanged | failure |

**Test data:** `tests/fixtures/log_existing_risks.json` (R-001, R-002, R-003 already present).

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` ≥80% for new COMP-02 add path
- [ ] `raid show <new-id>` displays the item correctly
