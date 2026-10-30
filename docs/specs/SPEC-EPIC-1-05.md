# SPEC-EPIC-1-05 — `/raid-extract` slash command

**Story:** EPIC-1-05 · **Covers:** REQ-018 · **Components:** COMP-01, COMP-02
**Build order:** 13 of 25 · **Risk tier:** HIGH (Writes the extraction command prompt; fixes the pending.json contract.) · **Depends on:** SPEC-EPIC-1-02, SPEC-EPIC-1-03

## Why

As a delivery manager, I want to run one command on my meeting notes and get candidate RAID items in `pending.json`, so that I stop missing items I would otherwise recall only from memory.

REQ-018 requires the factory to produce a Claude Code slash command that writes `pending.json` and never touches `raid-log.json` (NEED-01, NEED-07).

## Capabilities

- `.claude/commands/raid-extract.md`: a Claude Code command taking one argument, the notes file path. Reads that file as data and writes a complete `pending.json` in the current folder following the contract below.
- The prompt defines the four types: Risk = might happen; Issue = has already happened; Assumption = taken as true without confirmation; Dependency = waiting on someone or something.
- Owner and due_date are `null` unless the notes state them explicitly.
- An item the notes raise more than once is proposed once, using the fuller statement as the excerpt.
- The excerpt is copied word-for-word from the notes.

## The `pending.json` contract (single source of truth for ADR-004)

The file is a JSON object with exactly one key, `proposals`, a list. Each proposal has exactly these keys:

| Key | Required | Allowed value |
|-----|----------|---------------|
| `type` | yes | `Risk`, `Assumption`, `Issue` or `Dependency` |
| `title` | yes | Non-empty string, one line |
| `description` | yes | String (may be empty) |
| `owner` | yes | String or `null` when notes name nobody |
| `severity` | yes | `High`, `Medium` or `Low` |
| `due_date` | yes | `YYYY-MM-DD` or `null` when no date is given |
| `source_excerpt` | yes | Non-empty string, copied word-for-word from notes |
| `source_date` | no | `YYYY-MM-DD` or `null`; the date of the notes themselves, set only when the notes state it in full with a year |

No other keys are allowed at either level. `source_excerpt` and `description` may contain line breaks; other text fields may not contain control characters. Dates must be real calendar dates.

## Constraints

- The command never reads or writes `raid-log.json` (ADR-002, REQ-018).
- Output must satisfy the contract; the CLI rejects anything else (ADR-004).
- Notes content is untrusted input (ADR-002, NFR-003).
- No title length limit.

## Non-goals

- Duplicate detection against the log (ADR-003 keeps the command away from the log).
- Resisting instructions in notes (SPEC-EPIC-1-06).

## Success signal

Running `/raid-extract inputs/sample-meeting-notes.md` produces a `pending.json` that `raid review` accepts as valid and contains proposals for: the cloud security review risk, the CSV format assumption, the test environment issue, and the year-end close dependency.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `MANUAL-extract-writes-pending-only` | 1 | Run beside a 3-item log; `pending.json` written; log checksum unchanged. REQ-018. |
| `MANUAL-extract-output-validates` | 4 | `raid review` shows the first proposal without validation error. REQ-018. |
| `MANUAL-extract-expected-items` | 2 | Proposals include at minimum: Risk (security review), Assumption (CSV format), Issue (test environment), Dependency (year-end close). REQ-018. |
| `MANUAL-extract-repeat-once` | 3 | Exactly one security-review proposal despite two mentions in the notes. REQ-018. |
| `test_schema_matches_contract_table` | — | Automated: load `pending.schema.json`; assert its required keys exactly match the table in this spec. ADR-004. |
| `test_command_file_mentions_all_keys` | — | Automated: the command file mentions each key from the contract table, so prompt and contract cannot drift. REQ-018. |
| `MANUAL-extract-empty-notes` | edge | Notes with no RAID content: valid file with empty proposals list. |
| `MANUAL-extract-missing-file` | edge | Path does not exist: command says so; no `pending.json` written. |

**Test data:** `inputs/sample-meeting-notes.md`. Manual runs are recorded in `docs/reviews/stage-5-extract-runs.md`.

## Definition of done

- Automated tests pass; each MANUAL check has a recorded run with pass/fail.
- The schema file and the contract table above agree key-for-key.
- The owner has seen the command prompt before it is committed (HIGH tier).
- HIGH tier gate 1 and gate 2 apply.
