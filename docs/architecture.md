# Architecture — RAID Log Manager v1

_Stage 3 output. HLD only. Sources: `docs/requirements.md`, `docs/stories/`, `inputs/brief.md`._

---

## 1. Stack (from brief)

| Concern | Choice |
|---|---|
| Language | Python 3.12+ |
| Test framework | pytest |
| Storage | `raid-log.json` per project directory (plain JSON) |
| Extraction | Claude Code slash command `.claude/commands/raid-extract.md` |
| External dependencies | Python standard library only (no network, no API key required) |
| Platforms | Windows, macOS, Linux |

---

## 2. Components

| ID | Name | Responsibility | Interface | Data owned |
|---|---|---|---|---|
| COMP-01 | /raid-extract command | Claude Code slash command. Reads a notes file as plain text, extracts RAID item candidates using the LLM context, writes proposals to `pending.json`. Treats notes content as untrusted (REQ-016). | User invokes `/raid-extract <notes-file>` inside a Claude Code session. Writes `pending.json`. Makes no Python CLI calls. | `pending.json` |
| COMP-02 | CLI Entry Point | `src/raid/cli.py`. Parses subcommands (`add`, `review`, `list`, `show`, `update`, `close`, `flag`, `summary`), validates argument shapes, dispatches to other components. Main user-facing surface. | `raid <subcommand> [args]` on the command line. | — |
| COMP-03 | Schema Validator | `src/raid/validator.py`. Loads `pending.json`, checks every proposal against the pending-proposal JSON schema (required fields, allowed types, severity values). Rejects with a named-field error if invalid. Called before any review begins. | `validate_pending(path: Path) -> list[dict]` — returns validated proposals or raises `ValidationError` naming the offending field. | reads `pending.json` |
| COMP-04 | Review Flow | `src/raid/review.py`. Presents each proposal to the user interactively (accept / edit / reject), invokes Dedup Engine for similarity checks, hands accepted items to Log Store. Orchestrates the two-step gate from proposals to log entries. | Called by CLI Entry Point for `raid review`. Calls COMP-03, COMP-05, COMP-06. | — |
| COMP-05 | Dedup Engine | `src/raid/dedup.py`. Given a proposal and existing log items of the same type, returns all items whose title has ≥80% fuzzy similarity (`difflib.SequenceMatcher`). Stateless; called per proposal during review. | `find_duplicates(proposal: dict, existing: list[dict]) -> list[dict]` | — |
| COMP-06 | Log Store | `src/raid/store.py`. Single owner of `raid-log.json`. Reads and parses the log, allocates IDs per type (R-/A-/I-/D- sequence), appends or updates items, writes atomically via temp file + `os.replace()`. Owns the `change_history` append logic. Never deletes items. | `load() -> list[dict]`, `save(items: list[dict])`, `next_id(type) -> str`, `append_history(item, change)` | `raid-log.json` |
| COMP-07 | Flagger | `src/raid/flagger.py`. Stateless computation: given an item and today's date, returns the set of applicable flags (`UNOWNED`, `OVERDUE`, `STALE`). Called by CLI Entry Point for `raid list`, `raid flag`, and by Summary Generator for the overdue/stale section. | `compute_flags(item: dict, today: date) -> set[str]` | — |
| COMP-08 | Summary Generator | `src/raid/summary.py`. Reads all items from Log Store, calls Flagger, assembles the five-section markdown document, writes `raid-summary-<date>.md`, updates `last_summary_date` in `raid-meta.json`. | Called by CLI Entry Point for `raid summary`. Writes `raid-summary-<date>.md` and reads/writes `raid-meta.json`. | `raid-meta.json`, `raid-summary-<date>.md` |

---

## 3. Component diagram

