# EPIC-1-06 — Type-specific fields: validation_method and blocking_party

**Epic:** EPIC-1 Extraction & Review · **Covers:** REQ-020, REQ-021, REQ-001 (type-specific fields) · **Size:** S · **Build order:** 14 of 25
**Depends on:** EPIC-1-01, EPIC-2-03 (update command)

**Story:** As a delivery manager, I want every assumption to say how it will be checked and every dependency to say who we are waiting on, so that they do not sit in the log forever without action.

## Acceptance criteria

1. Given Assumption A-001 "Legacy ERP export will be available in CSV format", when `raid update A-001 --validation-method "Confirm format with ERP vendor by 15 Nov 2026"`, then `raid show A-001` displays `validation_method: "Confirm format with ERP vendor by 15 Nov 2026"`.

2. Given Dependency D-001 "Cutover depends on Acme finance year-end close", when `raid update D-001 --blocking-party "Acme Finance Team"`, then `raid show D-001` displays `blocking_party: "Acme Finance Team"`.

3. Given Risk R-001, when `raid update R-001 --validation-method "..."` is run, then the command exits with code 1 with a message that `--validation-method` is only valid for Assumption items.

4. Given Risk R-001, when `raid update R-001 --blocking-party "..."` is run, then the command exits with code 1 with a message that `--blocking-party` is only valid for Dependency items.

5. Given Assumption A-001 with no `validation_method` set, when `raid show A-001` is run, then the `validation_method` field is shown as absent or empty; the item is a valid log entry.

## Notes

Both fields are optional (REQ-020, REQ-021). The free-text `validation_method` replaces the need for a structured validation due date (OQ-004 resolved). Each `raid update` call in criteria 1 and 2 appends a history entry (REQ-019, tested via EPIC-5-02).
