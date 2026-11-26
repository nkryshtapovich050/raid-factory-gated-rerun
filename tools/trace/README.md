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

Output goes to `tools/trace/out/` (git-ignored): `trace.duckdb` and `findings.csv`.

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

`gate.py` is a Claude Code `PreToolUse` hook, registered in `.claude/settings.json`. It blocks the
model from writing `APPROVED` into `docs/state.md` while `trace.py --stage N` reports an ERROR for
that stage (or cannot run), and from approving two stages in one edit. It also blocks the model from
editing `tools/trace/` (except `out/`), `docs/reviews/trace-accepted.md` and `.claude/settings*.json`,
and from shell commands that write `state.md`. The hook fails closed: any crash exits with code `2`,
which blocks the call.

- The model sees the hook's message; exit code `2` blocks, any other non-zero code does not.
- Your own edits in an editor are not intercepted by hooks. That is the way out: fix the file by hand.
- Matcher must include every tool that can write: `Edit|Write|MultiEdit|Bash|PowerShell`. On Windows
  the shell tool is `PowerShell`; a matcher with only `Bash` lets shell writes through.
- After changing the settings, restart the session and check `/hooks`.

## Tests

```
python -m pytest tools/trace/tests -q --no-cov
```

`test_stage_flag.py` plants one defect in a temporary copy of `docs/` and `tests/`, so it does not
depend on the state of the real repository. `test_gate.py` feeds the hook sample tool-call JSON.
`--no-cov` turns off the product's coverage gate, which does not apply to these tests.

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
