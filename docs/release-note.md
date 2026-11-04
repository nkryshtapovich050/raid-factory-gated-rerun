# Release note — RAID Log Manager 0.1.0, full build (`learn/full-rerun`)

**Status:** Demo build, not for distribution (owner decision R-04, 2026-11-04). Release condition (dependency scan) not met. · **Date:** 2026-11-03 · **Commit:** e3eeae9 (Stage 5 approved)
**Tested on:** Python 3.14 on Windows, 552 passed, 2 skipped. **Not run on Python 3.12 (the declared minimum) this session.**
**Upstream:** `docs/specs/` (all 25), `docs/task-dag.md`, `docs/reviews/stage-5-review.md`, `docs/threat-review.md`

This build implements all 25 specs. Release is the owner's decision.

## What this build does

### CLI commands

| Command | What it does | Specs |
|---|---|---|
| `raid review` | Validates the whole of `pending.json` and refuses it if any proposal is invalid. Otherwise shows each proposal with its source excerpt and any likely duplicates, and waits for accept, edit or reject. An accepted proposal becomes an item with the next ID for its type. Edits follow the same field rules as the file check; the excerpt and source date cannot be edited. | SPEC-EPIC-1-01, 1-02, 1-03, 1-04 |
| `raid add --type <type> --title "..." [--owner "..."] [--severity ...] [--due-date ...]` | Adds an item directly without `pending.json`. Prompts for owner if not given. Sets `source_excerpt` to "manually added". | SPEC-EPIC-2-05 |
| `raid list [--type] [--owner] [--status] [--severity]` | Lists items with filters. Closed items are excluded from the default view; `--status Closed` shows them. | SPEC-EPIC-2-01 |
| `raid show <ID>` | Shows all fields, sources, and the full history of one item. | SPEC-EPIC-2-02 |
| `raid update <ID> [--title] [--description] [--owner] [--severity] [--due-date] [--status]` | Edits one or more fields and appends one history entry per changed field. Source excerpt is immutable. `--status Closed` is refused; use `raid close`. | SPEC-EPIC-2-03, 1-06 |
| `raid close <ID> --reason "..."` | Sets status to Closed, records the close reason and date. `--reason` is required. The only route to Closed. | SPEC-EPIC-2-04 |
| `raid flag` | Prints open items flagged as: Unowned (no owner), Overdue (past due date), or Stale (no update in more than 14 days). Grouped by category. Never writes. | SPEC-EPIC-3-01, 3-02, 3-03, 3-04 |
| `raid summary` | Writes `raid-summary-YYYY-MM-DD.md` in the project folder: five sections (Top Risks, New This Week, Overdue, Unowned Items, Needs a Decision), at most 50 lines. Prints the filename. Never modifies the log. | SPEC-EPIC-4-01, 4-02, 4-03 |

### Slash command (Claude Code)

`/raid-extract <path/to/notes.md>` reads one notes file and writes `pending.json` with candidate RAID items. A person reviews every proposal with `raid review`. The command never reads or writes `raid-log.json`. (SPEC-EPIC-1-05)

Type-specific fields via `raid update`: `--validation-method` for Assumptions, `--blocking-party` for Dependencies. (SPEC-EPIC-1-06)

### Under every command

- Atomic log saves (write-temporary, sync, replace) and a save guard that refuses a save that would drop an item or alter history.
- Append-only history on every item: who made each change and when.
- The user's name is asked once per project, saved in `raid-config.json`.
- All output is masked: a control or text-direction character from a file shows as `?`.
- A malformed log stops every command and is never overwritten.
- No network call, no API key, nothing written outside the project folder.

## Install and run

Python 3.12 or later.

```
pip install -e .
pip install -e ".[test]" && pytest     # 552 tests
```

Run from a project folder. The README section "Using the tool" has full detail.

### How to use /raid-extract

1. Open Claude Code in the project folder.
2. Run `/raid-extract path/to/your/notes.md`
3. Claude reads the notes and writes `pending.json` with candidate RAID items.
4. Run `raid review` to decide each proposal.

**Important:** `/raid-extract` must NOT be used on real client notes until OQ-08 is resolved — the owner must confirm the client has approved their notes being processed via AWS Bedrock (CodeMie integration).

## How the NFRs were verified

Suite run 2026-11-03, Python 3.14 on Windows, 552 passed, 2 skipped.

