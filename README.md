# RAID Log Manager factory

## Run it
1. `cd raid-factory && claude`
2. Read and edit `inputs/brief.md` (stack choices are at the bottom).
3. Run `/factory-next` repeatedly, or call stages directly: `/stage-1-requirements` …
4. Review the stage output in `docs/`, then `/approve 1` (or give feedback and re-run the stage).
5. After stage 6 you have a working CLI, tests, and a release note.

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
    pytest                      # run all tests with coverage gate (≥80%)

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
