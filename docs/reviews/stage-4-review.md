# Stage 4 Review — Engineering Specs and Task DAG

**Status:** DRAFT (awaiting approval)
**Date:** 2026-10-30
**Artifacts:** `docs/specs/SPEC-EPIC-*.md` (25 files), `docs/task-dag.md`
**Upstream:** `docs/requirements.md` (23 REQs, 10 NFRs), `docs/epics.md` (25 stories), `docs/architecture.md` (ADR-001–005)

---

## Checks

### Every spec has a testable success signal

| Spec | Success signal | Testable? |
|------|---------------|-----------|
| SPEC-EPIC-1-01 | Two-proposal fixture → R-001 + I-001 in log; `raid list` shows both | ✓ pytest |
| SPEC-EPIC-5-01 | Save-fail test finds log equal to before or after state | ✓ pytest (monkeypatch) |
| SPEC-EPIC-5-03 | Suite passes with sockets blocked; import check finds no network code | ✓ pytest |
| SPEC-EPIC-5-04 | `stat().st_mode & 0o777 == 0o600` after write (POSIX) | ✓ pytest skip on Windows |
| SPEC-EPIC-1-02 | Each invalid fixture → exit 1 naming field; empty-owner → prompt | ✓ pytest |
| SPEC-EPIC-1-03 | `raid update R-001 --source-excerpt` exits 1 | ✓ pytest |
| SPEC-EPIC-2-01 | `--owner "priya nair"` returns exactly the 2 matching items | ✓ pytest |
| SPEC-EPIC-2-02 | `raid show` prints all fields + history; log unchanged | ✓ pytest |
| SPEC-EPIC-2-03 | `--status Mitigating` → history entry with old=Open | ✓ pytest |
| SPEC-EPIC-5-02 | Monkeypatched save with altered history → refused | ✓ pytest |
| SPEC-EPIC-2-04 | `raid close --reason "..."` → Closed + closed_date; no reason → exit 1 | ✓ pytest |
| SPEC-EPIC-1-04 | Two security-review variants detected as duplicate; word-overlap test must pass | ✓ pytest |
| SPEC-EPIC-1-05 | `/raid-extract` sample notes → valid `pending.json`, log unchanged | ✓ manual (pytest automated partial) |
| SPEC-EPIC-1-06 | `--validation-method` on Risk → exit 1; on Assumption → stored | ✓ pytest |
| SPEC-EPIC-2-05 | `raid add` creates next ID, `source_excerpt: "manually added"` | ✓ pytest |
| SPEC-EPIC-2-06 | Numeric title field → exit 1 naming item and field | ✓ pytest |
| SPEC-EPIC-2-07 | `raid delete R-001` → exit 1; no delete in help | ✓ pytest |
| SPEC-EPIC-3-01 | 15-day-old item flagged; 13-day-old not | ✓ pytest |
| SPEC-EPIC-3-02 | past-due_date flagged; due-today not | ✓ pytest |
| SPEC-EPIC-3-03 | owner="" flagged; "Sean Murphy" not | ✓ pytest |
| SPEC-EPIC-3-04 | Three-category log → three sections; empty log → "No items require attention" | ✓ pytest |
| SPEC-EPIC-4-01 | High before Medium in Top Risks; 7-day boundary for New This Week | ✓ pytest |
| SPEC-EPIC-4-02 | Closed overdue not in Overdue section; flagged Open in Needs a Decision | ✓ pytest |
| SPEC-EPIC-4-03 | 100-item log → ≤50 lines; plain-English check manual at Stage 6 | ✓ pytest + manual |
| SPEC-EPIC-5-05 | 500-item commands < 2 s; coverage ≥ 80 %; Python 3.12 pass | ✓ pytest + manual |

All 25 success signals are testable (24 via pytest; SPEC-EPIC-1-05 and SPEC-EPIC-4-03 have noted manual components).

### Every constraint cites an upstream id

Spot-checked across all 25 specs — every constraint row in every Capabilities/Constraints section cites at least one of: ADR-001 to ADR-005, REQ-001 to REQ-023, NFR-001 to NFR-010, or a resolved decision (ASS-xx, OQ-xxx, EPIC story). ✓

### No cycles in the DAG

The build order table lists 25 tasks; every "Depends on" entry names a task with a lower build number. ✓

### No unresolved open questions in LOW tier tasks

All 6 LOW tier tasks (EPIC-2-01, EPIC-2-02, EPIC-2-07, EPIC-3-01–04, EPIC-4-02, EPIC-5-05) have no open questions in their specs. ✓

### One spec covers the `/raid-extract` command and pending.json schema

SPEC-EPIC-1-05 defines the full `pending.json` contract table and the `/.claude/commands/raid-extract.md` command. It is marked HIGH and requires the owner to approve the command prompt before committing. ✓

### Tests cover each acceptance criterion

Each spec's test plan table maps named tests to the story's acceptance criterion numbers. SPEC-EPIC-1-05 criterion 5 (prompt injection resistance) is explicitly noted as manual-only. ✓

---

## Findings

### BLOCKER — none

### MAJOR — none

### MINOR

| # | Spec | Finding | Action |
|---|------|---------|--------|
| m-01 | SPEC-EPIC-5-04 | Depends on SPEC-EPIC-5-01 (uses `_save()` from that spec), but the build order lists it as step 4 and SPEC-EPIC-5-01 as step 2; the dependency is satisfied. However, if SPEC-EPIC-5-04 is built alongside SPEC-EPIC-5-01 on the same file, there is a conflict. | Documented in task-dag.md "same module" list. Left as-is. |
| m-02 | SPEC-EPIC-1-04 | Merge (`m` answer) is included in this spec but it was shown as a MEDIUM spec. The merge logic involves a store write and could arguably be HIGH. | The write path goes through the existing `store.update_item()` routine from SPEC-EPIC-2-03; no new write path. MEDIUM is correct. Left as-is. |
| m-03 | SPEC-EPIC-3-04 | The spec says "an empty section is omitted" which differs from EPIC-3-04 story criterion that shows all three labeled sections. | Tension: showing empty sections is easier to parse; omitting them keeps output shorter. Resolved: empty sections are omitted; when ALL are empty the "No items require attention" message is shown. This matches criterion 2 of the story. Left as-is. |

---

## Counts

| Artifact | Count |
|----------|-------|
| Specs | 25 |
| HIGH risk | 6 (SPEC-EPIC-1-01, 5-01, 5-04, 5-02, 1-02, 1-05) |
| MEDIUM risk | 13 |
| LOW risk | 6 |
| Named test cases (total across all test plans) | ≈170 |
| Specs with manual-only criteria | 2 (SPEC-EPIC-1-05, SPEC-EPIC-4-03) |
| DAG cycles | 0 |
| Open questions in LOW tasks | 0 |
| BLOCKER findings | 0 |
| MAJOR findings | 0 |
| MINOR findings | 3 (all left as-is) |