| NFR | Verified by | Result |
|---|---|---|
| NFR-001 < 2 s at 500 items | `test_performance.py`: `raid list`, `raid flag`, `raid summary`, `raid show` timed on a 500-item fixture | Passed on Python 3.14 Windows |
| NFR-002 crash leaves log whole | `test_spec_epic_5_01.py`: failure injected at each step of a save | Passed |
| NFR-003 accepted items never lost | `test_spec_epic_5_01.py`: 27 command sequences, interrupted review, the save guard | Passed, with the limit in G-03(a) |
| NFR-004 no network, no API key | `test_boundaries.py`: suite run with sockets blocked; import check of `src/`; commands run with no key set. Imports also checked by AST scan 2026-11-03 | Passed |
| NFR-005 notes as data, never instructions | MANUAL criterion 5: injection line not followed in `/raid-extract` run (stage-5-extract-runs.md) | Passed (behavioral; G-16 unsettled — see Known limitations) |
| NFR-006 data stays in local files | `test_boundaries.py`: no write outside the project folder; mode 0600 on POSIX | POSIX tests exist; not run this session (Windows only, skipped). **File privacy is NOT guaranteed on Windows** (N-06, owner decision 2026-11-03) |
| NFR-007 history is append-only | `test_spec_epic_5_02.py` | Passed |
| NFR-008 weekly update under 5 minutes | MANUAL timed walkthrough of weekly update — **not run this session; deferred** | Not verified |
| NFR-009 summary ≤ 50 lines, plain-English | `test_spec_epic_4_03.py`: 100-item log ≤ 50 lines; owner plain-English read 2026-11-04 | Passed (automated); owner plain-English read 2026-11-04: **PASS** |
| NFR-010 Python 3.12 or later, no Claude session | Declared minimum in `pyproject.toml`; suite passes from fixture files without a Claude session | Passed on Python 3.14. **Not run on Python 3.12 this session** |

## Known limitations

**File privacy is NOT guaranteed on Windows.** The 0600 file-mode tests are skipped on Windows (SPEC-EPIC-5-04, N-06, owner decision 2026-11-03). On POSIX systems (Linux/macOS) mode 0600 is set; POSIX tests exist; not run this session (Windows only, skipped). A data file created before the 0600 fix keeps its old mode until the tool next writes it. The name file is written once only, so an old one stays as it was.

**The log is not tamper-evident (F-03, owner decision 2026-10-11 as a documented design limit).** The history is append-only against the tool. Someone who edits `raid-log.json` by hand can change a field, a status, or the history, and the tool will not notice as long as the file is still a well-formed log.

**G-11: owner decision pending.** 161 invisible formatting characters pass through the validator and masking undetected, among them the tag characters (U+E0001, U+E0020–U+E007F), which can carry hidden text, and the direction marks (U+200E, U+200F, U+061C). Full list in `docs/threat-review.md` section 3a.

**G-16: owner decision pending.** Whether Claude Code technically enforces `allowed-tools: Read, Write(pending.json)` in the extraction command's front matter is unconfirmed. Behavioral compliance was confirmed by manual testing.

**`test_command_file_mentions_all_keys` is a weak drift guard.** The test matches a key name appearing as a plain word anywhere in the file, not only as a backtick-quoted identifier, so a key could be removed from the contract table but remain mentioned in prose and the test would still pass. (MINOR, stage-5-review.md)

**Release condition not yet met:** a dependency scan, starting with pinning the transitive packages `jsonschema` pulls in (`attrs`, `jsonschema-specifications`, `referencing`, `rpds-py`), before anyone else gets this build.

**OQ-08 open:** client approval for notes processed via AWS Bedrock (CodeMie integration). `/raid-extract` must not be used on real client notes until resolved.

**NFR-008 (timed weekly-update walkthrough):** not verified this session. **NFR-009 (plain-English read of `raid summary`):** owner read 2026-11-04: **PASS**.

**Python 3.12:** not tested this session (Python 3.14 on Windows only).

**HIGH gates for SPEC-EPIC-1-01, 1-02, 5-01, 5-02, 5-04 were not re-run** in this learning branch; those eight specs were inherited from `main` (N-07, owner decision 2026-11-03).

The following limitations from the prior build remain:

- If the log is saved but `pending.json` cannot then be trimmed, the proposal is shown again and a second accept makes a second item (G-03a). A failed disk write shows a Python error trace (G-03b).
- The name in the history is whatever was typed; it is not verified. A damaged `raid-config.json` is replaced without a message (G-06).
- History times carry no time zone (G-07).
- The 80-character title limit counts code points, not displayed characters (G-10).
- All messages go to standard output (G-04). An empty owner or due date shows as `-`; an empty log shows the header only (G-01, G-02); no test pins these.
- The three files are plain text, not encrypted. A project folder kept in its own git repository needs its own ignore lines for them (README).

## Suggested next steps

Suggestions only; scope is the owner's call.

1. Meet the release condition: pin the transitive packages, then run a dependency scan.
2. Decide G-11 (tag characters and direction marks — see threat-review.md section 3a for options and trade-offs).
3. Confirm G-16 (whether `allowed-tools` technical enforcement is sufficient).
4. Resolve OQ-08 before using `/raid-extract` on real client notes.
5. Run the tool on Python 3.12 and record the result.
6. Complete the timed weekly-update walkthrough (NFR-008). Plain-English read of `raid summary` (NFR-009) done by owner 2026-11-04: **PASS**.
