# Stage 2 Review — Epics and Stories

**Status:** DRAFT (awaiting approval)
**Date:** 2026-10-29
**Artifacts:** `docs/epics.md`, `docs/stories/EPIC-*.md` (25 files), `docs/traceability.md`
**Upstream:** `docs/requirements.md` (23 REQs, 10 NFRs, approved 2026-10-29)

---

## Coverage check

| Check | Result |
|-------|--------|
| Every Must REQ maps to ≥1 story | Confirmed: REQ-001 to REQ-023 all appear in traceability.md |
| Every Should REQ maps to ≥1 story | Confirmed: REQ-007, REQ-014, REQ-020, REQ-021 each mapped |
| Every NFR maps to ≥1 story or is noted as Stage 6 | Confirmed: NFR-006 explicitly noted as Stage 6 walkthrough |
| No orphan epics or stories | Confirmed: all 25 stories cite parent epic and at least one REQ/NFR |
| All 8 CLI commands have a story | Confirmed: `review`→1-01/1-02, `list`→2-01, `show`→2-02, `update`→2-03, `close`→2-04, `flag`→3-01…3-04, `summary`→4-01…4-03, `add`→2-05 |
| Extraction command covered | Confirmed: EPIC-1-05 (REQ-018) |
| Open questions resolved | Confirmed: OQ-001 to OQ-004, ASS-02, ASS-06 all resolved in epics.md |

---

## INVEST check (per story)

Each story scored: Independent · Negotiable · Valuable · Estimable · Small · Testable.

| Story | I | N | V | E | S | T | Notes |
|-------|---|---|---|---|---|---|-------|
| EPIC-1-01 | ✓ | ✓ | ✓ | ✓ | M | ✓ | Size M is justified: thin slice builds entire E2E path |
| EPIC-1-02 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-1-03 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-1-04 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-1-05 | ~ | ✓ | ✓ | ✓ | M | ~T | Size M justified (Claude Code command + fixture). Criterion 5 manual only — noted explicitly |
| EPIC-1-06 | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Light dependency on EPIC-2-03 (update command) |
| EPIC-2-01 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-2-02 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-2-03 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-2-04 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-2-05 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-2-06 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-2-07 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-3-01 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-3-02 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-3-03 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-3-04 | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Depends on 3-01/3-02/3-03; independence is limited by design (assembles prior stories) |
| EPIC-4-01 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-4-02 | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Depends on EPIC-4-01 for summary structure |
| EPIC-4-03 | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Depends on EPIC-4-02; independence limited by design |
| EPIC-5-01 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-5-02 | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Depends on EPIC-2-03 for history entries to exist |
| EPIC-5-03 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-5-04 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| EPIC-5-05 | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Depends on full build; intentionally last |

~: limited independence due to deliberate sequencing (assembler/last stories); this is expected and acceptable for a sequential build.

---

## Findings

### BLOCKER — none

### MAJOR — none

### MINOR

| # | Story | Finding | Action |
|---|-------|---------|--------|
| m-01 | EPIC-1-05 | Criterion 5 (prompt injection resistance) is manual-only; if this story is used as a go/no-go gate for Stage 5, the manual step could be skipped. | Document in EPIC-1-05 notes (done); Stage 5 spec must call it out explicitly. Left as-is. |
| m-02 | EPIC-3-03 | Unowned items cannot normally enter the log via the CLI (REQ-006 blocks them), so the test fixture for this story requires direct file editing. | Already noted in EPIC-3-03 notes. This is intentional — the flag is a safety net. Left as-is. |
| m-03 | EPIC-2-07 | The dependency on EPIC-2-01 is for CLI structure; this story could in principle be built in EPIC-1-01 since the CLI is first defined there. | Build order is fine at 17; no functional risk. Left as-is. |

---

## First story delivers an end-to-end thin slice

EPIC-1-01 covers the complete path: fixture `pending.json` → `raid review` (accept) → `raid-log.json` written → `raid list` shows items. This is verified by ACs 1 and 2 of the story.

---

## Sequence check

Stories can be built in the listed order (1–25) without forward dependencies. The first story (EPIC-1-01) requires nothing already built. EPIC-5 safety stories (2–4) harden the code written in story 1 before story 5 adds more writes.

---

## Counts

| Artifact | Count |
|----------|-------|
| Epics | 5 |
| Stories total | 25 |
| Stories size M | 2 (EPIC-1-01, EPIC-1-05) |
| Stories size S | 23 |
| REQs fully covered | 23 of 23 |
| NFRs covered by story | 9 of 10 (NFR-006 is Stage 6 walkthrough) |
| OQs/ASS resolved in Stage 2 | 6 (OQ-001, OQ-002, OQ-003, OQ-004, ASS-02, ASS-06) |
| BLOCKER findings | 0 |
| MAJOR findings | 0 |
| MINOR findings | 3 (all left as-is) |
