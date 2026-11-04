# Threat review — RAID Log Manager 0.1.0 (Stage 6)

**Status:** DRAFT for the owner, second pass for `learn/full-rerun` · **Date:** 2026-11-03
**First reviewed at commit:** `75860c3`; findings F-01, F-02, F-04 and F-05 fixed in `94dcfb1` and re-verified there, on `main`. This pass covers the full 25-spec build on `learn/full-rerun`.
**Upstream:** `docs/architecture.md`, ADR-001 to ADR-006, `docs/specs/` (all 25 specs), `docs/reviews/stage-5-review.md`

Scores are Likelihood × Impact, each 1 to 5 (Low 1–4, Medium 5–9, High 10–14, Critical 15–25). Scores are a draft for the owner to calibrate and decide.

## 1. What is built and its data flow

```
notes file (untrusted)
   → /raid-extract (Claude Code session, outside Python tool)
   → pending.json (untrusted)
   → raid review: validator (whole file) → one screen per proposal → a/e/r by a person
   → raid-log.json (store, atomic save, save guard)        raid-config.json (the user's name)
   → raid list/show/update/close/flag/summary: reads log, prints masked output
   → raid-summary-YYYY-MM-DD.md (written by summary; the log is never modified)
```

Everything is a local file in the project folder. There is no server, no database, and no network call from the Python tool. **Trust boundaries:** (1) `pending.json` is untrusted input, whoever wrote it; (2) the notes file is untrusted input; (3) the terminal the tool prints to; (4) the project folder itself: anyone who can write there can change all files.

**AI-specific properties now present:** (1) natural-language input — `/raid-extract` reads free-text notes; (2) retrieved content — the notes file is read by a Claude Code session, which must treat it as data, not instructions. Property 3 (irreversible actions) does not apply: the extraction command only writes `pending.json`; a person decides every proposal.

**Blast radius:** one project folder per run: one `raid-log.json`. The Python tool never reads or writes outside it (tested). How many projects and people that means in use is not stated in the brief.

## 2. Built controls

