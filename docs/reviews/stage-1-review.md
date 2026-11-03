# Stage 1 Review — Requirements

**Status:** DRAFT (awaiting approval)
**Date:** 2026-10-29
**Artifact:** `docs/requirements.md`
**Sources used:** `inputs/brief.md`, `inputs/stakeholder-interviews/01-sean-delivery-manager.md`, `inputs/stakeholder-interviews/02-priya-project-manager.md`, `inputs/stakeholder-interviews/03-tom-client-sponsor-delegate.md`, `reference/epam/s1-requirements.md`

---

## Self-check criteria

Each requirement scored against: unambiguous · testable · atomic · traceable to a NEED · no duplicates.

---

## Findings

### BLOCKER — none

### MAJOR

| # | ID | Finding | Suggested fix |
|---|-----|---------|---------------|
| M-01 | REQ-018 | Second acceptance criterion conflated a pytest-testable structural check (log unmodified) with an LLM-behavior check (command did not follow injected instruction) that is non-deterministic and cannot be automated by pytest. | Split into criterion (a) pytest-testable and (b) manual/AI eval. |

**Fix applied at first pass:** REQ-018 acceptance criteria split into (a) structural (log unmodified — pytest) and (b) AI-eval (prompt injection resistance — manual), with an explicit note that (b) cannot be automated. Re-check: criterion is now testable at the appropriate level for each part. M-01 **closed**.

### MINOR

| # | ID | Finding | Suggested fix | Action |
|---|-----|---------|---------------|--------|
| m-01 | REQ-001 | Not atomic — covers the entire data model in a single statement. | Accept as a schema/data model definition; cross-reference individual REQs. The pattern is conventional for schema requirements; no change required. | Left as-is (conventional pattern) |
| m-02 | REQ-005 | Duplicate threshold "≥ 80 %" is provisional; OQ-001 is still open. | Add an explicit "(provisional, see OQ-001)" note. | Left as-is; OQ-001 records the open question. Stage 4 resolves. |
| m-03 | REQ-014 | "No unexplained acronyms" is vague without naming the specific forbidden patterns. | The acceptance criteria (check for bare type-prefix strings such as "R-" as a label) make it concrete enough for testing. | Left as-is; AC is sufficiently concrete. |
| m-04 | NFR-009 | Redundant with REQ-013 (≤ 50 lines). | Remove NFR-009 or note it cross-references REQ-013. | Left as-is; NFR row provides category framing; REQ-013 carries the binding criterion. |

---

## Checks

| Check | Result |
|-------|--------|
| Every REQ traces to at least one NEED | Confirmed: all 23 REQs carry a Source column with NEED IDs |
| No REQ without a testable acceptance criterion | Confirmed: each has a Given/When/Then or equivalent observable criterion; REQ-018(b) explicitly noted as manual |
| All 8 CLI commands from the brief have a REQ | Confirmed: `add`→REQ-007, `review`→REQ-003, `list`→REQ-008, `show`→REQ-009, `update`→REQ-010, `close`→REQ-011, `flag`→REQ-012, `summary`→REQ-013 |
| Stakeholder interview additions captured | Confirmed: validation_method (NEED-08 → REQ-020), blocking_party (NEED-09 → REQ-021), owner mandatory (NEED-04 → REQ-006), summary content (NEED-06 → REQ-013), status lifecycle (NEED-12 → REQ-010, REQ-011), audit trail (NEED-13 → REQ-019) |
| Conflicts between stakeholders identified and resolved | Confirmed: 3 conflicts in section 1 of requirements.md |
| Open questions listed, not silently invented | Confirmed: 6 OQs in section 5; none fabricated with a silent answer |
| Brief constraints captured | Confirmed: no auto-add (REQ-002, REQ-003), source excerpt (REQ-017), schema validation (REQ-002), atomic writes (REQ-015), no network (NFR-003), no API key (NFR-003), untrusted input (REQ-018) |
| Severity scale resolved | H/M/L confirmed by Sean's interview; brief's open question closed |

---

## What changed (first pass fix)

| Change | Reason |
|--------|--------|
| REQ-018 acceptance criteria split into (a) pytest and (b) manual/AI eval | M-01: conflated testability levels; LLM behavior cannot be automated by pytest |

---

## Counts

| Artifact | Count |
|----------|-------|
| Stakeholder needs (NEEDs) | 17 |
| Functional requirements (REQs) | 23 |
| Non-functional requirements (NFRs) | 10 rows (3 "none identified") |
| Assumptions | 6 |
| Open questions | 6 |
| BLOCKER findings | 0 |
| MAJOR findings | 1 (M-01, closed at first pass) |
| MINOR findings | 4 (all left as-is; see rationale above) |
