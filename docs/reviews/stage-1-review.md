# Stage 1 Self-Check Review

_Reviewer: Stage 1 automated self-check. Date: 2026-11-20._

---

## Scoring: each requirement against quality criteria

Criteria: **U** = Unambiguous (one interpretation) · **T** = Testable (observable AC) · **A** = Atomic (one thing) · **TR** = Traceable to a NEED · **ND** = No duplicate

| ID | U | T | A | TR | ND | Finding severity | Note |
|---|---|---|---|---|---|---|---|
| REQ-001 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-002 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-003 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-004 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-005 | ✓ | ✓ | ⚠ | ✓ | ✓ | MINOR (fixed) | Schema definition is intentionally broad; `changed_date` ISO-8601 format and `client_action` field added in fix pass |
| REQ-006 | ✓ | ✓ | ✓ | ✓ | ✓ | MAJOR (fixed) | Priority upgraded Should → Must; NEED-09 added as source (see F-009) |
| REQ-007 | ⚠ | ✓ | ✓ | ✓ | ✓ | MINOR | Similarity algorithm unspecified; threshold (80%) is testable but library choice is left to Stage 4 |
| REQ-008 | ✓ | ✓ | ⚠ | ✓ | ✓ | — | Covers three flag conditions; logically related, acceptable as one requirement |
| REQ-009 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-010 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-011 | ✓ | ✓ | ✓ | ✓ | ✓ | MINOR | Behavior when calling `raid update` on a Closed item is unspecified; captured as OQ-07 |
| REQ-012 | ⚠ | ⚠ | ✓ | ✓ | ✓ | MAJOR (fixed) | "Items requiring client action" was undefined — no field identified them. Fixed by adding `client_action` boolean to REQ-005 and referencing it in REQ-012 |
| REQ-013 | ✓ | ✓ | ⚠ | ✓ | ✓ | — | Covers `raid list` and `raid show` together; acceptable as the read-access requirement |
| REQ-014 | ✓ | ✓ | ✓ | ✓ | ✓ | — | |
| REQ-015 | ✓ | ✓ | ✓ | ✓ | ✓ | MAJOR (fixed) | Was traced to NEED-12 (no network calls) — wrong NEED. Now traces to NEED-13 (log integrity). See F-008. |
| REQ-016 | ✓ | ✓ | ✓ | ✓ | ✓ | MAJOR (fixed) | Was traced to NEED-12 (no network calls) — wrong NEED. Now traces to NEED-14 (untrusted input). See F-008. |
| REQ-017 | ✓ | ✓ | ✓ | ✓ | ✓ | — | Complements REQ-008; no duplicate |

---

## Findings

### MAJOR findings (must fix before approval)

| Ref | ID | Finding | Fix applied |
|---|---|---|---|
| F-001 | REQ-012 | "Items requiring client action" in section 5 of the summary had no defined data model backing — it was unclear how the system would identify such items. The requirement was untestable as written. | **Fixed:** Added `client_action` boolean field (default `false`) to REQ-005's data schema. Updated REQ-012 to specify "items where `client_action=true`". Updated REQ-005 NEED sources to include NEED-09. Added `client_action` to REQ-005 acceptance criteria. |

### MAJOR findings added in second-pass review (human-identified)