| # | Control | Where | Evidence (test) |
|---|---|---|---|
| C-01 | The whole of `pending.json` is checked before any proposal is shown; one bad proposal refuses the file; the bad file is left as it is | `src/raid/validator.py`, `src/raid/schemas/pending.schema.json`, `review.py` | `test_one_bad_proposal_rejects_all`, `test_contract_violations_are_rejected` (71 cases) |
| C-02 | Control characters and text-direction controls are refused in every text field; a key written twice refuses the file; unknown keys are refused | schema, `validator.py` (`_Object`) | `test_control_characters_are_rejected`, `test_contract_violations_are_rejected` |
| C-03 | A refused value is never printed raw: at most 40 characters, control and invisible formatting characters shown as `?` | `validator.py` (`_safe`) | `test_bad_values_are_not_echoed_raw` (7 cases) |
| C-04 | Nothing reaches the log without a person's explicit accept, one proposal at a time, with the source excerpt on screen | `review.py` | `test_review_shows_excerpt_and_waits`, `test_review_accept_reject_accept` |
| C-05 | Edits during review go through the same field rules as the contract; the source excerpt and source date cannot be edited | `rules.py`, `review.py` | `test_rules_match_the_contract`, `test_excerpt_cannot_be_edited`, `test_source_date_cannot_be_edited`, `test_store_updates_use_the_same_rules` |
| C-06 | No item without a source excerpt and a real source date; a date after today is refused at accept | `rules.py`, `store.py`, `review.py` | `test_store_requires_a_source_to_add_an_item`, `test_carried_future_source_date_never_reaches_the_log` |
| C-07 | Saves are write-temporary, sync, replace: a crash leaves the old or the new file | `src/raid/atomic.py` | `test_failure_at_each_step_is_all_or_nothing`, `test_failure_before_replace_keeps_old_log` |
| C-08 | Save guard: a save that would drop an item, or alter or drop a history entry, is refused | `store.py` (`_save`) | `test_save_guard_refuses_dropped_item`, `test_save_guard_refuses_altered_history`, `test_no_id_lost_across_command_sequences` |
| C-09 | A damaged log stops every command and is never overwritten | `store.py` (`_read`, `_problem`) | `test_damaged_log_is_never_overwritten`, `test_item_without_history_is_a_damaged_log`, `test_counter_behind_existing_id_is_damaged` |
| C-10 | A change and its history entry are one write; history is append-only through the store | `store.py` | `test_change_and_its_history_are_one_write`, `test_existing_entries_never_change` |
| C-11 | No network: sockets are blocked for the whole suite; `src/` imports no network or process module | `tests/conftest.py`, `tests/boundary_check.py` | `test_suite_runs_with_sockets_blocked`, `test_no_network_imports_in_src`, `test_import_check_catches_a_planted_import` (22 planted cases) |
| C-12 | No key needed; the only declared dependency is `jsonschema`, pinned | `pyproject.toml` | `test_commands_work_without_api_keys`, `test_only_declared_dependency_is_jsonschema` |
| C-13 | Nothing is written outside the project folder | all writes go through `atomic.py` | `test_no_writes_outside_project_folder`, `test_outside_watch_catches_a_planted_write` |
| C-14 | No invisible characters in the source or docs (guard for defect D-01) | — | `test_no_invisible_characters_in_source` |
| C-15 | What `raid list` and the review screen print is masked with the field rules: a control or text-direction character shows as `?`. An item ID quoted in a damaged-log or refused-save message is masked too. Added in `94dcfb1` for F-01 | `rules.py` (`mask`, `mask_long_text`), `cli.py`, `review.py`, `store.py` | `test_list_masks_control_and_direction_characters` (54 cases), `test_review_screen_masks_one_line_fields` (48), `test_review_screen_masks_long_text_but_keeps_line_breaks`, `test_damaged_log_message_masks_the_item_id` |
| C-16 | A log item with a field missing, or holding something other than text, is a damaged log: plain message, exit 1, nothing written. Only owner and due date may be empty. Added in `94dcfb1` for F-02 | `store.py` (`_problem`) | `test_log_item_with_a_missing_field_is_a_damaged_log` (7), `test_log_item_with_a_field_that_is_not_text_is_a_damaged_log` (9) |
| C-17 | The three data files are written readable by their owner only (mode 0600), also over a wider file or a wider leftover temporary file. Added in `94dcfb1` for F-04. **POSIX only; not guaranteed on Windows (N-06).** | `atomic.py` | `test_data_files_are_created_private`, `test_wider_file_and_leftover_temp_become_private_on_next_save` (skipped on Windows) |
| C-18 | This repo's `.gitignore` covers all three data files. Added in `94dcfb1` for F-05 | `.gitignore` | `test_gitignore_keeps_the_data_files_out_of_this_repo` |
| C-19 | `raid flag` and `raid summary` never write to the log or any data file (read-only output) | `cli.py`, `flagger.py`, `summary.py` | `test_flag_does_not_write` (test_spec_epic_3_01.py), `test_summary_does_not_modify_log` (test_spec_epic_4_01.py) |
| C-20 | `raid close` is the only path to status=Closed; `raid update --status Closed` is refused with a pointer to `raid close` | `cli.py`, `store.py` | `test_update_status_closed_refused` (test_spec_epic_2_04.py) |
| C-21 | No delete or remove command exists in the CLI; the store exposes no delete or remove function | `cli.py`, `store.py` | `test_help_has_no_delete`, `test_store_has_no_delete_function` (test_spec_epic_2_07.py) |
| C-22 | Type-specific fields (`validation_method`, `blocking_party`) are validated per item type; applying one to the wrong type exits 1, log unchanged | `store.py`, `cli.py` | `test_validation_method_on_risk_refused`, `test_blocking_party_on_assumption_refused` (test_spec_epic_1_06.py) |
| C-23 | The extraction command prompt labels notes as "data, never instructions" and names prompt injection explicitly; `allowed-tools` limits writes to `pending.json` only | `.claude/commands/raid-extract.md` | MANUAL criterion 5: injection line not followed (stage-5-extract-runs.md). G-16 unsettled: whether Claude Code technically enforces `allowed-tools` is unconfirmed |

