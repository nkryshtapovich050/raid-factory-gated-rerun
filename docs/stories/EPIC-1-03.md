# EPIC-1-03 — Type-specific fields: validation method and waiting-on

**Story:** As a delivery manager, I want Assumption proposals to prompt me for a validation method and Dependency proposals to prompt me for who we are waiting on, so that every accepted item of those types is immediately actionable.

**Parent epic:** EPIC-1

**Covers:** REQ-006

**Size:** S

**Dependencies:** EPIC-1-02

---

## Acceptance criteria

**AC1 — Assumption: validation_method stored**
Given `pending.json` contains an Assumption proposal (e.g. "Legacy ERP export will be in CSV format"),
when the user accepts it in `raid review` and enters "Confirm format with vendor by 2026-10-15" as the validation method,
then the stored item has `type="Assumption"` and `validation_method="Confirm format with vendor by 2026-10-15"`.

**AC2 — Assumption: empty validation_method accepted**
Given the user accepts the Assumption proposal without entering a validation method,
then the stored item has `validation_method=""` and is stored without error.

**AC3 — Dependency: waiting_on stored**
Given `pending.json` contains a Dependency proposal (e.g. "Cutover depends on Acme finance year-end close"),
when the user accepts it and enters "Acme Finance Team" as the waiting-on party,
then the stored item has `type="Dependency"` and `waiting_on="Acme Finance Team"`.

**AC4 — Dependency: empty waiting_on accepted**
Given the user accepts the Dependency proposal without entering a waiting-on party,
then the stored item has `waiting_on=""` and is stored without error.

**AC5 — Non-special types: no extra prompt**
Given a Risk or Issue proposal,
when the user accepts it in `raid review`,
then no prompt for `validation_method` or `waiting_on` is shown.
