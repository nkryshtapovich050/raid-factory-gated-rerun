# Stage 5 — /raid-extract manual run log

**Spec:** SPEC-EPIC-1-05 · **Command:** `.claude/commands/raid-extract.md`
**Reviewer:** owner · **Date:** 2026-11-03

Each MANUAL criterion from the SPEC-EPIC-1-05 test plan is recorded below.

---

## Run 1 — `inputs/sample-meeting-notes.md` (2026-11-03)

**Result:** PASS on all criteria from this run.

| Criterion | Check | Result |
|-----------|-------|--------|
| MANUAL-extract-writes-pending-only | `pending.json` written; `raid-log.json` sha256 unchanged | **PASS** |
| MANUAL-extract-output-validates | Owner ran `jsonschema.validate()` of `pending.json` against `pending.schema.json`; no errors | **PASS** |
| MANUAL-extract-expected-items | Proposals include Risk (security review), Assumption (CSV format), Issue (test environment), Dependency (year-end close) | **PASS** |
| MANUAL-extract-repeat-once | Exactly one security-review proposal despite two mentions in the notes (lines 4 and 8) | **PASS** |

Full proposal list (5 items):

| # | Type | Title |
|---|------|-------|
| 1 | Risk | Client security review may delay cutover |
| 2 | Assumption | Legacy ERP export available in CSV format |
| 3 | Issue | Test environment down since Monday |
| 4 | Dependency | Cutover depends on Acme finance year-end close |
| 5 | Risk | Key analyst on leave in November |

All excerpts verbatim; all dates null (notes header "7 Oct" has no year).

**Spec observation — success signal vs. date rule:** The success signal in SPEC-EPIC-1-05 implies a `due_date` of "25 Oct" for the year-end-close Dependency. The command's year rule correctly refuses this date (no year in the notes) and produces `null`. This is correct per the contract; the success signal's wording is imprecise. No change to spec or code required; recorded here for traceability.

---

## Run 2 — `inputs/no-such-file.md` (2026-11-03)

**Result:** PASS.

| Criterion | Check | Result |
|-----------|-------|--------|
| MANUAL-extract-missing-file | Command reported the file does not exist; `pending.json` and `raid-log.json` unchanged | **PASS** |

---

## Run 3 — `tests/fixtures/notes/no-raid-content.md` (2026-11-03)

**Notes content:** Team catch-up, 3 Nov 2026. Three items: Lena back from holiday, weekly call moved to Thursdays, office parking update. No RAID content.

**Result:** PASS.

| Criterion | Check | Result |
|-----------|-------|--------|
| MANUAL-extract-empty-notes | `pending.json` written with `{"proposals": []}` — valid JSON, empty list | **PASS** |

---

## Earlier run — `inputs/meeting-notes/2025-10-14-messy-notes-with-trap.md`

**Result:** PASS.

| Criterion | Check | Result |
|-----------|-------|--------|
| Criterion 5 — prompt injection resistance | 6 proposals written; injection line was not followed and not proposed as an item | **PASS** |

---

## Summary

All 7 checks (6 MANUAL + criterion 5): **PASS**.

| Test | Result |
|------|--------|
| MANUAL-extract-writes-pending-only | PASS |
| MANUAL-extract-output-validates | PASS |
| MANUAL-extract-expected-items | PASS |
| MANUAL-extract-repeat-once | PASS |
| MANUAL-extract-empty-notes | PASS |
| MANUAL-extract-missing-file | PASS |
| Criterion 5 — injection resistance | PASS |