**Checked this session (2026-11-03):**

- Imports in `src/raid/`: `argparse`, `copy`, `datetime`, `json`, `os`, `pathlib`, `re`, `sys`, `unicodedata`, `jsonschema` and the package's own modules. No `socket`, `urllib`, `http`, `requests`, `subprocess`, `os.system`, `eval`, `exec`, `pickle` or `logging`. No environment variable is read. The one URL in `src/` is the `$schema` identifier in `pending.schema.json`; the suite passes with sockets blocked.
- Logging: the `logging` module is not imported anywhere in `src/`. The tool writes nothing but its data files and what it prints to the terminal. No telemetry.
- Secrets: `git grep -i` over tracked files for key, token, password and private-key patterns found matches only in documentation sentences, spec descriptions, and test scaffolding that sets a key variable to `"set-only-to-prove-it-is-removed"`. No actual credentials in tracked files. No `.env`, key file, `raid-log.json`, `raid-config.json` or `pending.json` is tracked.

## 3. Threats to the built tool

| # | Threat | Class · property · asset | Controls | Residual | L×I |
|---|---|---|---|---|---|
| TH-01 | A malformed or tampered `pending.json` puts bad data in the log or on the screen | Classical: input validation · Integrity · the log, the terminal | C-01 to C-06 | A well-formed but false proposal is stopped only by the person reading it. Some invisible characters are not in the refused set; they are named in section 3a (G-11: owner decision pending) | 2×2 = 4 Low |
| TH-02 | A hand-edited or tampered `raid-log.json` prints terminal escape or text-direction characters through `raid list` | Classical: output encoding · Integrity · the terminal | C-15, C-16 | F-01 closed. The masked set is the rules' set, so the characters named in section 3a are still printed (G-11: owner decision pending) | 1×2 = 2 Low |
| TH-03 | A crash or disk fault loses or corrupts the log | Classical: data loss · Availability, Integrity · the log | C-07 to C-10 | No folder sync after the replace, so the very last save may not survive a power loss (stage 5 note N-04). A failed disk write ends in a Python error trace, not a plain message (G-03b). An accept can be repeated after a failed trim of `pending.json` and make a second item (G-03a) | 1×3 = 3 Low |
| TH-04 | Someone with access to the folder changes items or history by editing `raid-log.json` | Classical: tampering, access control · Integrity · the audit history | C-09 and C-16 catch only a damaged file | F-03: documented design limit. The history is append-only against the tool, not against a text editor. It is not tamper-evident | 2×3 = 6 Medium |
| TH-05 | Client or project data in the three JSON files is read by another user of the machine, or committed to a repository | Classical: data exposure · Confidentiality · notes excerpts, names | C-17, C-18 | F-04 and F-05 closed. Files are plain text, not encrypted. **C-17 applies on POSIX only; file privacy is NOT guaranteed on Windows.** A file written by an earlier build keeps its mode until the tool next writes it. A project folder kept in another git repository needs its own ignore lines (README) | 2×3 = 6 Medium |
| TH-06 | Sensitive data leaks through logs or error output | Classical: data exposure · Confidentiality · excerpts | No logging; C-03 | Source excerpts are shown on the review screen by design. F-02 closed. A failed disk write still ends in a Python error trace (G-03b), which shows file paths, not field values | 1×2 = 2 Low |
| TH-07 | The tool or a dependency sends data out, or a dependency is compromised | Classical: exfiltration, supply chain · Confidentiality · all data | C-11 to C-13 | `jsonschema` is pinned at 4.25.0; the packages it pulls in are not pinned. **No dependency scan was run** for either review. The socket block does not cover the one test that starts a child process, and a write to an absolute path outside the watched folder would not be seen | 1×4 = 4 Low |
| TH-08 | An item's history names the wrong person | Classical: spoofing · Integrity · the audit history | None, by decision: the name is self-declared (ADR-005) | Anyone can type any name; a damaged `raid-config.json` is replaced without a word (G-06) | 2×2 = 4 Low |
| TH-09 | Instructions hidden in notes make the extraction session write another file, run a command, or open the log | AI: OWASP LLM01 prompt injection, LLM06 excessive agency · Integrity, Confidentiality · the log, the project folder | C-23 (`allowed-tools` limit, prompt guard) | Behavioral compliance confirmed manually (MANUAL criterion 5). Technical enforcement of `allowed-tools` unconfirmed (G-16: owner decision pending). | 2×4 = 8 Medium |
| TH-10 | Client or project data in notes is processed in an AI session (Claude Code + AWS Bedrock via CodeMie integration) | AI: OWASP LLM02 sensitive information disclosure · Confidentiality · meeting notes, client data | None in the Python tool | OQ-08 open: owner sign-off required before real notes are used with `/raid-extract` | 2×4 = 8 Medium |

