# SPEC-EPIC-5-02 — History immutability and log integrity

**Story:** EPIC-5-02 · **Covers:** REQ-019, NFR-005, NFR-010 · **Components:** COMP-05
**Build order:** 10 of 25 · **Risk tier:** HIGH (Extends the save guard; changes the shape of every stored item.) · **Depends on:** SPEC-EPIC-2-03

## Why

As a project manager, I want history entries to be append-only and item IDs to be unique and never reused, so that the audit trail is tamper-evident and items cannot be confused.

REQ-019 and NFR-005 require immutable history; NFR-010 requires unique IDs and monotonic item count (NEED-13, NEED-15).

## Capabilities

- `src/raid/store.py`: extend the save guard from SPEC-EPIC-5-01 to also verify that no existing history entry has been modified or removed. The guard checks the entire `history` list of each item in the on-disk file; if any entry is missing or changed in the new content, the save is refused.
- A creation history entry (`{field: "created", old_value: null, new_value: null, changed_at: <raised_date>}`) is appended by `add_item`.
- `update_item` and `close_item` append field-change entries. A refused change appends nothing.
- `last_updated` and `raised_date` are stored as explicit fields; they are also derivable from history but are stored for fast access (ADR-005).
- ID counter: per-type counters in the log header are incremented by `add_item` and never decremented; a closed item's number is not recycled.

## Constraints

- History is append-only; no editing interface exists (REQ-019, ADR-005).
- Item and history are written in the same atomic save (ADR-001, ADR-005, NFR-002).
- Item count is monotonically non-decreasing (NFR-010).
- IDs are unique; no ID appears more than once (NFR-010).

## Non-goals

- Tamper-proofing against direct file editing (known limitation).
- Showing history (SPEC-EPIC-2-02 already does this).

## Success signal

Accepting a proposal creates a `created` history entry; updating a field adds one entry; any command that does not change the log leaves existing history entries byte-identical.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_creation_entry_added` | 1 | After `add_item`: one history entry with field="created", old_value=null, new_value=null, and a valid ISO 8601 changed_at. REQ-019. |
| `test_update_appends_entry` | 1 | After `raid update R-001 --severity Medium`: history has two entries; second has field="severity", old="High", new="Medium". REQ-019. |
| `test_existing_entries_unchanged_after_commands` | 1 | After any read or write command, the first history entry is byte-identical. NFR-005. |
| `test_save_guard_refuses_altered_history` | 1 | Monkeypatched save with edited entry: refused; file unchanged. NFR-005. |
| `test_save_guard_refuses_removed_history_entry` | 1 | Save with one entry removed: refused. NFR-005. |
| `test_refused_update_adds_no_entry` | 4 | Invalid change: history length unchanged. REQ-019. |
| `test_ids_are_unique` | 2 | After 5 accepts across types: no duplicate ID. NFR-010. |
| `test_closed_id_not_recycled` | 3 | Close R-002, accept new Risk: gets R-003, not R-002. NFR-010. |
| `test_item_count_monotonic` | 5 | After review, update, close: item count non-decreasing. NFR-010. |

**Test data:** Logs built by tests; timestamps passed in.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ/NFR.
- `grep -r "history" src/` shows no update or delete path; only append and read.
- HIGH tier gate 1 and gate 2 apply.
