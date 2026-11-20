# Task DAG — RAID Log Manager v1

_Stage 4 output. Build order, parallelisation, dependencies, and risk tier per task._

---

## Risk tier definitions

| Tier | Rule | Examples |
|---|---|---|
| **LOW** | Auto-proceed when tests are green; diff review optional | Read-only commands, pure-function additions, display changes |
| **MEDIUM** | Show me the diff before merging | Writes to `raid-log.json` using established atomic-write pattern; writes to new output files |
| **HIGH** | Stop for explicit approval before proceeding | First atomic-write implementation; the `/raid-extract` command prompt; anything that changes the write path or the AI extraction contract |

---

## Dependency graph

```
EPIC-1-01 (HIGH)
    └─── EPIC-1-02 (HIGH)
              ├─── EPIC-1-03 (LOW)
              ├─── EPIC-2-01 (LOW)
              │         ├─── EPIC-2-02 (MEDIUM)
              │         │         └─── EPIC-2-03 (MEDIUM)
              │         ├─── EPIC-2-04 (MEDIUM)
              │         │         └─── EPIC-5-01 (MEDIUM)
              │         └─── EPIC-3-01 (LOW)
              │                   ├─── EPIC-3-02 (LOW)
              │                   └─── EPIC-4-01 (MEDIUM)
              └─── EPIC-3-03 (LOW)
```

No cycles. ✓

---

## Build layers and parallelisation

| Layer | Tasks | Can run in parallel? | Blocker for |
|---|---|---|---|
| **0** | EPIC-1-01 | — (single entry point) | everything |
| **1** | EPIC-1-02 | — (single task) | EPIC-1-03, EPIC-2-01, EPIC-3-03 |
| **2** | EPIC-1-03, EPIC-2-01, EPIC-3-03 | ✓ all three in parallel | EPIC-2-02, EPIC-2-04, EPIC-3-01 (via 2-01) |
| **3** | EPIC-2-02, EPIC-2-04, EPIC-3-01 | ✓ all three in parallel | EPIC-2-03, EPIC-5-01, EPIC-3-02, EPIC-4-01 |
| **4** | EPIC-2-03, EPIC-5-01, EPIC-3-02, EPIC-4-01 | ✓ all four in parallel | — (leaf tasks) |

**Maximum parallel fan-out:** 4 tasks (layer 4).
**Critical path:** EPIC-1-01 → EPIC-1-02 → EPIC-2-01 → EPIC-3-01 → EPIC-4-01 (5 sequential steps).

---

## Per-task details

| Task | Risk | Depends on | Spec | Why this tier |
|---|---|---|---|---|
| EPIC-1-01 | **HIGH** | — | SPEC-EPIC-1-01 | Defines the `/raid-extract` prompt and pending.json contract; a prompt change affects all AI extraction output; changing the schema breaks COMP-03 downstream |
| EPIC-1-02 | **HIGH** | EPIC-1-01 | SPEC-EPIC-1-02 | First and only implementation of the atomic-write pattern in COMP-06; a bug here corrupts raid-log.json for every downstream command |
| EPIC-1-03 | LOW | EPIC-1-02 | SPEC-EPIC-1-03 | Adds two optional string fields to review prompts and log store; no write-path changes; fully covered by unit tests |
| EPIC-2-01 | LOW | EPIC-1-02 | SPEC-EPIC-2-01 | Read-only (`load()` + display); no mutations; no new file writes |
| EPIC-2-02 | MEDIUM | EPIC-2-01 | SPEC-EPIC-2-02 | Writes to raid-log.json using the established atomic-write pattern; first use of `append_history` |
| EPIC-2-03 | MEDIUM | EPIC-2-02 | SPEC-EPIC-2-03 | Writes to raid-log.json (close); retains items; uses same atomic-write pattern |
| EPIC-2-04 | MEDIUM | EPIC-2-01 | SPEC-EPIC-2-04 | Writes new items to raid-log.json; uses same atomic-write pattern |
| EPIC-3-01 | LOW | EPIC-2-01 | SPEC-EPIC-3-01 | Pure-function Flagger; display-only flag labels; no writes |
| EPIC-3-02 | LOW | EPIC-3-01 | SPEC-EPIC-3-02 | Read-only substring filter in CLI; no writes |
| EPIC-3-03 | LOW | EPIC-1-02 | SPEC-EPIC-3-03 | Stateless SequenceMatcher algorithm; no writes; only changes what's shown during `raid review` |
| EPIC-4-01 | MEDIUM | EPIC-3-01 | SPEC-EPIC-4-01 | Writes `raid-summary-<date>.md` and `raid-meta.json`; both atomic; no changes to `raid-log.json` |
| EPIC-5-01 | MEDIUM | EPIC-2-04 | SPEC-EPIC-5-01 | Adds CI configuration and performance/crash-safety tests; no functional code changes; diff review confirms gates are correct |

---

## Open questions in LOW-tier tasks

None. All LOW-tier tasks (EPIC-1-03, EPIC-2-01, EPIC-3-01, EPIC-3-02, EPIC-3-03) have no unresolved open questions from `docs/requirements.md`. The one relevant OQ (OQ-07: block updates on Closed items) is resolved in SPEC-EPIC-2-02 Constraints: updates on Closed items exit non-zero.
