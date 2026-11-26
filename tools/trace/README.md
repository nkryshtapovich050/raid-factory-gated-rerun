# tools/trace — traceability as data

The NEED → REQ → EPIC → STORY → SPEC → test chain is written as Markdown text.
This tool reads that text and loads every ID and every cross-reference into DuckDB,
so the chain can be checked with SQL instead of by eye.

```
pip install duckdb
python tools/trace/trace.py --stage 5   # report for one stage
python tools/trace/trace.py             # stage = first one not APPROVED in docs/state.md
python tools/trace/trace.py --all       # also list INFO rows (see "Severity levels")
```

`--stage N` (1-6) reports only the checks that apply from stage N and earlier; a check is not
shown before the stage that is supposed to produce what it checks.

**How the stage is chosen.** An explicit `--stage N` always wins and `docs/state.md` is not read:
the tool trusts the number you give it, whatever the statuses in the table say. Examples:

- `state.md` shows stage 3 as `DRAFT` and you run `--stage 6`: the report covers the checks of all six
  stages, although the factory has not reached stage 6. Useful to look ahead.
- `state.md` is broken. A run without the flag stops with an error; `--stage 5` works as usual because
  the file is not needed.

The `/approve` command and the approval hook always pass the stage explicitly, so their check does not
depend on what `state.md` says at that moment. That is why the hook can check a stage before its status
in the file changes to `APPROVED`.

Without the flag the tool reads the table in `docs/state.md` (rows like `| 4 Specs | DRAFT | |`:
a stage number 1-6 and a status in capitals) and takes the first stage, in order, whose status is
not `APPROVED` (`DRAFT` or `NOT STARTED`). A later `APPROVED` stage does not skip an earlier open one:
with stage 3 `APPROVED`, 4 `NOT STARTED`, 5 `DRAFT` the stage is 4. If all six are `APPROVED` the stage
is 6. If no stage rows are found the tool stops with an error (`no stage rows found in docs/state.md`)
instead of guessing, so a broken `state.md` can never turn into "report everything".

**Exit code:** `0` no ERROR, `1` at least one ERROR, `2` bad arguments. `--repo` and `--db` point the tool
at another folder and another database file.

**Output files** go to `tools/trace/out/` (git-ignored, so they are not on GitHub; each person gets them by
running the tool):

- `findings.csv`: every finding of the last run, one row each, with the columns `severity`, `check_id`,
  `file`, `line`, `detail`, sorted by severity and check. Open it in Excel to filter. It holds all levels,
  including INFO, and it is overwritten on every run, so it always describes the last run (the stage and
  the repository of that call). A clean run gives a file with only the header.
- `trace.duckdb`: the full database of the last run (tables `lines`, `mentions`, `nodes`, `edges`,
  `findings`, `coverage`) for the ad-hoc queries below.

Both are written next to the file given by `--db`; with another `--db` path the CSV moves with it.

| Layer  | File         | Tables                     | What it holds |
|--------|--------------|----------------------------|---------------|
| bronze | `extract.py` | `lines`, `mentions`        | Raw text: every line, every ID found, its heading, table column or `**Label:**` |
| silver | `model.sql`  | `nodes`, `edges`, `edges_k`| Where each ID is defined; every other mention is a link `source_id → target_id` |
| gold   | `checks.sql` | `findings`, `coverage`     | What is broken |

## Severity levels

| Level | Meaning | Effect |
|-------|---------|--------|
| ERROR | The chain is broken (for example a link to an ID that is defined nowhere) | Exit code `1`; the approval hook blocks `APPROVED` |
| WARN | Suspicious, a person decides (for example a planned test that does not exist yet) | Shown in the report; no effect on the exit code or the hook |
| INFO | Worth knowing, nothing to fix (for example a requirement with no story that `epics.md` marks "Not mapped" on purpose) | Counted in "FINDINGS BY CHECK"; its detail rows are hidden unless you run with `--all` |

## Checks

| Check | Severity | Meaning |
|-------|----------|---------|
| C01-dangling | ERROR | Link to an ID defined nowhere |
| C02-missing-test | ERROR | A test name cited as evidence in a review, threat review, release note or traceability does not exist in `tests/` (tests that a spec only plans are reported by C08) |
| C03-superseded | WARN | Link to a superseded ADR from outside `docs/adr/` and `docs/reviews/` |
| C04-duplicate-def | ERROR | The same ID defined twice |
| C05-orphan-need | ERROR | A NEED no REQ/NFR derives from |
| C06-uncovered-req | ERROR / INFO | A REQ/NFR no story covers (INFO if `epics.md` says "Not mapped") |
| C07-story-no-spec | ERROR | A story with no spec |
| C08-spec-test-gap | WARN | Fewer planned test names exist than the spec's test plan lists |
| C09-covers-mismatch | WARN | Spec and its story list different REQs under **Covers:** |
| C10-trace-extra / -missing | ERROR | `traceability.md` disagrees with `requirements.md` and the stories |
| C11-test-claims-other-spec | WARN | A test file's title line names a different spec than its file name / `traceability.md` |
| C12-suspicious-delegation | WARN | Heuristic: a Non-goal points to a spec that never mentions the topic |
| C13-test-covers-other-reqs | ERROR / WARN | A test file's "Covers" header lists other REQs than its spec |