| Ref | ID | Finding | Fix applied |
|---|---|---|---|
| F-007 | Section 5 | Out-of-scope section included a PDF line not present in `inputs/brief.md`. The brief's non-goals are "Jira/Teams/email integrations, logins/multi-user, multi-project dashboards, web UI, notifications" — no mention of PDF. The PDF preference belongs only in ASM-04. Additionally, ASM-04 incorrectly claimed PDF conflicts with NFR-003/NFR-006; that is a design inference, not a source-backed fact. | **Fixed:** Section 5 now copies the brief's non-goals verbatim. PDF line removed from Section 5. ASM-04 rewritten: source is Tom Brennan interview (03) only; NFR conflict claim removed. |
| F-008 | REQ-015, REQ-016 | Both requirements cited NEED-12 ("no network calls; no credentials") as their source. NEED-12 does not cover log integrity (REQ-015) or untrusted input safety (REQ-016). Citing NEED-12 for these was a stretch that obscured traceability. | **Fixed:** Added NEED-13 ("log file must survive a crash mid-write") and NEED-14 ("notes files treated as untrusted input") to the Needs table, both sourced directly from brief constraint text. REQ-015 now traces to NEED-13; REQ-016 traces to NEED-14. |
| F-009 | REQ-006, REQ-012 | REQ-012 is Must and its section 4 ("blocked items and who is blocking, drawn from `waiting_on` field") depends on the `waiting_on` field defined in REQ-006. REQ-006 was Should, creating a priority conflict: a Must requirement had a functional dependency on a Should. If REQ-006 were deferred, REQ-012 section 4 would be incomplete. | **Fixed:** REQ-006 upgraded to Must. NEED-09 added as an additional source for REQ-006 (Tom's explicit need: "what is blocked and by whom"). Justified by NEED-11 (Sean follow-up: "Dependencies should say who we are waiting on") and NEED-09 (Tom: "what is blocked and by whom"). |

### MINOR findings (noted; no blocking impact)

| Ref | ID | Finding | Action |
|---|---|---|---|
| F-002 | REQ-005 | `changed_date` in `change_history` did not explicitly state ISO-8601 format, creating an inconsistency with the other date fields. | **Fixed inline:** Added "ISO-8601" to `changed_date` definition and all date fields in REQ-005. |
| F-003 | REQ-007 | The fuzzy similarity algorithm is not specified (only the 80% threshold). Two implementations could both satisfy the requirement but behave differently on edge cases. | **Deferred to Stage 4:** Stage 4 specs shall pin the library (e.g. `difflib.SequenceMatcher`) and test fixture. |
| F-004 | REQ-011 | The behavior when `raid update` is called on a Closed item is unspecified. | **Captured as OQ-07** in the requirements document. No change to REQ-011 text pending a human decision. |
| F-005 | REQ-016 | The requirement applies to the Claude Code command, not the Python CLI. This must be clearly communicated to whoever writes the test plan. | Noted in the requirement statement; test plan in Stage 4 must address the command layer. |

---

## Post-fix re-check

After applying all MAJOR fixes (F-001, F-007, F-008, F-009) and inline MINOR fixes (F-002):

- REQ-005: `client_action` boolean added; all date fields specify ISO-8601. ✓
- REQ-006: Priority → Must; NEED-09 added as source. ✓
- REQ-012: Section 5 references `client_action=true`; section 4 dependency on `waiting_on` now backed by a Must requirement. ✓
- REQ-015: Sources NEED-13 (log integrity). ✓
- REQ-016: Sources NEED-14 (untrusted input). ✓
- Section 5 (Out of Scope): verbatim copy from brief; PDF line removed. ✓
- ASM-04: source is Tom's interview only; NFR conflict claim removed. ✓

No MAJOR or BLOCKER findings remain. Three MINOR findings remain open (F-003 deferred to Stage 4, F-004 captured as OQ-07, F-005 informational).

---

## Stakeholder conflicts noted

| Conflict | Stakeholders | Resolution |
|---|---|---|
| Summary format: Tom mentioned PDF or markdown; brief lists markdown only | Tom vs brief | Markdown only in v1 (ASM-04). PDF deferred. |
| Notifications: brief mentions flagging; Priya explicitly does not want email notifications | Priya vs any notification design | No active notifications in v1 (aligns with brief non-goals). Flags are passive CLI output only. |
| Severity scale: brief had it as an open question | Sean vs brief | Resolved: High/Medium/Low (ASM-01). |

---

## Needs coverage check

All 14 NEEDs are covered by at least one functional or NFR requirement:

| NEED | Covered by |
|---|---|
| NEED-01 | REQ-001, REQ-014 |
| NEED-02 | REQ-001, REQ-002, REQ-003 |
| NEED-03 | REQ-012 |
| NEED-04 | REQ-005, REQ-013 |
| NEED-05 | REQ-007 |
| NEED-06 | REQ-009, REQ-013 |
| NEED-07 | REQ-008, REQ-011, REQ-017 |
| NEED-08 | REQ-004, REQ-005, REQ-010 |
| NEED-09 | REQ-005, REQ-006, REQ-012 |
| NEED-10 | REQ-004, REQ-005, REQ-011, NFR-004 |
| NEED-11 | REQ-006 |
| NEED-12 | NFR-003 |
| NEED-13 | REQ-015, NFR-002 |
| NEED-14 | REQ-016 |
