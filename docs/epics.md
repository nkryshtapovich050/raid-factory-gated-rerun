# RAID Log Manager — Epics

_Stage 2 · Upstream: `docs/requirements.md` (approved 2026-10-29)_

Five epics, 25 stories. Build order: EPIC-1 thin slice first, EPIC-5 foundations interleaved, EPIC-2–4 build on top.

---

## EPIC-1 — Extraction & Review

**Goal:** Notes become proposals in `pending.json`; only proposals the manager accepts in `raid review` enter the log.

**REQs covered:** REQ-001 (core + type-specific fields), REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-017, REQ-018, REQ-020, REQ-021

**Sequence rationale:** First epic. EPIC-1-01 is the end-to-end thin slice (fixture proposals → review → log → list) that every other story depends on. The `/raid-extract` slash command (EPIC-1-05) comes after the schema is settled.

| Story | Title | Size | Build order |
|-------|-------|------|-------------|
| EPIC-1-01 | Validate pending.json and accept proposals into the log (thin slice) | M | 1 |
| EPIC-1-02 | Reject and edit proposals; enforce owner before acceptance | S | 5 |
| EPIC-1-03 | Source excerpt stored and immutable | S | 6 |
| EPIC-1-04 | Duplicate detection during review | S | 12 |
| EPIC-1-05 | `/raid-extract` slash command | M | 13 |
| EPIC-1-06 | Type-specific fields: validation_method and blocking_party | S | 14 |

---

## EPIC-5 — Data Safety & Reliability

**Goal:** The log survives crashes, stays local, keeps history, and files are private.

**REQs / NFRs covered:** REQ-015, REQ-022, REQ-019, NFR-001, NFR-002, NFR-003, NFR-004, NFR-005, NFR-007, NFR-008, NFR-010

**Sequence rationale:** Second, interleaved with EPIC-1. Atomic writes (EPIC-5-01), no-network guard (EPIC-5-03), and file permissions (EPIC-5-04) go in immediately after the thin slice so every later story is safe from the start.

| Story | Title | Size | Build order |
|-------|-------|------|-------------|
| EPIC-5-01 | Atomic writes — crash safety | S | 2 |
| EPIC-5-03 | No network calls and no API key | S | 3 |
| EPIC-5-04 | File permissions: data files created 0600 on POSIX | S | 4 |
| EPIC-5-02 | History immutability and log integrity | S | 10 |
| EPIC-5-05 | Performance (500 items, <2 s) and portability (Python 3.12 + 3.13) | S | 25 |

---

## EPIC-2 — Log Management

**Goal:** All commands for viewing, updating, closing, and manually adding items; complete change history.

**REQs covered:** REQ-007, REQ-008, REQ-009, REQ-010, REQ-011, REQ-016, REQ-019, REQ-023

**Sequence rationale:** Third. Requires items in the log (EPIC-1-01). EPIC-5-02 history is needed before EPIC-2-02 show can display it fully.

| Story | Title | Size | Build order |
|-------|-------|------|-------------|
| EPIC-2-01 | `raid list` with type / owner / status / severity filters | S | 7 |
| EPIC-2-02 | `raid show` — all fields and full history | S | 8 |
| EPIC-2-03 | `raid update` — edit fields and append history | S | 9 |
| EPIC-2-04 | `raid close` — status lifecycle and mandatory close reason | S | 11 |
| EPIC-2-05 | `raid add` — manual item entry without pending.json | S | 15 |
| EPIC-2-06 | Malformed log detection on read commands | S | 16 |
| EPIC-2-07 | No-delete enforcement | S | 17 |

---

## EPIC-3 — Flags & Alerts

**Goal:** Stale, overdue, and unowned items are surfaced by a single command.

**REQs covered:** REQ-012

**Sequence rationale:** Fourth. Needs `last_updated` from EPIC-2-03 (updates) and `due_date` from the data model.

| Story | Title | Size | Build order |
|-------|-------|------|-------------|
| EPIC-3-01 | `raid flag` — stale items (not updated in 14+ days) | S | 18 |
| EPIC-3-02 | `raid flag` — overdue items (past due_date, not Closed) | S | 19 |
| EPIC-3-03 | `raid flag` — unowned items | S | 20 |
| EPIC-3-04 | `raid flag` — grouped output and no-flags message | S | 21 |

---

## EPIC-4 — Weekly Summary

**Goal:** One command produces a short markdown RAID summary the manager can forward to the client sponsor.

**REQs / NFRs covered:** REQ-013, REQ-014, NFR-009