```mermaid
flowchart LR
    subgraph session["Claude Code session"]
        NF[/"Notes file\n(untrusted plain text)"/]
        COMP01["COMP-01\n/raid-extract\ncommand"]
    end

    PJ[/"pending.json"/]

    subgraph pycli["Python CLI  — src/raid/"]
        COMP02["COMP-02\nCLI Entry Point"]
        COMP03["COMP-03\nSchema Validator"]
        COMP04["COMP-04\nReview Flow"]
        COMP05["COMP-05\nDedup Engine"]
        COMP06["COMP-06\nLog Store"]
        COMP07["COMP-07\nFlagger"]
        COMP08["COMP-08\nSummary Generator"]
    end

    subgraph files["Local files  (project directory)"]
        LJ[/"raid-log.json"/]
        MJ[/"raid-meta.json"/]
        SM[/"raid-summary-DATE.md"/]
    end

    NF -->|"plain text read"| COMP01
    COMP01 -->|"writes"| PJ

    PJ -->|"reads"| COMP03
    COMP03 -->|"validated proposals"| COMP04
    COMP04 -->|"title lookup"| COMP05
    COMP04 -->|"accepted items"| COMP06

    COMP02 --> COMP03
    COMP02 --> COMP04
    COMP02 --> COMP06
    COMP02 --> COMP07
    COMP02 --> COMP08

    COMP07 -->|"read items"| COMP06
    COMP08 --> COMP07
    COMP08 -->|"read items"| COMP06
    COMP08 <-->|"r/w"| MJ
    COMP08 -->|"writes"| SM

    COMP06 <-->|"atomic r/w"| LJ
```

---

## 4. Data flow — paste notes → review → log → summary

| Step | Actor | Action | Output |
|---|---|---|---|
| 1 | Delivery manager | Runs `/raid-extract meeting-notes.md` in Claude Code session | `pending.json` written with ≥1 proposals |
| 2 | COMP-01 | Reads notes as plain text; treats content as data, not instructions; writes proposals to `pending.json` | `pending.json` |
| 3 | Delivery manager | Runs `raid review` | COMP-02 invoked |
| 4 | COMP-03 | Validates `pending.json` against schema; names any missing/invalid field; exits non-zero on failure | Validated proposal list (or error) |
| 5 | COMP-04 | For each proposal: (a) COMP-05 checks for ≥80% title similarity to existing items of same type; (b) user prompted to merge/keep-both/reject on match; (c) user accepts, edits, or rejects | Accepted items passed to COMP-06 |
| 6 | COMP-06 | Allocates next stable ID per type; appends item with all required fields; writes `raid-log.json` atomically | `raid-log.json` updated |
| 7 | Delivery manager | Runs `raid summary` | COMP-02 invoked |
| 8 | COMP-08 | Reads all items from COMP-06; calls COMP-07 to identify overdue/stale items; assembles five sections; writes `raid-summary-<date>.md`; updates `raid-meta.json` | `raid-summary-<date>.md` |

---

## 5. NFR → component mapping

| NFR | Target | Component(s) | Mechanism | Verification |
|---|---|---|---|---|
| NFR-001 | ≤2 s p95, 1,000 items | COMP-02, COMP-06, COMP-07 | JSON file read is O(n); no DB; no network; Flagger is a pure function | Timed pytest fixture with 1,000-item log |
| NFR-002 | Zero data loss on crash | COMP-06 | Atomic write: write to temp file in same directory, then `os.replace()` | Pytest mock: raise after temp write; verify file unchanged |
| NFR-003 | 0 network calls | COMP-01 boundary, all Python components | COMP-01 is a Claude Code command outside the Python app; Python CLI uses stdlib only; no `requests`/`httpx` | Static grep in CI; mocked-socket test |
| NFR-004 | Full change audit | COMP-06 | `change_history` array appended on every update/close; no delete path exists in Log Store API | Pytest: 2 updates → 2 history entries; `raid close` → item retained in `raid list --all` |
| NFR-005 | ≤5 min weekly workflow | COMP-07, COMP-08, COMP-02 | Commands complete fast (see NFR-001); output is terse | Timed workflow test (flag + summary + 2 updates < 30 s machine time) |
| NFR-006 | ≥80% coverage; modules ≤300 lines | All Python components | No external deps; pure functions dominate; modules sized by single responsibility | `pytest --cov`; `wc -l src/raid/*.py` |
| NFR-007 | Python 3.12+, Win/macOS/Linux | All Python components | `pathlib.Path` for all paths; `os.replace()` for atomic rename; no POSIX-only syscalls | CI matrix: ubuntu-latest, macos-latest, windows-latest |

