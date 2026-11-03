# ADR-005: Each item carries an append-only history list inside the log file

**Status:** Accepted (2026-10-30, with the approval of stage 3)
**Owner:** Project owner · **Date:** 2026-10-30
**Driven by:** REQ-019, NFR-005, NFR-010; NEED-13, NEED-15
**Review trigger:** the client's PMO asks for history entries that cannot be altered even by editing the file, or a later version records the author of each change.

## Context

Acme's PMO wants to know when each item was raised and every change after that (NEED-15). The `raid flag` command needs `last_updated` and `raised_date`; the summary needs `raised_date` for "new this week". History must be append-only (NFR-005) and must stay consistent with the item values even if a save is interrupted (NFR-002 via ADR-001).

## Alternatives considered

| # | Option | For | Against |
|---|--------|-----|---------|
| 1 | **Store each item's current field values and an append-only `history` list in the same JSON structure; one atomic save writes both** | Item state and history can never disagree after a crash — they are in the same atomic save (ADR-001). `raid show` reads one place. Simple schema | History can be guarded against the tool's own mistakes but not against direct file editing. File grows with every change |
| 2 | Event sourcing: store only history events; derive current state by replay | History is the source of truth — cannot drift from state | Every command replays all events. Much more code, much harder to read the file by eye. Overkill for hundreds of items |
| 3 | Keep history in a separate file beside the log | Log file stays smaller | Two files cannot be replaced in one rename step. A crash between them leaves a change with no history or history with no matching state (exactly the failure NEED-13 is about) |

## Decision

Option 1. Every change made through COMP-05 (Log store) appends exactly one history entry per changed field: `{ "field": "<name>", "old_value": "<before>", "new_value": "<after>", "changed_at": "<ISO 8601>" }`. Item acceptance appends a creation entry: `{ "field": "created", "old_value": null, "new_value": null, "changed_at": "<raised_date>" }`. The save guard from ADR-001 refuses any save in which an existing history entry is different or missing. `raised_date` and `last_updated` are also stored as explicit item fields (not derived from history), so read commands do not need to scan the full history to get common timestamps.

## Consequences

- Good: NFR-005 (history immutability) and NFR-010 (audit trail integrity) have one enforcement point — the save guard — that is easy to test.
- Good: `raised_date` and `last_updated` are fast to read without scanning history.
- Bad: the history is guarded only against the tool's own writes. A person with a text editor can rewrite it; the tool cannot detect this and the PMO should be informed.
- Bad: a refused update (e.g., invalid field value) must fail before any history entry is appended, so validation must run first.
- Bad: no author field in v1 — history entries record what changed and when but not who made the change (no user-name feature in v1 requirements). A future version that adds authorship needs a new ADR.

## Agent-readable summary

Never modify or remove an existing history entry. Every state change to an item goes through the log store and appends exactly one entry per changed field in the same atomic save. `raised_date` and `last_updated` are stored as explicit item fields; do not derive them from history at read time.