**Sequence rationale:** Last. Reuses the flag logic from EPIC-3. Story order: core content, additional sections, format constraints.

| Story | Title | Size | Build order |
|-------|-------|------|-------------|
| EPIC-4-01 | `raid summary` — top risks by severity and new-this-week section | S | 22 |
| EPIC-4-02 | `raid summary` — overdue, unowned, and needs-decision sections | S | 23 |
| EPIC-4-03 | `raid summary` — output constraints: ≤50 lines, plain English, valid markdown | S | 24 |

---

## Build order (full sequence)

| # | Story | Depends on |
|---|-------|-----------|
| 1 | EPIC-1-01 Validate pending.json and accept proposals (thin slice) | — |
| 2 | EPIC-5-01 Atomic writes — crash safety | EPIC-1-01 |
| 3 | EPIC-5-03 No network calls and no API key | EPIC-1-01 |
| 4 | EPIC-5-04 File permissions 0600 on POSIX | EPIC-1-01 |
| 5 | EPIC-1-02 Reject and edit proposals; enforce owner | EPIC-1-01 |
| 6 | EPIC-1-03 Source excerpt stored and immutable | EPIC-1-01 |
| 7 | EPIC-2-01 `raid list` with filters | EPIC-1-01 |
| 8 | EPIC-2-02 `raid show` — all fields and history | EPIC-1-01, EPIC-1-03 |
| 9 | EPIC-2-03 `raid update` — edit fields and history | EPIC-2-01, EPIC-2-02 |
| 10 | EPIC-5-02 History immutability and log integrity | EPIC-2-03 |
| 11 | EPIC-2-04 `raid close` — status lifecycle | EPIC-2-02, EPIC-2-03 |
| 12 | EPIC-1-04 Duplicate detection during review | EPIC-1-01, EPIC-1-02 |
| 13 | EPIC-1-05 `/raid-extract` slash command | EPIC-1-02, EPIC-1-03 |
| 14 | EPIC-1-06 Type-specific fields | EPIC-1-01, EPIC-2-03 |
| 15 | EPIC-2-05 `raid add` | EPIC-1-01, EPIC-2-02 |
| 16 | EPIC-2-06 Malformed log detection | EPIC-2-01, EPIC-2-02 |
| 17 | EPIC-2-07 No-delete enforcement | EPIC-2-01 |
| 18 | EPIC-3-01 `raid flag` — stale items | EPIC-2-03 |
| 19 | EPIC-3-02 `raid flag` — overdue items | EPIC-3-01 |
| 20 | EPIC-3-03 `raid flag` — unowned items | EPIC-3-01 |
| 21 | EPIC-3-04 `raid flag` — grouped output | EPIC-3-01, EPIC-3-02, EPIC-3-03 |
| 22 | EPIC-4-01 `raid summary` — top risks and new this week | EPIC-3-01 |
| 23 | EPIC-4-02 `raid summary` — overdue, unowned, needs-decision | EPIC-4-01, EPIC-3-04 |
| 24 | EPIC-4-03 `raid summary` — output constraints | EPIC-4-02 |
| 25 | EPIC-5-05 Performance, portability, and coverage | EPIC-4-03 |

---

## Open questions resolved in Stage 2

| ID | Question | Resolved answer | Affects |
|----|----------|----------------|---------|
| OQ-001 | Duplicate detection algorithm and threshold | Python `difflib.SequenceMatcher` ratio ≥ 0.80, same type | EPIC-1-04 |
| OQ-002 | `raid add` interactivity | Interactive prompts for mandatory fields not given as flags | EPIC-2-05 |
| OQ-003 | "Items needing a decision" in summary | Items with status Open or Mitigating that appear in `raid flag` (unowned, overdue, or stale) | EPIC-4-02 |
| OQ-004 | Assumption validation: free-text or structured? | Free-text `validation_method` only for v1 | EPIC-1-06 |
| ASS-02 | "New this week" = 7 calendar days? | Confirmed: `raised_date` within the last 7 calendar days | EPIC-4-01 |
| ASS-06 | source_excerpt for manual add | `"manually added"` (literal string) | EPIC-2-05 |
| owner filter | Exact match or partial? | Exact match, case-insensitive | EPIC-2-01 |
| overdue boundary | Strictly before today or including today? | Strictly before today | EPIC-3-02 |

## Not mapped to a story

| ID | Why |
|----|-----|
| NFR-006 | Usability (<5 min/week): verified by timed walkthrough at Stage 6, not a pytest test |
