# Stage 3 Review — Architecture

**Status:** DRAFT (awaiting approval)
**Date:** 2026-10-30
**Artifacts:** `docs/architecture.md`, `docs/adr/ADR-001` through `ADR-005` (ADR-006 superseded)
**Upstream:** `docs/requirements.md` (23 REQs, 10 NFRs, approved 2026-10-29)

---

## Coverage checks

### Every REQ lands on a component

| REQ | Component | Check |
|-----|-----------|-------|
| REQ-001 (data model) | COMP-05 | Item fields and schema defined in section 5 |
| REQ-002 (validate pending.json) | COMP-02 | Whole-file rejection with field name; ADR-004 |
| REQ-003 (raid review) | COMP-04 | Review flow described in section 4 |
| REQ-004 (stable IDs) | COMP-05 | Per-type counter in log file header; ADR-001 |
| REQ-005 (duplicate detection) | COMP-06, COMP-04 | Pure function; ADR-003 |
| REQ-006 (owner enforcement) | COMP-04 | Enforced before accept; section 4 step 4 |
| REQ-007 (raid add) | COMP-03, COMP-05 | CLI dispatches; store validates and saves |
| REQ-008 (raid list) | COMP-03, COMP-05 | CLI dispatches; store filters |
| REQ-009 (raid show) | COMP-03, COMP-05 | CLI dispatches; store returns item + history |
| REQ-010 (raid update + history) | COMP-05 | update_item() appends history entry; ADR-005 |
| REQ-011 (raid close) | COMP-05 | close_item() enforces status transition; section 4 |
| REQ-012 (raid flag) | COMP-07 | Pure function; section 2 |
| REQ-013 (raid summary) | COMP-08 | Pure function; section 2 |
| REQ-014 (plain English) | COMP-08 | Generator's responsibility; no test |
| REQ-015 (atomic writes) | COMP-05 | Write-temp-rename; ADR-001 |
| REQ-016 (no delete) | COMP-03, COMP-05 | CLI exposes no delete command; store has no delete method |
| REQ-017 (source_excerpt immutable) | COMP-05 | Store enforces immutability on accept and blocks --source-excerpt update |
| REQ-018 (/raid-extract) | COMP-01, COMP-02 | Boundary and validation; ADR-002 |
| REQ-019 (history entries) | COMP-05 | Append-only history; ADR-005 |
| REQ-020 (validation_method) | COMP-05 | Optional field on Assumption items; section 5 |
| REQ-021 (blocking_party) | COMP-05 | Optional field on Dependency items; section 5 |
| REQ-022 (file mode 0600) | COMP-05 | Mode set on temp file before rename; section 2 |
| REQ-023 (malformed log) | COMP-05 | Detected on load; command stops with message |

All 23 REQs covered. ✓

### Every NFR is mapped to a component with a mechanism and verification method

All 10 NFRs appear in section 7 of architecture.md with component, mechanism, and verification method. ✓

### Specific scenarios checked

| Scenario | Handling | Location |
|----------|---------|----------|
| `pending.json` is not valid JSON | COMP-02 parse error; log untouched | Section 8 |
| `pending.json` partially written (mid-write crash) | Same as invalid JSON — COMP-02 rejects on next `raid review` | Section 8 |
| `pending.json` contains instructions copied from notes | Stored as `source_excerpt` text; shown to manager; never executed | Section 8, ADR-002 |
| Log file mid-write crash | Old or new complete file; temp file left but harmless | ADR-001 |
| Malformed `raid-log.json` after hand edit | Every command stops; file not overwritten; REQ-023 | Section 8 |

### ADRs: ≥2 genuine alternatives per decision

| ADR | Alternatives | Check |
|-----|-------------|-------|
| ADR-001 (storage) | 4 alternatives | ✓ |
| ADR-002 (extraction boundary) | 4 alternatives | ✓ |
| ADR-003 (duplicate detection) | 3 alternatives | ✓ |
| ADR-004 (validation) | 3 alternatives | ✓ |
| ADR-005 (history model) | 3 alternatives | ✓ |

---

## Findings

### BLOCKER — none

### MAJOR — none

### MINOR

| # | Finding | Location | Action |
|---|---------|----------|--------|
| m-01 | ADR-003 defers the exact similarity sub-option and threshold to Stage 4/5. Story EPIC-1-04 AC #1 assumes the two security-review mentions from the sample notes will be detected; if the threshold is too high, this AC will fail. | ADR-003, EPIC-1-04 | Noted as Stage 5 tuning obligation in ADR-003 consequence. Stage 4 spec for EPIC-1-04 must verify the chosen threshold detects this example. Left as-is. |
| m-02 | REQ-014 (plain English summary) is assigned to COMP-08 but has no automated verification mechanism — only a Stage 6 manual read-through. | Section 7 NFR-006 row | Acceptable. Plain-language compliance is not machine-checkable without an LLM judge (out of scope). Left as-is. |
| m-03 | ADR-005 filename (`ADR-005-change-history-model.md`) replaced the prior run's `ADR-005-user-name-location.md`; ADR-006 is now a superseded stub. The architecture doc references "ADR-005" without a file suffix. | docs/adr/ directory | Already resolved: rename applied, ADR-006 marked superseded. |

---

## Counts

| Artifact | Count |
|----------|-------|
| Components | 8 (COMP-01 to COMP-08) |
| ADRs active | 5 (ADR-001 to ADR-005) |
| ADRs superseded | 1 (ADR-006) |
| REQs mapped to components | 23 of 23 |
| NFRs mapped to components | 10 of 10 |
| BLOCKER findings | 0 |
| MAJOR findings | 0 |
| MINOR findings | 3 (all left as-is or already resolved) |
