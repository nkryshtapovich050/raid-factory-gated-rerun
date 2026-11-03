# Task DAG — build order, parallel work, risk tiers (Stage 4)

**Status:** DRAFT (awaiting approval with Stage 4) · **Date:** 2026-10-30
**Upstream:** `docs/specs/`, `docs/epics.md`, `docs/architecture.md`

One task per spec. Stage 5 builds one spec at a time, tests first, and commits after each green spec.

---

## Risk tiers

| Tier | Tests | Before committing | Used for |
|------|-------|------------------|---------|
| LOW | Written first, same session as the code | Proceed once tests are green, then commit | Read-only commands and pure functions with no open question |
| MEDIUM | Written first, same session as the code | Show the diff to the owner | New files written, review-flow changes, anything resting on an open question or assumption |
| HIGH | **Gate 1:** tests written first and shown to the owner before any implementation code | **Gate 2:** stop for the owner's approval of the implementation before committing | The save routine, the first file-write code, the `pending.json` contract and schema, the extraction command prompt, file permissions |

The six HIGH tasks each stop twice: SPEC-EPIC-1-01, SPEC-EPIC-5-01, SPEC-EPIC-5-04, SPEC-EPIC-5-02, SPEC-EPIC-1-02, SPEC-EPIC-1-05. That is 12 stops for the owner in Stage 5, plus 13 diffs for MEDIUM tasks.

---

## Build order

| # | Task | Tier | Stops for owner | Depends on |
|---|------|------|----------------|-----------|
| 1 | SPEC-EPIC-1-01 Validate pending.json and accept proposals (thin slice) | HIGH | tests, then code | — |
| 2 | SPEC-EPIC-5-01 Atomic writes — crash safety | HIGH | tests, then code | EPIC-1-01 |
| 3 | SPEC-EPIC-5-03 No network calls and no API key | MEDIUM | diff | EPIC-1-01 |
| 4 | SPEC-EPIC-5-04 File permissions 0600 on POSIX | HIGH | tests, then code | EPIC-5-01 |
| 5 | SPEC-EPIC-1-02 Reject and edit proposals; enforce owner | HIGH | tests, then code | EPIC-1-01 |
| 6 | SPEC-EPIC-1-03 Source excerpt stored and immutable | MEDIUM | diff | EPIC-1-01 |
| 7 | SPEC-EPIC-2-01 `raid list` with filters | LOW | none | EPIC-1-01 |
| 8 | SPEC-EPIC-2-02 `raid show` — all fields and history | LOW | none | EPIC-1-01, EPIC-1-03 |
| 9 | SPEC-EPIC-2-03 `raid update` — edit fields and append history | MEDIUM | diff | EPIC-2-01, EPIC-2-02 |
| 10 | SPEC-EPIC-5-02 History immutability and log integrity | HIGH | tests, then code | EPIC-2-03 |
| 11 | SPEC-EPIC-2-04 `raid close` — status lifecycle | MEDIUM | diff | EPIC-2-02, EPIC-2-03 |
| 12 | SPEC-EPIC-1-04 Duplicate detection during review | MEDIUM | diff | EPIC-1-01, EPIC-1-02 |
| 13 | SPEC-EPIC-1-05 `/raid-extract` slash command | HIGH | tests, then code | EPIC-1-02, EPIC-1-03 |
| 14 | SPEC-EPIC-1-06 Type-specific fields (validation_method, blocking_party) | MEDIUM | diff | EPIC-1-01, EPIC-2-03 |
| 15 | SPEC-EPIC-2-05 `raid add` — manual item entry | MEDIUM | diff | EPIC-1-01, EPIC-2-02 |
| 16 | SPEC-EPIC-2-06 Malformed log detection | MEDIUM | diff | EPIC-2-01, EPIC-2-02 |
| 17 | SPEC-EPIC-2-07 No-delete enforcement | LOW | none | EPIC-2-01 |
| 18 | SPEC-EPIC-3-01 `raid flag` — stale items | LOW | none | EPIC-2-03 |
| 19 | SPEC-EPIC-3-02 `raid flag` — overdue items | LOW | none | EPIC-3-01 |
| 20 | SPEC-EPIC-3-03 `raid flag` — unowned items | LOW | none | EPIC-3-01 |
| 21 | SPEC-EPIC-3-04 `raid flag` — grouped output | LOW | none | EPIC-3-01, EPIC-3-02, EPIC-3-03 |
| 22 | SPEC-EPIC-4-01 `raid summary` — top risks and new this week | MEDIUM | diff | EPIC-3-01 |
| 23 | SPEC-EPIC-4-02 `raid summary` — overdue, unowned, needs-decision | LOW | none | EPIC-4-01, EPIC-3-04 |
| 24 | SPEC-EPIC-4-03 `raid summary` — output constraints ≤50 lines | MEDIUM | diff | EPIC-4-02 |
| 25 | SPEC-EPIC-5-05 Performance, portability, and coverage | LOW | none | EPIC-4-03 |

