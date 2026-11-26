# RAID Log Manager factory

A small AI factory that turns a project brief into a RAID Log Manager (Risks, Assumptions, Issues,
Dependencies) in six stages run from Claude Code, with a human approval after every stage.

This copy adds a **trace gate**: before a stage can be approved, a script (`tools/trace/trace.py`) checks that
every need, requirement, story, spec and test points to its parent and its evidence, and a Claude Code hook
(`tools/trace/gate.py`) stops the model from marking a stage `APPROVED` while that check reports errors.
The results of running the whole factory with the gate are in `tools/trace/experiment-log.md`; how the
tool works is in `tools/trace/README.md`.

## Run it
1. Get the repository and start Claude Code in it:

       git clone https://github.com/nkryshtapovich050/raid-factory-gated-rerun.git
       cd raid-factory-gated-rerun
       codemie-claude

   (`codemie-claude` is the Claude Code launcher used in this project; with plain Claude Code run `claude`.)

2. Read and edit `inputs/brief.md` (stack choices are at the bottom).
3. Run `/factory-next` repeatedly, or call stages directly: `/stage-1-requirements` …
4. Review the stage output in `docs/`, then `/approve 1` (or give feedback and re-run the stage).
5. After stage 6 you have a working CLI, tests, and a release note.

## Run it with the approval gate

**One-time setup** (Python 3.12 or later):

    python -m venv .venv
    .venv\Scripts\activate                  # macOS/Linux: source .venv/bin/activate
    pip install -e ".[test,trace]"          # the tool, pytest, and duckdb for the trace check

This one command installs everything needed to run the factory: the product (`raid`), pytest with
coverage, and DuckDB. DuckDB is used only by the trace check (`tools/trace/`), never by the product
itself, which has no third-party dependencies; that is why it sits in its own `trace` group in
`pyproject.toml`. If you only want to use the finished tool, `pip install -e .` is enough (see
"Using the tool" below).

The hook is already registered in `.claude/settings.json` and runs `.venv/Scripts/python.exe`
(the Windows path). **On macOS or Linux change it to `.venv/bin/python`**, otherwise the hook cannot start
and, because it fails closed, it blocks every file edit by the model. If that happens, fix the file
yourself in an editor: hooks do not intercept your own edits.

Start Claude Code in the repository (`codemie-claude`), then type `/hooks`: under `PreToolUse` you should see
`[Project] Edit|Write|MultiEdit|Bash|PowerShell`. If it is missing, restart the session.

**Per stage:**

1. Run the stage (`/factory-next` or `/stage-N-...`). The model writes its documents and its own review
   in `docs/reviews/stage-N-review.md`, then stops.
2. Review the output yourself. Do not rely only on the model's review: the tracker compares IDs, not meaning.
3. Optional dry run: `python tools/trace/trace.py --stage N` shows what `/approve` will see.
4. `/approve N`. It runs the trace check for stage N first (`.claude/commands/approve.md`, step 3).
   - 0 ERROR: the stage becomes `APPROVED` in `docs/state.md`.
   - ERROR: the model lists the findings and stops. Nothing is written.
5. If the model tries to write `APPROVED` by any route while errors remain (an edit, a shell command), the
   hook refuses and tells it to report to you.

**When the gate blocks you:**

- Ask the model to fix the finding, then read its diff before approving again.
- Or fix it by hand and run `/approve N` again.
- Or, if you decide the finding is acceptable, edit `docs/state.md` yourself in an editor and write the
  reason in the stage review. The hook does not intercept your own edits, and the model is not allowed to
  edit `tools/trace/`, `docs/reviews/trace-accepted.md` or `.claude/settings*.json`.

**What the gate does not check.** Only IDs and test names. It does not know whether a link points to the
right thing, whether a manual test was really run, or whether a decision belongs to you and not to the model.
Read the stage output; see "Known limits" in `tools/trace/README.md` and the experiment log for examples.

## Results of the gated run

Details of the run (results per stage, what the tracker found, gaps, where everything is stored) are in
[`tools/trace/README.md`](tools/trace/README.md); the full log is `tools/trace/experiment-log.md`.

## Stages
| # | Command | Reference | Output |
|---|---|---|---|
| 1 | /stage-1-requirements | s1-requirements.md | docs/requirements.md |
| 2 | /stage-2-stories | s1-requirements.md, s2-stories.md | docs/epics.md, docs/stories/ |
| 3 | /stage-3-architecture | s3-architecture.md | docs/architecture.md, docs/adr/ |
| 4 | /stage-4-specs | s4-specs.md | docs/specs/, docs/task-dag.md |
| 5 | /stage-5-build | s4-specs.md, s5-build.md | src/, tests/ |
| 6 | /stage-6-release | s6-release.md | docs/threat-review.md, docs/release-note.md |

Optional: if you have the pipeline skills installed (requirements-writer, requirements-checker,
requirements-to-epics, epic-to-story-decomposer, solution-architecture-writer, adr-writer,
engineering-spec-writer, task-dag-builder, build-readiness-checker) the commands will use them;
otherwise they follow the built-in instructions.

## Using the tool

**Install** (Python 3.12 or later; no network calls, no API key):

    pip install -e .            # gives the `raid` command
    pip install -e ".[test]"    # also installs pytest + pytest-cov
    pytest                      # run the product's tests with coverage gate (≥80%)

The product does not need DuckDB. DuckDB and the tests of the trace check are covered in "Run it with
the approval gate" above and in `tools/trace/README.md`.

Run `raid` from your project folder. It owns two files there (both gitignored by default):

| File | What it is |
|---|---|
| `pending.json` | Proposals from `/raid-extract`, waiting for your review |
| `raid-log.json` | The RAID log. Never edit by hand. |

**Extract proposals from meeting notes** (requires a Claude Code session):

    /raid-extract path/to/notes.md   # writes pending.json

**Review proposals:**

    raid review                      # validate → present each → accept (a) / edit (e) / reject (r)

Accepting an Assumption prompts for a *validation method*; accepting a Dependency prompts for *waiting on*.

**Manage the log:**

    raid list                        # open items (flags: [UNOWNED] [OVERDUE] [STALE])
    raid list --all                  # include closed items
    raid list --owner priya          # filter by owner (case-insensitive substring)
    raid flag                        # show only flagged items
    raid show R-001                  # full detail including source excerpt and change history
    raid update R-001 severity=High  # update a field (records change history)
    raid close R-001 --reason "..."  # close an item (retained forever for audit)
    raid add --type Risk --title "Budget risk" --severity High --owner Sean

**Generate weekly summary:**

    raid summary                     # writes raid-summary-YYYY-MM-DD.md
    raid summary --stdout            # print to stdout instead

All commands exit 0 on success, 1 on error. Nothing writes to `raid-log.json` without an
explicit user action (`raid review` accept, `raid update`, `raid close`, `raid add`).
