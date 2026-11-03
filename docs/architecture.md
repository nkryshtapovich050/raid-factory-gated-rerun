# RAID Log Manager — Architecture (Stage 3, high-level design)

**Status:** DRAFT (awaiting review) · **Date:** 2026-10-30
**Upstream:** `docs/requirements.md` (23 REQs, 10 NFRs, approved 2026-10-29), `docs/epics.md`, `docs/stories/`
**Decisions:** `docs/adr/ADR-001` to `ADR-005`, all Accepted 2026-10-30.

---

## 1. Shape

One person runs a command-line tool in a project folder on their local machine. There is no server, no database, and no network. The only AI step — extraction — happens outside the Python tool, in the user's own Claude Code session; its output is treated as untrusted input until a schema check and a human accept have both passed (ADR-002).

A **project folder** is the directory commands are run from. It holds:

| File | Written by | Purpose |
|------|-----------|---------|
| `pending.json` | COMP-01; cleared by COMP-04 | Proposals awaiting a decision |
| `raid-log.json` | COMP-05 only | Items, their field values, and change history |
| `raid-summary-YYYY-MM-DD.md` | CLI (COMP-03) | The weekly summary output |

---

## 2. Components

| ID | Component | Responsibility | Interface | Data owned |
|----|-----------|---------------|-----------|-----------|
| COMP-01 | `/raid-extract` command | Read one notes file as data and propose RAID items. Lives in `.claude/commands/raid-extract.md`, outside the Python app. | In: path to notes file. Out: `pending.json` matching the pending contract | None. Never reads or writes the log |
| COMP-02 | Pending contract and validator | Define what a valid `pending.json` is (`pending.schema.json`) and reject any file that does not match, naming the offending proposal and field | `validate(path)` → proposals, or an error list | `pending.schema.json` (ADR-004) |
| COMP-03 | CLI | Parse commands, call the other components, print results and messages, set exit codes. The only component that talks to the terminal or reads the clock | `raid review\|add\|list\|show\|update\|close\|flag\|summary` | None |
| COMP-04 | Review flow | Show each proposal with its excerpt and any likely duplicates; take edit / accept / reject / merge; enforce owner before acceptance; remove decided proposals from `pending.json` | Driven by CLI; calls COMP-02, COMP-05, COMP-06 | Clears decided proposals from `pending.json` |
| COMP-05 | Log store and item rules | The only writer of `raid-log.json`. Atomic save (ADR-001). ID allocation; source_excerpt immutable; status transition enforcement; append-only history (ADR-005); save guard; malformed log detection on load; file mode 0600 on POSIX (REQ-022) | `load()`, `add_item()`, `update_item()`, `close_item()`, `get(id)`, `all()` | `raid-log.json` |
| COMP-06 | Duplicate finder | Given a proposal and the log's items, return IDs of likely duplicates by the similarity rule (ADR-003). Pure function, no I/O | `find(proposal, items)` → list of item IDs | None |
| COMP-07 | Flagger | Given items and today's date, return items grouped as unowned, overdue, and stale. Pure function | `flags(items, today)` → {unowned, overdue, stale} | None |
| COMP-08 | Summary generator | Given items and today's date, produce the summary markdown: five sections (top risks, new this week, overdue, unowned, needs-decision), ≤50 lines. Pure function; reuses COMP-07's flag logic | `render(items, today)` → markdown string | None (CLI writes the file) |

**Design rules that hold everywhere:**
- Only COMP-05 writes `raid-log.json`; every write goes through one save routine (ADR-001).
- COMP-06, COMP-07, and COMP-08 are pure functions: no file I/O, no real clock, fully testable with fixtures.
- "Today" is read by CLI (COMP-03) and passed down as a parameter, so tests fix the date.
- Text from notes or proposals is only ever stored and displayed; no component interprets it as an instruction.

---

## 3. Diagram