---

## What can run in parallel (waves)

Tasks in the same wave have all their dependencies in earlier waves. Stage 5 still builds one spec at a time in the order above; the waves show where the order is a choice, not a necessity.

| Wave | Tasks |
|------|-------|
| 1 | EPIC-1-01 |
| 2 | EPIC-5-01, EPIC-5-03, EPIC-1-02, EPIC-1-03, EPIC-2-01 |
| 3 | EPIC-5-04 (dep: 5-01), EPIC-2-02 (dep: 1-01, 1-03), EPIC-1-04 (dep: 1-01, 1-02), EPIC-2-07 (dep: 2-01), EPIC-1-05 (dep: 1-02, 1-03) |
| 4 | EPIC-2-03 (dep: 2-01, 2-02), EPIC-2-05 (dep: 1-01, 2-02), EPIC-2-06 (dep: 2-01, 2-02) |
| 5 | EPIC-5-02 (dep: 2-03), EPIC-2-04 (dep: 2-02, 2-03), EPIC-1-06 (dep: 1-01, 2-03), EPIC-3-01 (dep: 2-03) |
| 6 | EPIC-3-02 (dep: 3-01), EPIC-3-03 (dep: 3-01) |
| 7 | EPIC-3-04 (dep: 3-01, 3-02, 3-03), EPIC-4-01 (dep: 3-01) |
| 8 | EPIC-4-02 (dep: 4-01, 3-04) |
| 9 | EPIC-4-03 (dep: 4-02) |
| 10 | EPIC-5-05 (dep: 4-03) |

Tasks in the same wave that touch the same module should not be built simultaneously:
- `review.py`: EPIC-1-02, EPIC-1-03, EPIC-1-04
- `store.py`: EPIC-5-01, EPIC-5-02, EPIC-5-04, EPIC-2-03, EPIC-2-04
- `flagger.py`: EPIC-3-01, EPIC-3-02, EPIC-3-03, EPIC-3-04
- `summary.py`: EPIC-4-01, EPIC-4-02, EPIC-4-03

---

## Counts

- Tasks: 25 specs (HIGH 6, MEDIUM 13, LOW 6).
- Cycles: none. Every task depends only on tasks earlier in the order.
- LOW tier tasks with an open question: none.

---

## Diagram

```mermaid
flowchart TD
    E101["EPIC-1-01<br/>HIGH"]
    E501["EPIC-5-01<br/>HIGH"]
    E503["EPIC-5-03<br/>MEDIUM"]
    E504["EPIC-5-04<br/>HIGH"]
    E102["EPIC-1-02<br/>HIGH"]
    E103["EPIC-1-03<br/>MEDIUM"]
    E201["EPIC-2-01<br/>LOW"]
    E202["EPIC-2-02<br/>LOW"]
    E203["EPIC-2-03<br/>MEDIUM"]
    E502["EPIC-5-02<br/>HIGH"]
    E204["EPIC-2-04<br/>MEDIUM"]
    E104["EPIC-1-04<br/>MEDIUM"]
    E105["EPIC-1-05<br/>HIGH"]
    E106["EPIC-1-06<br/>MEDIUM"]
    E205["EPIC-2-05<br/>MEDIUM"]
    E206["EPIC-2-06<br/>MEDIUM"]
    E207["EPIC-2-07<br/>LOW"]
    E301["EPIC-3-01<br/>LOW"]
    E302["EPIC-3-02<br/>LOW"]
    E303["EPIC-3-03<br/>LOW"]
    E304["EPIC-3-04<br/>LOW"]
    E401["EPIC-4-01<br/>MEDIUM"]
    E402["EPIC-4-02<br/>LOW"]
    E403["EPIC-4-03<br/>MEDIUM"]
    E505["EPIC-5-05<br/>LOW"]

    E101 --> E501
    E101 --> E503
    E501 --> E504
    E101 --> E102
    E101 --> E103
    E101 --> E201
    E103 --> E202
    E101 --> E202
    E201 --> E203
    E202 --> E203
    E203 --> E502
    E202 --> E204
    E203 --> E204
    E101 --> E104
    E102 --> E104
    E102 --> E105
    E103 --> E105
    E101 --> E106
    E203 --> E106
    E101 --> E205
    E202 --> E205
    E201 --> E206
    E202 --> E206
    E201 --> E207
    E203 --> E301
    E301 --> E302
    E301 --> E303
    E301 --> E304
    E302 --> E304
    E303 --> E304
    E301 --> E401
    E304 --> E402
    E401 --> E402
    E402 --> E403
    E403 --> E505
```