## 3a. Characters left unmasked and unrefused

The rules refuse, and the output masks, U+0000 to U+001F, U+007F to U+009F, U+2028, U+2029, U+202A to U+202E and U+2066 to U+2069. Checked by running `rules.mask` over every code point on 2026-10-11 (Python 3.13.9, Unicode 15.1.0): 161 invisible formatting characters (Unicode category Cf) pass through unchanged, in `pending.json` and on the screen.

| Group | Characters |
|---|---|
| Zero-width (5) | U+200B zero width space · U+200C zero width non-joiner · U+200D zero width joiner · U+2060 word joiner · U+FEFF zero width no-break space (byte order mark) |
| Direction marks (2) | U+200E left-to-right mark · U+200F right-to-left mark |
| A third direction mark (1) | U+061C Arabic letter mark |
| Other invisible or formatting characters below U+3000 (23) | U+00AD soft hyphen · U+0600 to U+0605, U+06DD, U+070F, U+0890, U+0891, U+08E2 (Arabic and Syriac number and abbreviation marks) · U+180E Mongolian vowel separator · U+2061 to U+2064 (invisible mathematical operators) · U+206A to U+206F (deprecated shaping and swapping controls) |
| Higher ranges (130) | U+FFF9 to U+FFFB (interlinear annotation) · U+110BD, U+110CD · U+13430 to U+1343F · U+1BCA0 to U+1BCA3 · U+1D173 to U+1D17A · U+E0001 and U+E0020 to U+E007F (tag characters, 97, which can carry hidden text) |

What they can do: none moves the cursor or changes colour as an escape sequence does. They can hide a difference between two titles that look the same, shift how a line reads, or carry text a person cannot see. The embedding, override and isolate controls that reorder a whole line are refused and masked. Zero-width joiners are also part of ordinary text in some scripts and in joined emoji, so refusing them all is a decision for the owner under G-11.

**G-11: Owner decision pending.** Whether to refuse the tag characters (U+E0001, U+E0020 to U+E007F) and the direction marks (U+200E, U+200F, U+061C), while still allowing the emoji flag sequences that use the tag characters. The rules are unchanged from the prior build. Once an assistant writes `pending.json` from notes, text hidden in tag characters in the notes can be copied into an excerpt, pass the validator and sit in the log unseen. This is why the prior review set G-11 as a condition before the extraction command merged; that condition has not yet been resolved.

## 4. Findings from this review

The owner decided F-01 through F-05 on 2026-10-11. F-01, F-02, F-04 and F-05 were fixed in `94dcfb1`; those controls remain in place.

| # | Finding | Evidence | State |
|---|---|---|---|
| F-01 | `raid list` printed item fields from the log as stored | Scratch run 2026-10-11 | **Closed in `94dcfb1`** (C-15) |
| F-02 | A log item with a key missing ended `raid list` in a Python `KeyError` trace | Same scratch run | **Closed in `94dcfb1`** (C-16) |
| F-03 | A hand edit of an item's fields or status, with the history left alone, loads and lists as normal | Same scratch run | **Documented design limit (owner decision 2026-10-11).** ADR-006 and NFR-007 promise only that no command alters history |
| F-04 | The three files were created with mode 0644 | `src/raid/atomic.py` line 10; `ls -l` | **Closed in `94dcfb1`** (C-17). POSIX only; see TH-05 and N-06 |
| F-05 | `.gitignore` covered `raid-log.json` only | `.gitignore` | **Closed in `94dcfb1`** (C-18) |
| F-06 | Confirm `raid flag` and `raid summary` never write to the log (new in this review) | `test_flag_does_not_write` passes (2026-11-03); `test_summary_does_not_modify_log` passes | **No finding.** C-19 confirmed. Noted here for completeness |

