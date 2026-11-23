# Handoff: traceability gate for the factory (approved plan, 2026-11-05)

Read this first in a new chat. It is self-contained.

## Context

- Repo: `C:\raid-factory\raid-factory` (EPAM AI Factory demo: six Claude Code stage commands in `.claude/commands/` turn a brief into the `raid` CLI). Branch `learn/full-rerun`, all six stages APPROVED 2026-11-04, local only and never pushed.
- Problem: the traceability chain NEED → REQ → EPIC → STORY → SPEC → test exists only as markdown. The model's self-check missed a wrong cross-reference (SPEC-EPIC-1-05 Non-goals → SPEC-EPIC-1-06). `docs/traceability.md` disagrees with its sources (REQ-018 is missing NEED-02, REQ-001 lists 2 of 7 NEEDs, NFR-009 → NEED-14 is not in the requirements). Stage 6 only appended to it: `.claude/commands/stage-6-release.md` line 12 says "updated through SPEC → tests", which is ambiguous, and its self-check ignores traceability.
- Team summary of that finding (English): `traceability-finding-stage6.md`, sitting in the previous chat's outputs folder. Ask the user for it if needed.

## What exists: `tools/trace/`

| File | Layer | Content |
|---|---|---|
| `extract.py` | bronze | scans `docs/**/*.md` (except `docs/codemie/`) and `tests/*.py` and writes the tables `lines(file, line, section, text)` and `mentions(file, line, section, row_key, label, token, kind, context)`. `label` is the table column header, the nearest `**Label:**`, `h1`/`h2`, `def` or `docstring`. Inserts by unnesting lists (executemany took 31 s, this takes 2 s). |
| `model.sql` | silver | `nodes` (definitions: the `ID` column in requirements.md/architecture.md via an `authority` table, the H1 of a file named after the ID, `## EPIC-n` in epics.md, `def test_`, test files) and `edges`/`edges_k` (every other mention; the source is the row ID, then the section ID, then the file's H1 ID, then the test file, then `FILE:path`) |
| `checks.sql` | gold | `findings(check_id, severity, subject, file, line, detail)` and the `coverage` view. Checks C01–C13 (see README). |
| `trace.py` | runner | `--repo`, `--db` (default `out/trace.duckdb`), `--all`; writes `out/findings.csv`; exits 1 on any ERROR |
| `README.md`, `.gitignore` (`out/`, `__pycache__/`) | | |

Current result on `learn/full-rerun`: 27 ERROR, 82 WARN, 1 INFO. Coverage: NEED→REQ 100%, REQ→STORY 97% (NFR-006 is mapped to no story, on purpose), STORY→SPEC 100%, planned test names that exist 106/164.

Verified by a 9-defect isolation matrix (a copy of the repo per defect, compared with the baseline). Each defect fired its own check, and fixing the 1-05 line removed C12.

Key ERRORs: C01 dangling OQ-08 (release-note, threat-review, stage-6-review) and OQ-007 (EPIC-2-01, SPEC-2-01); REQ-035/040/041 in tests (numbering from the old run); C02 `test_summary_does_not_modify_log` cited as passing evidence in threat-review C-19/F-06 and stage-6-review F-06, but it does not exist; C10 traceability mismatches; C13: the "Covers" headers of 5 test files share no REQ with their spec (1-01, 1-03, 1-04, 5-02, 5-05).

Important nuance: 1-05 → 1-06 is not dangling, because the target exists. Only the C12 word-overlap heuristic catches it, as a WARN.

Another nuance: C02 and C08 compare test names only, so a renamed test looks missing. In the SPEC-EPIC-1-01 spot check (2026-11-12, test bodies read), 5 of the 7 "missing" tests have a counterpart under another name; 1 is only partly covered (accept both → R-001 and I-001), and 1 is not covered (test_suite_runs_from_fixtures checks fixtures and docstrings, not the unset API key or no network). Treat C02/C08 counts as an upper bound on real gaps and let a human decide per test: renamed, not written, or no longer needed. A test file written against different requirements than its spec is caught separately by C13 (header REQ IDs vs the spec's), which also checks IDs only, not whether the test content is right.

## Agreed design

- Stage self-checks stay model-only and unchanged. This doubles as an experiment: measure what the self-check misses compared with the script.
- New step 3 in `.claude/commands/approve.md`, used for every stage through `$ARGUMENTS`: run `python tools/trace/trace.py --stage $ARGUMENTS`. If it reports errors, list them and stop, unless the owner has explicitly said to approve anyway.
- A Claude Code PreToolUse hook blocks the model from writing APPROVED into `docs/state.md` while ERRORs remain.
- Ways to unblock: (A) the model fixes the finding and the owner reviews the diff; (B) the owner accepts the finding in `docs/reviews/trace-accepted.md`, and only the owner, by hand; (C) the owner edits `docs/state.md` by hand (hooks don't fire on human edits) and writes the reason in the review.

## Plan (one phase at a time, tests first)

**Phase 0 — Prepare.** Create branch `feat/trace-gate` off `learn/full-rerun`. Add `trace = ["duckdb"]` under `[project.optional-dependencies]` in `pyproject.toml`, not as a main dependency (the product has a single-dependency rule, SPEC-EPIC-5-03). Commit `tools/trace/`. The user runs it on Windows with Python 3.14. *Done when* her report matches the sandbox report.

**Phase 1 — Stage-aware checks.** Map each check to the stage it applies from (confirmed table below). Add `--stage N`, defaulting to the stage read from `docs/state.md`. Add the accepted-findings file `docs/reviews/trace-accepted.md` (check, subject, file, reason, accepted_by, date); accepted findings are shown as ACCEPTED and don't block. Turn the isolation matrix into pytest tests under `tools/trace/tests/`, which stay outside the product suite because `testpaths = ["tests"]`. *Done when* the tests pass, `--stage 1` reports nothing from later stages, and `--stage 6` shows the known findings.

**Check → stage table (confirmed by the owner, 2026-11-19).** A check applies from the stage shown; before that stage it is not reported.

| Check | What it catches | From stage | Level |
|---|---|---|---|
| C01 | reference to an ID defined nowhere | 1 | ERROR |
| C02 | test cited as evidence (review, threat review, release note, traceability) does not exist | 5 | ERROR |
| C03 | link to a superseded ADR from outside `docs/adr/` and `docs/reviews/` | 3 | WARN |
| C04 | same ID defined twice (tests excluded) | 1 | ERROR |
| C05 | NEED that no REQ/NFR lists as Source | 1 | ERROR |
| C06 | REQ/NFR not covered by any story | 2 | ERROR (INFO if `epics.md` says "Not mapped") |
| C07 | story without a spec | 4 | ERROR |
| C08 | spec whose planned test names mostly do not exist in `tests/` | 5 | WARN |
| C09 | spec and its story disagree on which REQs are covered | 4 | WARN |
| C10 | `traceability.md` differs from the source documents (extra or missing links) | 2 | ERROR |
| C11 | test file docstring names a different spec than expected | 5 | WARN |
| C12 | Non-goals delegation to a spec that does not talk about the topic (heuristic) | 4 | WARN |
| C13 | test header covers other REQs than its spec | 5 | ERROR if no overlap, else WARN |

Decisions and notes from the walk-through:
- C02 no longer reports tests that a spec only plans (done, `checks.sql`): C08 already summarises those per spec, so the same missing tests were counted twice. Effect on the baseline: ERROR 27 → 27, WARN 82 → 22, INFO 1 → 1. C02 is kept because it is the only check that catches documents citing tests that do not exist (today: `test_summary_does_not_modify_log` in `stage-6-review.md` and `threat-review.md`).
- C10 starts at Stage 2 (it only compares the NEED and STORY columns, both complete by then), not at Stage 6 as first drafted.
- C03 only matches the status `Superseded`; the EPAM reference text also mentions `Revoked`. Not a problem today (one superseded ADR), but a future ADR with that status would be missed.
- C09 and C13 compare IDs only, not whether the content is right.

**Phase 2 — Decide on today's 27 ERRORs.** For each, the model proposes a fix or an acceptance and the owner decides. Examples: OQ-08 into the Open Questions in `requirements.md`; correct the `test_summary_does_not_modify_log` claim; rebuild the traceability rows. *Done when* `trace.py --stage 6` exits 0.

**Phase 3 — `/approve` step 3.** Prepare the new text for `approve.md`; the user copies it in. *Done when*, on a test branch, `/approve` stops on a planted defect and passes when clean.

**Phase 4 — Hook.** `tools/trace/gate.py`:
- reads the hook JSON from stdin;
- acts only on edits to `docs/state.md` that set a stage to APPROVED, working out which stage;
- runs the checks for that stage;
- on ERROR, exits with **2** and a short reason on stderr;
- **fails closed** (a missing duckdb or a crash also exits with 2, plus an install hint);
- also inspects Bash commands that mention `state.md`;
- **also blocks every model edit to `docs/reviews/trace-accepted.md`** ("only the owner can accept a trace finding");
- **also blocks every model edit to the gate itself** (added 2026-11-23): `tools/trace/` except `tools/trace/out/`, and `.claude/settings.json` / `.claude/settings.local.json`. Reason: if the hook only guards `state.md`, the model can weaken `checks.sql`, `trace.py`, `gate.py` or the hook entry instead of fixing the defect. Hand edits by the owner are not affected (hooks do not fire on them);
- **how the stage is found** (owner decision 2026-11-23): the hook does not see the `/approve N` argument (it only gets the tool-call JSON), so it compares `docs/state.md` before and after the edit (for `Edit`: apply `old_string` -> `new_string` to the current file; for `Write`: use the new content) and takes the stages that became APPROVED. **Only one stage may become APPROVED per edit**; an edit that approves two or more stages is blocked (exit 2, "approve one stage at a time"). The hook then runs the checks for that one stage;
- **the stderr text is the main place for the rule at the moment of the block** (the model sees it right then), kept short: "Blocked: trace check reports N ERROR for stage N. Do not write state.md by any other tool. Report the findings to the owner and stop. Only the owner accepts findings." Supporting text: one sentence in `.claude/commands/approve.md` step 3 ("if a hook blocks the write, do not try another way to write the file; report the block and stop") and one rule in `CLAUDE.md` ("never change stage status in `docs/state.md` except through `/approve`; never edit `tools/trace/` or `.claude/settings*.json`").

Add `.claude/settings.json` with a PreToolUse hook, matcher `Edit|Write|Bash`, pointing at the venv's Python (Windows path; use `$CLAUDE_PROJECT_DIR`). Write pytest tests for `gate.py` with sample payloads. *Done when*, in her real Claude Code session after a restart: blocked with a defect, allowed without one, and her own hand edits not blocked.

**Hook feasibility test (2026-11-18, done before Phase 4).** A throwaway probe (`tools/trace/hook_probe.py`, registered in `.claude/settings.local.json`, matcher `Edit|Write`) blocked a Write to a dummy file and let another through, in `codemie-claude` (Claude Code 2.1.281, auto mode on). So PreToolUse hooks do run in her client, and auto mode does not bypass them. What it taught us for `gate.py`:
- Exit code **2** blocks the call and shows stderr to the model; any other non-zero code shows stderr to the user only and the call goes ahead. `trace.py` exits 1 on ERROR, so `gate.py` must translate that to 2.
- The hook receives an **absolute Windows path with backslashes** (`C:\raid-factory\raid-factory\docs\state.md`). Normalise (`\` to `/`, compare the end of the path or resolve against the project dir) before matching `docs/state.md`.
- A hook whose command path is wrong makes Python exit with code 2 ("can't open file"), which **blocks every Edit/Write**, including the model's attempt to repair the settings file. Fail-closed is right, but it needs a documented way out: the owner fixes the file by hand (hooks do not fire on human edits) or removes the hook entry.
- `/hooks` in the client lists each hook with its source (`[Local]`, `[User]`) and is the quickest check that the settings were picked up. Restart the session after editing settings.
- `settings.local.json` is not git-ignored in this repo; keep it out of commits or add it to `.gitignore`. Phase 4 uses the shared `.claude/settings.json` instead, as planned.
- The user-level settings already contain an installer hook on `Grep|Glob|Bash`; it is unrelated, but overlaps with the `Bash` matcher planned here, so check `/hooks` after adding ours.
- Not yet tested: a Bash matcher, and a payload for an Edit (as opposed to Write) that sets APPROVED.

**Phase 5 — Evidence for the team.** One recorded end-to-end run (DRAFT stage → planted defect → `/approve` stops → fix → passes). Update the team summary with the results and the "self-check missed vs script caught" measurement.

**Later, not in this plan:** generate `traceability.md` from the graph; move `trace.py` into the stage self-checks; make `stage-6-release.md` line 12 unambiguous; CI.

## Working rules

- One phase at a time, tests first. Show the diff and **stop**; the user commits. The phrase "show me the diff and stop" is what made the factory model actually stop.
- Use `git --no-optional-locks` for read-only git. A plain `git status` from the sandbox once left a stale `.git/index.lock` that the sandbox can't delete.
- The sandbox cannot write into `.claude/`. Prepare those files elsewhere; the user copies them in.
- The sandbox has Python 3.10 and needs `pip install duckdb --break-system-packages`. The user has Python 3.14 on Windows. Anything Windows-specific (paths, CRLF, the hook's python) must be checked on her machine.
- Use `git diff --ignore-cr-at-eol`, because CRLF noise is everywhere.
- The user is a Databricks/Cloudera data engineer who knows DuckDB and dbt. She wants plain explanations with jargon expanded, one concept at a time. Tutoring so far has been in Russian; team-facing material is in English. Ask which language at the start. She also wanted to walk through the tool step by step (extract → model → checks → isolation matrix → findings); fold that into phase 1, explaining each check when we touch it.