## The approval gate (`gate.py`)

### The approval gate: two lines of defence

Commands of Claude Code are plain text files in `.claude/commands/`: when you type `/approve 5`, the model
follows the steps of `approve.md` with `$ARGUMENTS` replaced by `5`.

| Part | Where | What it does | Notes |
|---|---|---|---|
| **1st line:** step 3 of `/approve` | `.claude/commands/approve.md` | Runs `python tools/trace/trace.py --stage $ARGUMENTS` before writing the status. Exit code 0: report the WARN count and continue. Exit code 1: print every ERROR line, say "Not approved: fix these first", stop without editing `docs/state.md`. Any other failure (crash, missing module): say the check could not run, stop. | A text instruction for the model, not an enforced rule. `APPROVED` is written only after exit code 0, provided the model follows the command. |
| **2nd line:** the hook, trigger | `.claude/settings.json` | A `PreToolUse` hook with the matcher `Edit\|Write\|MultiEdit\|Bash\|PowerShell`. Claude Code passes the tool call as JSON to `gate.py` on stdin; exit code `0` lets the call through, `2` blocks it and shows the message to the model. | Only exit code 2 blocks; any other non-zero code lets the call run. The matcher must include every tool that can write: on Windows the shell tool is `PowerShell`, and a matcher with only `Bash` lets shell writes through. Restart the session after changing the settings and check `/hooks`. |
| Hook: approving a stage | `tools/trace/gate.py` | For an edit of `docs/state.md` it builds the file as it would look after the edit (`Edit`: replace `old_string` with `new_string`; `Write`: new content), finds the stages that become APPROVED and runs `trace.py --stage N` for that stage. | ERROR or a crash of the check: blocked. Two stages approved in one edit: blocked. Does not depend on the model following `/approve`. |
| Hook: protected files | `tools/trace/gate.py` | Always blocks model edits of `tools/trace/` (except `out/`), `docs/reviews/trace-accepted.md` and `.claude/settings*.json`. | Stops the model from weakening the checker or the hook instead of fixing the defect. |
| Hook: shell writes | `tools/trace/gate.py` | Any shell tool (detected by a `command` field, so `Bash` and `PowerShell` are both covered) whose command mentions `state.md` together with a write marker (`>`, `Set-Content`, `Out-File`, `tee`, `sed -i`, `mv`, `cp` and similar) is blocked. | A rough filter: harmless commands that mention `state.md` and contain `>` are blocked too. Shell writes to files in `tools/trace/` are not covered. |
| Hook: failure mode | `tools/trace/gate.py` | Invalid input or any crash exits with code `2`. | Fails closed. A wrong Python path in the settings therefore blocks every model edit. Your own edits in an editor are not intercepted by hooks: fix the file by hand. |

## Tests

```
python -m pytest tools/trace/tests -q --no-cov
```

`test_stage_flag.py` plants one defect in a temporary copy of `docs/` and `tests/`, so it does not
depend on the state of the real repository. `test_gate.py` feeds the hook sample tool-call JSON.
`--no-cov` turns off the product's coverage gate, which does not apply to these tests.

## Results of the gated run

The whole factory was run from scratch (stages 1-6) with `trace.py --stage N` at every `/approve`.
All six stages were approved. Final trace report: needs to requirements 14/14, requirements to stories
24/24, stories to specs 12/12, specs to automated tests 12/12, planned tests that exist 84/84, 0 ERROR.
The product has 89 passing tests (11 skipped) at 86.9% coverage.

| Stage | Rounds | ERROR (first run to last) | What only the tracker found | What only a person found |
|---|---|---|---|---|
| 1 Requirements | 2 | 1 to 0 | A need left without a requirement by our own fix | A false claim about the brief, a wrong source for two requirements, a priority conflict |
| 2 Stories | 1 | 0 | nothing | nothing recorded |
| 3 Architecture | 1 | 0 | nothing | The requirement-to-component mapping was missing from the document; a stale section reference |
| 4 Specs | 1 | 0 | nothing | An open question the model resolved on its own |
| 5 Build | 2 | 4 to 0 | A test planned in a spec that was never written | A spec/code mismatch in a data format; stale skipped tests; a claim "per ADR-001" that the ADR does not make; an invented manual-test record |
| 6 Release | 1 | 0 | nothing | The invented manual-test record carried into the threat review and release note |