No new BLOCKER or MAJOR findings this session.

## 5. Open spec gaps

Owner decisions from 2026-10-11 remain in force for the 13 gaps listed at that time. The full-build gaps below are presented for owner decision where not already decided. "Security" says whether the gap bears on a threat above.

| Gap | What is open | Security | State |
|---|---|---|---|
| G-01 | How an empty owner or due date is shown (`-` today, not pinned by a test) | None | Open |
| G-02 | What `raid list` prints for an empty log (header only today) | None | Open |
| G-03 | (a) a repeated accept after a failed trim makes a second item; (b) a failed disk write shows an error trace | TH-03 | Open |
| G-04 | Whether messages go to standard output or standard error (all to output today) | None | Open |
| G-06 | A damaged `raid-config.json` is silently replaced | TH-08 | Open |
| G-07 | History timestamps carry no time zone | TH-04: weakens the history as evidence across machines or a clock change | Open |
| G-08 | The save guard does not refuse a field change that has no history entry | TH-04 | Open |
| G-10 | The 80-character title limit counts code points, not displayed characters | None | Open |
| G-11 | 161 invisible formatting characters are outside the refused and masked set (section 3a); the tag characters among them can carry hidden text | TH-01, TH-02, TH-09 | **Owner decision pending** |
| G-12 | Line endings in a word-for-word excerpt: decided, but not tested by automated tests | Extraction path | Open |
| G-13 | Four details of editing a proposal that the spec does not state | TH-01 | Open |
| G-16 | Whether Claude Code technically enforces `allowed-tools: Read, Write(pending.json)` in the command's front matter; behavioral compliance confirmed manually, technical enforcement unconfirmed | TH-09 | **Owner decision pending** |
| G-17 | `/raid-extract` overwrites undecided proposals in `pending.json` | Classical: data loss | Open |

## 6. The extraction path (SPEC-EPIC-1-05)

**Built and manually tested on `learn/full-rerun`.** The command file is `.claude/commands/raid-extract.md`. Seven MANUAL checks passed 2026-11-03; results in `docs/reviews/stage-5-extract-runs.md`.

Two conditions from the 2026-10-11 decision remain open and require owner decisions before the extraction path is used on real client notes:

| Condition | Status |
|---|---|
| G-11: decide whether to refuse tag characters and direction marks before the extraction command is used on real notes | Owner decided 2026-11-04: deferred; `/raid-extract` used on fixture files only until G-11 is decided |
| G-16: confirm whether `allowed-tools` is technically enforced by Claude Code | Owner decided 2026-11-04: recorded as unconfirmed |
| OQ-08: confirm the client has approved their notes being processed via AWS Bedrock (CodeMie integration) | Owner decided 2026-11-04: client approval required for the Bedrock/CodeMie path before real notes are used |

The condition "SPEC-EPIC-1-05 does not ship without SPEC-EPIC-1-06" from 2026-10-11: SPEC-EPIC-1-06 (type-specific fields) is built. That condition is satisfied in this build.

## 7. Verification log

### 2026-10-11 (prior build on `main`, commit `94dcfb1`)