```mermaid
flowchart LR
    notes[Notes file<br/>untrusted text] --> EX
    subgraph CC[User's Claude Code session]
        EX[COMP-01<br/>/raid-extract]
    end
    EX -->|writes| PJ[(pending.json)]
    subgraph PY[Python CLI · no network · no API key]
        CLI[COMP-03 CLI]
        VAL[COMP-02 Validator<br/>+ pending.schema.json]
        REV[COMP-04 Review flow]
        DUP[COMP-06 Duplicate finder]
        STORE[COMP-05 Log store<br/>and item rules]
        FLAG[COMP-07 Flagger]
        SUM[COMP-08 Summary generator]
        CLI --> REV
        REV --> VAL
        REV --> DUP
        REV --> STORE
        CLI --> STORE
        CLI --> FLAG
        CLI --> SUM
        SUM --> FLAG
    end
    PJ -->|read, then cleared| REV
    STORE <-->|atomic save, mode 0600| LOG[(raid-log.json)]
    CLI -->|writes| MD[raid-summary-DATE.md]
    user((Delivery manager)) -->|decides every proposal| CLI
    MD --> sponsor((Client sponsor))
```

---

## 4. Data flow: paste notes → review → log → summary

1. The manager saves call notes as a file and runs `/raid-extract <notes file>` in Claude Code. COMP-01 reads the file as untrusted data and writes a complete `pending.json`: one proposal per candidate item, with type, title, description, owner, severity, due_date (optional), and source_excerpt.
2. The manager runs `raid review`. COMP-02 validates the whole file against `pending.schema.json`. Any failure stops here with a message naming the bad field; nothing is shown and the log is untouched.
3. For each proposal, COMP-04 shows it with its excerpt and any likely duplicates from COMP-06. The manager may edit fields; an edit that produces an invalid value is refused and the proposal is re-shown.
4. On **accept**: the manager must supply an owner if the field is empty (REQ-006). COMP-05 allocates the next ID for the type, stores the item with `raised_date: today` and `source_excerpt` locked, appends a `created` history entry, and saves atomically. On **merge**: COMP-05 updates the existing item's description to the proposal's description and appends a history entry. On **reject**: nothing is written to the log.
5. After each decision, COMP-04 removes that proposal from `pending.json` (atomic write). An interrupted review resumes with only the undecided proposals.
6. Day-to-day, `raid list`, `show`, `update`, `close`, `flag`, and `add` operate via COMP-05. Every field change via `raid update` or `raid close` appends one history entry per changed field. A Closed item cannot be updated. `source_excerpt` cannot be changed after acceptance.
7. `raid summary` loads the log; COMP-08 renders at most 50 lines of markdown; CLI writes `raid-summary-YYYY-MM-DD.md`. The log is not modified.

---

## 5. Data shape (HLD)

**Log file structure:**
```
{
  "schema_version": "1",
  "counters": {"R": 2, "A": 1, "I": 1, "D": 1},
  "items": [ ... ]
}
```
The per-type counter ensures IDs are never reused after closure (REQ-004).

**Item fields:** `id`, `type`, `title`, `description`, `owner`, `severity` (High/Medium/Low), `status` (Open/Mitigating/Closed), `due_date` (optional), `source_excerpt` (immutable), `raised_date`, `last_updated`, `closed_date` (optional), `close_reason` (optional), `validation_method` (Assumptions only, optional), `blocking_party` (Dependencies only, optional), `history` (append-only list).

**History entry:** `{ "field": "status", "old_value": "Open", "new_value": "Mitigating", "changed_at": "2026-10-30T09:15:00" }`. A creation event uses `field: "created"`, `old_value: null`, `new_value: null`. Entries are immutable once written (ADR-005).

---

## 6. Requirements → components

| Component | Requirements covered |
|-----------|---------------------|
| COMP-01 `/raid-extract` | REQ-018 |
| COMP-02 Validator | REQ-002 |
| COMP-03 CLI | REQ-003 (dispatch), REQ-007 (add), REQ-008 (list), REQ-009 (show), REQ-016 (no delete command) |
| COMP-04 Review flow | REQ-003 (review loop), REQ-005 (duplicate warning), REQ-006 (owner enforcement), REQ-017 (excerpt locked on accept) |
| COMP-05 Log store | REQ-001 (data model), REQ-004 (IDs), REQ-010 (update + history), REQ-011 (close), REQ-015 (atomic write), REQ-016 (no delete), REQ-017 (excerpt immutable), REQ-019 (history entries), REQ-020 (validation_method), REQ-021 (blocking_party), REQ-022 (file mode), REQ-023 (malformed log) |
| COMP-06 Duplicate finder | REQ-005 |
| COMP-07 Flagger | REQ-012 |
| COMP-08 Summary generator | REQ-013, REQ-014 |