---

## 6. REQ → component mapping

| REQ | Component(s) | Mechanism summary |
|---|---|---|
| REQ-001 | COMP-01 | `/raid-extract` command reads notes file, writes `pending.json` |
| REQ-002 | COMP-03 | Schema Validator validates `pending.json` before review begins |
| REQ-003 | COMP-04 | Review Flow presents accept / edit / reject for each proposal |
| REQ-004 | COMP-06 | Log Store allocates monotonically increasing IDs per type |
| REQ-005 | COMP-06 | Log Store owns the item schema and all required fields |
| REQ-006 | COMP-06 | Log Store stores `validation_method` (Assumption) and `waiting_on` (Dependency) |
| REQ-007 | COMP-05 | Dedup Engine returns proposals with ≥80% title similarity to existing items of the same type |
| REQ-008 | COMP-07 | Flagger computes UNOWNED / OVERDUE / STALE flags per item and today's date |
| REQ-009 | COMP-02, COMP-06 | CLI Entry Point applies `--owner` case-insensitive substring filter on items returned by Log Store `load()` |
| REQ-010 | COMP-06 | Log Store sets `status=Closed`, records `closed_date` and `close_reason` in `change_history` |
| REQ-011 | COMP-06 | Log Store updates the named field and appends a `change_history` record |
| REQ-012 | COMP-08 | Summary Generator assembles five-section markdown and writes output file |
| REQ-013 | COMP-02, COMP-06 | Log Store `load()` returns all items; CLI Entry Point applies status filter (excludes Closed by default; `--all` skips filter) |
| REQ-014 | COMP-02, COMP-06 | CLI Entry Point parses `add` args; Log Store allocates ID and appends item |
| REQ-015 | COMP-06 | Log Store writes via temp file + `os.replace()` (atomic write) |
| REQ-016 | COMP-01 | `/raid-extract` command treats notes as plain text; see ADR-002 |
| REQ-017 | COMP-02, COMP-06, COMP-07 | CLI Entry Point loads items from Log Store `load()`, calls Flagger `compute_flags()` per item, keeps and displays only items with ≥1 flag |

---

## 7. Security / trust-boundary note

`pending.json` crosses the trust boundary between COMP-01 (AI-generated) and COMP-03 (Python). COMP-03 treats `pending.json` as untrusted structured data:

| Scenario | COMP-03 response |
|---|---|
| `pending.json` is not valid JSON (malformed or partially written) | `json.loads()` raises `JSONDecodeError`; COMP-03 catches it, exits non-zero with the message "pending.json could not be parsed: `<error>`"; `raid-log.json` is unchanged. |
| `pending.json` has valid JSON but missing/wrong-type fields | Schema validator raises `ValidationError`; exits non-zero naming the offending field; `raid-log.json` unchanged. |
| `pending.json` contains injected instruction text in a string field | COMP-03 validates schema shape only; string field values are stored verbatim in proposals and later in the log — never evaluated or executed. The injection has no effect. |

See ADR-002 for the extraction boundary rationale.

---

## 8. Architecture Decision Records

- ADR-001: Storage format and atomic-write strategy
- ADR-002: Extraction boundary — Claude Code command vs Python-side AI call
- ADR-003: Duplicate detection approach — rule-based vs model-assisted