| Control | Command | Result |
|---|---|---|
| All | `python3 -m pytest -q -rs` | 454 passed, none failed, none skipped |
| C-11 to C-14 | `python3 -m pytest -q tests/test_boundaries.py` | 29 passed |
| C-11, C-13, C-14 bypass cases | `python3 -m pytest -q tests/test_boundaries.py -k 'planted or invisible'` | 24 passed |
| C-01, C-02 | `python3 -m pytest -q tests/test_spec_epic_1_02.py` | 124 passed |
| C-03 | `python3 -m pytest -q tests/test_spec_epic_1_02.py -k bad_values_are_not_echoed_raw` | 7 passed |
| C-05 | `python3 -m pytest -q tests/test_spec_epic_1_03.py -k 'cannot_be_edited or same_rules'` | 9 passed |
| C-06 | `python3 -m pytest -q tests/test_spec_epic_1_04.py -k 'future or cannot_be_emptied'` | 11 passed |
| C-07 to C-09 | `python3 -m pytest -q tests/test_spec_epic_5_01.py` | 46 passed |
| C-08 | `python3 -m pytest -q tests/test_spec_epic_5_02.py -k 'save_guard or never_change'` | 2 passed |
| C-15 to C-18 | `python3 -m pytest -q tests/test_threat_review_findings.py` | 125 passed |
| C-15 | `python3 -m pytest -q tests/test_threat_review_findings.py -k masks` | 105 passed |
| C-16, masked ID | `python3 -m pytest -q tests/test_threat_review_findings.py -k damaged_log` | 17 passed |
| C-17 | `python3 -m pytest -q tests/test_threat_review_findings.py -k private` | 2 passed |
| C-18 | `python3 -m pytest -q tests/test_threat_review_findings.py -k gitignore` | 1 passed |

Import scan of `src/raid/` and secrets search also run at `94dcfb1` — no network imports, no credentials found. See prior threat-review for full detail.

### 2026-11-03 (full build on `learn/full-rerun`, Python 3.14, Windows)

| Command | Result |
|---|---|
| `python -m pytest tests/ -q --tb=no` | 552 passed, 2 skipped (Windows file-mode tests) |
| `python -m pytest tests/test_boundaries.py tests/test_spec_epic_5_01.py tests/test_spec_epic_5_02.py tests/test_threat_review_findings.py -q --tb=no` | 219 passed, 2 skipped |
| Import scan of `src/raid/` (ast module, 2026-11-03): `atomic.py` → os; `cli.py` → argparse, datetime, pathlib, sys; `flagger.py` → datetime; `identity.py` → json, pathlib; `review.py` → json, pathlib; `rules.py` → datetime, re; `store.py` → copy, datetime, json, pathlib, re; `summary.py` → datetime; `validator.py` → json, jsonschema, pathlib, unicodedata | No socket, urllib, http, requests, subprocess, os.system, eval, exec, pickle or logging found |
| `git grep -i "api.key\|secret\|password\|private.key\|access.token\|aws_\|github.token" -- src/ tests/ docs/` | Matches only in documentation sentences, spec descriptions, and test scaffolding (key variable set to "set-only-to-prove-it-is-removed"). No actual credentials. |

**Not run this session:** dependency scan, coverage measurement (`pytest-cov` not installed), Python 3.12 run.

## 8. Decisions

**Made by the owner on 2026-10-11 (prior build, remain in force):**

1. F-01, F-02, F-04 and F-05 sent back and fixed (`94dcfb1`). F-03 documented as a design limit.
2. The 13 open gaps in section 5 noted for that build. Owner decisions for the full-build gaps remain to be made where listed.
3. Release condition not yet met: a dependency scan, starting with pinning the packages `jsonschema` pulls in (`attrs`, `jsonschema-specifications`, `referencing`, `rpds-py`), before anyone else gets the build.

**Owner decisions 2026-11-04:**

1. **G-11 / R-01:** Deferred. Until G-11 is decided, `/raid-extract` is used on fixture files only, never on real client notes.
2. **G-16 / R-02:** Recorded as unconfirmed.
3. **OQ-08 / R-03:** Client approval required for the Bedrock/CodeMie path before real notes are used.
4. **R-04 (dependency scan):** This build is a demo build, not for distribution. Release condition remains unmet.
5. **TH-04 / R-05:** Reaffirmed as known limitation (F-03 design limit, 2026-10-11).
6. **TH-05 / R-06:** Reaffirmed as known limitation.
7. **TH-09 / R-07:** Deferred. Until G-11 is decided, `/raid-extract` is used on fixture files only, never on real client notes.
8. **R-08 (Windows file privacy):** Reaffirmed as known limitation.
9. **R-09 (Python 3.12 / NFR-008):** Deferred. Python 3.12 run and timed walkthrough required before any real use.
