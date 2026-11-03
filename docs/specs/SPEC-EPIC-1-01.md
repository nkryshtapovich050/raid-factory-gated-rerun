# SPEC-EPIC-1-01 — Validate pending.json and accept proposals into the log (thin slice)

**Story:** EPIC-1-01 · **Covers:** REQ-001 (core fields), REQ-002, REQ-003, REQ-004 · **Components:** COMP-03, COMP-04, COMP-05
**Build order:** 1 of 25 · **Risk tier:** HIGH (First code that writes `raid-log.json` and rewrites `pending.json`.) · **Depends on:** nothing

## Why

As a delivery manager, I want to run `raid review` against a valid `pending.json` and accept proposals, so that reviewed items enter the log with stable IDs and there is a working end-to-end flow.

This is the thin slice every other spec builds on. Nothing enters the log without an explicit accept (NEED-02). REQ-003 (review command), REQ-004 (stable IDs), REQ-001 (data model must be stored).

## Capabilities

- `pyproject.toml`: package `raid`, `requires-python >= "3.12"`, console command `raid`, dependency `jsonschema` (pinned), `pytest` for tests.
- `src/raid/cli.py`: `main(argv, *, today, stdin, stdout, project_dir)` with sub-commands `review` and `list`. Exit code 0 on success, 1 on error. The real entry point passes `datetime.date.today()` and `Path.cwd()`.
- `src/raid/review.py`: read `pending.json`; for each proposal print its fields and `source_excerpt`, then read one answer: `a` accept or `r` reject. Any other input repeats the question. After each decision remove that proposal from `pending.json` (write-then-replace). A rejected proposal is written nowhere.
- `src/raid/store.py`: `load(project_dir)`, `add_item(log, item)`, `all(log)`. `add_item` allocates the next ID per type from a `counters` dict stored in the log file (`{"R": n, "A": n, "I": n, "D": n}`). New items start with `status: "Open"`, `raised_date: today`, `last_updated: today`, empty `history`.
- `raid list`: print one row per non-Closed item with ID, type, title, owner, severity, due_date, status.
- `pending.json` is cleared after every decision (each accepted or rejected proposal is removed immediately).

## Constraints

- Only `store.py` writes `raid-log.json` (ADR-001).
- Nothing enters the log except by an explicit `a` accept in review (ADR-002, REQ-003).
- IDs use per-type counters; once assigned, a number is never reused (REQ-004, ADR-001).
- The project folder is the directory `main()` receives; one log per folder (REQ-001).
- `today` is passed in from `cli.py`; tests pass a fixed date (NFR-008).

## Non-goals

- Schema validation of `pending.json` (SPEC-EPIC-1-02).
- Editing a proposal, enforcing owner (SPEC-EPIC-1-02).
- Atomic save and history (SPEC-EPIC-5-01, SPEC-EPIC-5-02): this spec may save simply; those specs replace the save routine.

## Success signal

Running `raid review` on a two-proposal fixture with answers `a a` leaves a log with exactly R-001 and I-001, an empty `pending.json`, and `raid list` prints those two rows.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_review_accept_both_creates_r001_and_i001` | 1 | Log holds exactly R-001 (Risk, P1 title) and I-001 (Issue, P2 title), both Open; `pending.json` has no proposals. REQ-003, REQ-004. |
| `test_list_shows_id_type_title_owner_severity_due_status` | 2 | Two rows; each row has all seven columns. REQ-001. |
| `test_second_risk_gets_r002` | 3 | Accepting a second Risk creates R-002; R-001 unchanged. REQ-004. |
| `test_reject_not_stored` | 4 | Accept P1, reject P2: log has only R-001; P2 title appears in no file. REQ-003. |
| `test_no_pending_file_exits_zero` | 5 | No `pending.json`: message says nothing to review; exit 0; log unchanged. |
| `test_invalid_input_repeats_question` | AC-1 edge | Entering `x` repeats the same proposal's question without advancing. |
| `test_suite_needs_no_claude_session` | — | The suite passes with `ANTHROPIC_API_KEY` unset and no network. NFR-003. |

**Test data:** `tests/fixtures/pending/valid_two.json`: P1 (Risk, title="Cloud security review may delay cutover", owner="Tom Brennan", severity=High, source_excerpt="Tom said the client security review for the new cloud tenant hasn't started; Lena thinks it could take 3-4 weeks. If it slips past 28 Oct we miss the cutover window.", due_date="2026-10-28"), P2 (Issue, title="Test environment down since Monday", owner="Priya Nair", severity=Medium, source_excerpt="The test environment has been down since Monday; Lena can't load sample data. Priya to chase infra, no date given.", due_date=null). All data is fictional.

## Definition of done

- Every test in the test plan exists and passes under `pytest` on Python 3.13, no Claude Code session, no network.
- Every test cites the REQ or NFR it checks in its name or docstring.
- The whole suite is still green; the code uses nothing Python 3.12 lacks.
- `raid review` and `raid list` run from a shell in an empty folder with the fixture.
- HIGH tier gate 1: tests and test data written and shown to the owner before any implementation code.
- HIGH tier gate 2: stop for the owner's approval of the implementation before committing.