---

## 7. NFRs → components

| NFR | Component(s) | Mechanism | Verification |
|-----|-------------|-----------|--------------|
| NFR-001 Performance <2 s at 500 items | COMP-03, COMP-05 | Whole-file load-and-rewrite on each command; acceptable at hundreds of items; no caching or indexing in v1 | pytest timed test with 500-item fixture (EPIC-5-05) |
| NFR-002 Crash-safe writes | COMP-05 | Write to temp file, flush, rename (ADR-001) | pytest with monkeypatched rename (EPIC-5-01) |
| NFR-003 No network, no API key | COMP-02–COMP-08 | Standard library + `jsonschema` only (ADR-004); no import opens a socket | Test suite with sockets blocked; import grep over `src/` (EPIC-5-03) |
| NFR-004 File mode 0600 | COMP-05 | Mode is set on the temp file before rename; each write enforces it | pytest checks `stat().st_mode` on POSIX (EPIC-5-04) |
| NFR-005 Auditability: history present and immutable | COMP-04 (creation), COMP-05 (updates) | Creation history entry on accept; field-change entry on each `update`/`close`; save guard refuses any save that modifies or removes an existing entry | pytest compares history before and after every command (EPIC-5-02) |
| NFR-006 Usability <5 min/week | COMP-03, COMP-07 | Single commands for list-by-owner and update | Timed walkthrough at Stage 6 |
| NFR-007 Coverage ≥80% | All Python components | Pure-function design maximises testability without file fixtures | `pytest --cov=src` (EPIC-5-05) |
| NFR-008 Python 3.12 + 3.13 | All Python components | No syntax or library feature newer than 3.12 | Test run on both versions (EPIC-5-05) |
| NFR-009 Summary ≤50 lines | COMP-08 | Generator counts output lines; truncates sections with "N more items in the log" | pytest with 100-item fixture (EPIC-4-03) |
| NFR-010 ID uniqueness, monotonic count | COMP-05 | Per-type counter in log file header; save guard checks no ID was removed | pytest asserts unique IDs and non-decreasing count (EPIC-5-02) |

---

## 8. What happens when things go wrong

| Situation | Behaviour |
|-----------|-----------|
| `pending.json` is not valid JSON or partially written | COMP-02 reports a parse error; nothing shown; log untouched |
| A proposal has a missing or invalid field | Whole file rejected; message names the proposal index and field |
| Notes file contains embedded instructions | Text is stored as `source_excerpt` and shown to the manager; nothing executes it |
| Process dies during a log save | Log is either the previous or new complete file; leftover temp file is harmless and overwritten on the next save |
| Review is interrupted | Accepted items are in the log; undecided proposals remain in `pending.json` |
| `raid-log.json` is manually edited into an invalid state | COMP-05 detects on load; every command stops with a message naming the bad item and field; file not overwritten |

---

## 9. Stack

From the brief: command-line tool, Python 3.12 or later, pytest, one JSON file per project, extraction as a Claude Code command. Built and tested on Python 3.12 and Python 3.13 (NFR-008). CLI via `argparse` (stdlib). One third-party runtime dependency: `jsonschema` for validating `pending.json` (ADR-004). Code in `src/raid/`, tests in `tests/`.

---

## 10. Known limitations of v1

| # | Limitation | Why |
|---|-----------|-----|
| L-1 | Rejected proposals are not recorded; there is no trace of what extraction suggested and the manager turned down | Proposals are cleared from `pending.json` after a decision |
| L-2 | Single user. Two simultaneous writers means the last save wins silently | v1 is single-user (ASS-03); multi-user needs file locking and a new ADR-001 successor |
| L-3 | Reworded duplicates ("supplier delay" vs "vendor running late") are not detected | Rule-based similarity is character-level; it does not understand semantics (ADR-003) |
| L-4 | Extraction quality and prompt-injection resistance are verified by hand run only, not by pytest | The Python CLI never runs the slash command (ADR-002) |
| L-5 | File mode 0600 test is skipped on Windows | `os.chmod` behaviour differs; NFR-004 is POSIX-only (EPIC-5-04) |
