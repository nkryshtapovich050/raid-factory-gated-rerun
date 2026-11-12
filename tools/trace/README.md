# tools/trace — traceability as data

The NEED → REQ → EPIC → STORY → SPEC → test chain is written as Markdown text.
This tool reads that text and loads every ID and every cross-reference into DuckDB,
so the chain can be checked with SQL instead of by eye.

```
pip install duckdb
python tools/trace/trace.py          # report; exit code 1 if any ERROR
python tools/trace/trace.py --all    # include INFO rows
```

Output goes to `tools/trace/out/` (git-ignored): `trace.duckdb` and `findings.csv`.

| Layer  | File         | Tables                     | What it holds |
|--------|--------------|----------------------------|---------------|
| bronze | `extract.py` | `lines`, `mentions`        | Raw text: every line, every ID found, its heading, table column or `**Label:**` |
| silver | `model.sql`  | `nodes`, `edges`, `edges_k`| Where each ID is defined; every other mention is a link `source_id → target_id` |
| gold   | `checks.sql` | `findings`, `coverage`     | What is broken |

## Checks

| Check | Severity | Meaning |
|-------|----------|---------|
| C01-dangling | ERROR | Link to an ID defined nowhere |
| C02-missing-test | ERROR / WARN | A test name cited in a review, threat review or release note (ERROR) or planned in a spec (WARN) does not exist in `tests/` |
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