**What it shows.** The check is cheap and reliable for broken links, orphans and missing tests: it caught
two real defects and raised one false alarm. It cannot judge meaning. The most serious problem of the whole
run (a manual-test result the model wrote without running anything) passed with 0 ERROR and 100% coverage
counters, and was found only because the owner asked who ran the test.

**The approval hook** was built test-first and tried in a real session. The live test found a hole the
unit tests could not: on Windows the shell tool is called `PowerShell`, not `Bash`, so the first version did
not see a shell write (which also damaged the encoding of `docs/state.md`). After the fix the write was blocked.

### What was removed before the run

The run is clean: before it, the outputs of the previous factory run were deleted in one commit
(128 files, deletions only): `docs/adr/`, `docs/specs/`, `docs/stories/`, `docs/reviews/`, the top-level
documents of the stages (`requirements.md`, `epics.md`, `architecture.md`, `task-dag.md`, `traceability.md`,
`threat-review.md`, `release-note.md`), `src/raid/`, `tests/` and `tests/fixtures/`. A second commit reset
all six stages in `docs/state.md` to `NOT STARTED`. The previous run is still in the git history, on the
branch the clean-up started from.

What was kept: `inputs/` (the brief and the meeting notes), `reference/` (the stage excerpts),
`.claude/commands/` (the stage commands), `CLAUDE.md`, `README.md`, `pyproject.toml`, `docs/DEMO-SCRIPT.md`
and `tools/trace/`. Kept files are not rebuilt by the factory, so some of them carried over into the run
(for example the old `/raid-extract` command, which differs from the approved spec; see the experiment log).
Untracked local files such as `raid-log.json` and `pending.json` are not part of the repository.

### Where the results are stored

What was produced and where it is stored:

| What | Where |
|---|---|
| The six stages of the factory | `docs/` (`requirements.md`, `epics.md`, `stories/`, `architecture.md`, `adr/`, `specs/`, `task-dag.md`, `traceability.md`, `threat-review.md`, `release-note.md`), `src/`, `tests/` |
| The model's own review of each stage and the defects it recorded | `docs/reviews/stage-N-review.md` |
| Which stage is approved and when | `docs/state.md` |
| The tracker and the approval hook | `tools/trace/` (`trace.py`, `extract.py`, `model.sql`, `checks.sql`, `gate.py`) and `.claude/settings.json` |
| Tests of the tracker and the hook | `tools/trace/tests/` |
| Design and decisions for the tracker | `tools/trace/PLAN.md` |
| **Results of the experiment**: rounds per stage, what the tracker found, what only a person found, gaps in the tracker, fixes for the stage commands, open items | `tools/trace/experiment-log.md` |
| Output of the last tracker run (not in git) | `tools/trace/out/` (`trace.duckdb`, `findings.csv`) |

The full story, with every round, is in `tools/trace/experiment-log.md`.

## Ad-hoc queries

```sql
-- Everything that points at REQ-018, and from where
SELECT source_id, file, line, label FROM edges_k WHERE target_id = 'REQ-018';

-- Full downstream chain from one need
SELECT r.source_id AS req, s.source_id AS story, p.source_id AS spec
FROM edges_k r
LEFT JOIN edges_k s ON s.target_id = r.source_id AND s.source_kind = 'STORY' AND s.label = 'Covers'
LEFT JOIN edges_k p ON p.target_id = s.source_id AND p.source_kind = 'SPEC'  AND p.label = 'Story'
WHERE r.target_id = 'NEED-07' AND r.file = 'docs/requirements.md';
```

## Known limits

- ID ranges like `REQ-001..004` are not expanded.
- Review finding IDs (`M-01`, `G-11`, `R-03`, `F-06` …) are not tracked: they are reused per stage and collide with RAID item IDs (`R-001`).
- C12 is word overlap, not understanding. It flags; a person decides.
- C08/C02 compare test *names*. A renamed test that checks the same thing still shows up; a test with the right name that checks the wrong thing does not.
- A skipped test counts as an existing test, so "SPEC -> any automated test" can be 100% while tests are skipped.
- A `*` pattern in prose (`test_x_*`) is read as a test name and can raise a false C02.
- The tool compares IDs, not meaning: wrong-but-existing links, priority conflicts, a model-set `Accepted` ADR status, a resolved-but-still-listed open question and a record of a manual test that nobody ran all pass.
- The hook cannot see shell writes to files in `tools/trace/`, and does not parse the `MultiEdit` payload.
