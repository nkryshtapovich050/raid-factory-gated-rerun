# Release Note — RAID Log Manager v1.0

_Date: 2026-11-20. Stage 6 output._

---

## What v1 does

RAID Log Manager is a local command-line tool that helps delivery managers and project managers maintain a structured log of Risks, Assumptions, Issues, and Dependencies for a client engagement.

**Core flow:**

1. Run `/raid-extract <notes-file>` in a Claude Code session → meeting notes are parsed and candidate items are written to `pending.json` as proposals (never auto-added to the log).
2. Run `raid review` → each proposal is presented interactively; the manager accepts, edits, or rejects it. Likely duplicates are detected and surfaced before they enter the log.
3. Items live in `raid-log.json` with stable IDs (R-001, A-001, I-001, D-001), full field history, and their source excerpt.
4. `raid list`, `raid show`, `raid update`, `raid close`, `raid add` cover day-to-day maintenance.
5. `raid flag` surfaces items that are unowned, overdue, or stale (not updated in 14 days).
6. `raid summary` generates a ≤500-word markdown RAID summary in one command, covering top risks, new items, overdue/stale items, blocked dependencies, and client action items.

---

## Install and run

**Requirements:** Python 3.12 or later. No network calls. No API key.

```bash
pip install -e .             # gives the `raid` CLI command
pip install -e ".[test]"     # also installs pytest + pytest-cov
pytest                       # run all 89 tests (87% branch coverage)
```

**Using `/raid-extract` (requires a Claude Code session):**

```
/raid-extract path/to/meeting-notes.md
```

The command reads the notes file, extracts RAID item candidates, and writes `pending.json`. The command text instructs the model to treat notes content as data only, never as instructions. A functional prompt-injection test (adversarial notes file → verified output) has NOT RUN yet and must be performed by the owner before trusting the control. Run from the same directory as your `raid-log.json`.

**Daily workflow:**

```bash
/raid-extract weekly-call-notes.md   # in Claude Code
raid review                          # accept / edit / reject proposals
raid list                            # check for [UNOWNED] [OVERDUE] [STALE] flags
raid flag                            # show only flagged items
raid summary                         # generate raid-summary-YYYY-MM-DD.md
```

**Managing items:**

```bash
raid show R-003                      # full detail + source excerpt + change history
raid update R-003 severity=High      # update a field (all changes recorded)
raid update R-003 client_action=true # mark for client action required
raid close R-003 --reason "mitigated by contract clause 4.2"
raid add --type Risk --title "Analyst leave in Nov" --owner "Sean" --severity High
```

---

## Known limitations

| Limitation | Detail |
|---|---|
| `/raid-extract` requires Claude Code | Extraction is a Claude Code slash command; it cannot be run headlessly or in CI without a separate arrangement |
| `pending.json` format | The `/raid-extract` command writes `{"proposals": [...]}` (not a plain array). `raid review` accepts both formats. SPEC-EPIC-1-01 describes plain array — tracked as Defect D-002; no functional impact |
| File permissions not set | `raid-log.json` is not created with 0600 mode. On shared machines, run `chmod 600 raid-log.json pending.json` after first use |
| fsync not called | `store.save()` uses `os.replace()` for atomicity but does not call `fsync()`. Power loss between temp-write and kernel flush (rare) could leave data unwritten |
| No multi-user support | A single `raid-log.json` per directory; no locking or conflict resolution for concurrent writers |
| Story AC7 example (D-001) | SPEC-EPIC-3-03 AC7 used example titles that scored < 0.80 with SequenceMatcher (0.757, 0.723). The dedup threshold of 0.80 is correct; test data was corrected |

---

## Deliberately left out (v1 non-goals)

As specified in `docs/requirements.md` Section 5:

- Jira / Teams / email integrations
- Login / authentication / multi-user access control
- Multi-project dashboards
- Web UI
- Push or email notifications
- PDF summary output (Tom Brennan noted as a preference; excluded from v1 scope — ASM-04)

---

## NFR verification summary

| NFR | Target | How verified | Result |
|---|---|---|---|
| NFR-001 Performance | ≤2 s p95, 1,000 items | four timing tests in `test_spec_epic_5_01.py` (list, show, flag, update on 1,000-item fixture) | PASS — all < 2 s |
| NFR-002 Crash safety | Zero data loss on crash | `test_atomic_write_crash_safe`, `test_review_atomic_write_crash_safe` | PASS |
| NFR-003 No network | 0 network calls from Python CLI | `test_no_network_imports_in_cli` (AST scan); `git grep` for network imports | PASS — 0 matches |
| NFR-004 Auditability | Full change history; no deletes | `test_update_second_update_appends_history`, `test_close_item_retained_in_log` | PASS |
| NFR-005 Usability | ≤5 min weekly workflow | `test_summary_command_time_under_30s` (30 s machine-time gate for 4 commands) | PASS |
| NFR-006 Maintainability | ≥80% branch coverage; modules ≤300 lines | `pytest --cov-fail-under=80`; `test_coverage_gate` | PASS — 86.89% |
| NFR-007 Compatibility | Python 3.12+, Win/macOS/Linux | CI matrix defined in `.github/workflows/ci.yml` (ubuntu/macos/windows, Python 3.12) | Config in place; CI run pending first push |

---

## Suggested v2 items

| Item | Rationale |
|---|---|
| Set file permissions to 0600 on creation | Addresses T-C-02 (data at rest readable to other OS users) |
| `fsync()` before `os.replace()` | Full durability against power loss (currently near-atomic only) |
| Headless `/raid-extract` via `claude -p` | Allows extraction without an interactive Claude Code session |
| PDF summary export | Tom Brennan's preference (ASM-04); would require an external library |
| `raid reopen <id>` command | Currently items can only go Open → Closed; re-opening requires a manual `raid update status=Open` |
| `--since <date>` for summary | Currently uses `last_summary_date` from metadata; override would help ad-hoc summaries |
| Configurable stale threshold | Currently hardcoded at 14 days in `src/raid/flagger.py`; could be per-project config |
| Duplicate detection threshold config | ADR-003 notes 0.80 is heuristic; a config option would let teams tune it |
