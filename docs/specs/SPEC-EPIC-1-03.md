# SPEC-EPIC-1-03 — Type-specific fields: validation method and waiting-on

**Story:** EPIC-1-03
**Covers:** REQ-006

## Why

Extend `raid review` so that Assumption proposals prompt for `validation_method` and Dependency proposals prompt for `waiting_on`, making every accepted item of those types immediately actionable (REQ-006).

## Capabilities

- **COMP-04** (`src/raid/review.py`): after the standard accept/edit step, if `type == "Assumption"` prompt "Validation method (how will this be checked)? [leave blank to skip]"; if `type == "Dependency"` prompt "Waiting on (who/what)? [leave blank to skip]". Empty string is a valid answer.

- **COMP-06** (`src/raid/store.py`): stores `validation_method` (string, Assumption items only) and `waiting_on` (string, Dependency items only) alongside the common fields. Items of other types carry neither field.

## Constraints

- Both fields accept empty string — REQ-006
- Risk and Issue items receive no additional prompts — REQ-006
- Stored fields are visible via `raid show <id>` — relies on SPEC-EPIC-2-01

## Non-goals

- Validating the content of `validation_method`
- Requiring `waiting_on` to be non-empty before acceptance
- Display formatting of these fields (covered by SPEC-EPIC-2-01)

## Success signal

Accepting an Assumption with `validation_method="Confirm format with vendor by 2026-10-15"` stores that value; `raid show A-001` displays it. Accepting a Dependency with `waiting_on="Acme Finance Team"` stores that value. Accepting a Risk shows no extra prompt.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_review_assumption_prompts_validation_method | Accept Assumption → validation_method prompt shown | happy |
| T02 | test_review_assumption_stores_validation_method | Provide validation_method text → stored in item | happy |
| T03 | test_review_assumption_empty_validation_method_ok | Leave validation_method blank → stored as "" without error | edge |
| T04 | test_review_dependency_prompts_waiting_on | Accept Dependency → waiting_on prompt shown | happy |
| T05 | test_review_dependency_stores_waiting_on | Provide waiting_on text → stored in item | happy |
| T06 | test_review_risk_no_extra_prompt | Accept Risk → no extra prompt after standard accept | edge |
| T07 | test_review_issue_no_extra_prompt | Accept Issue → no extra prompt | edge |

**Test data:** `tests/fixtures/pending_all_types.json` (one proposal of each type).

## Definition of done

- [ ] All tests listed above pass
- [ ] `pytest --cov` ≥80% for new COMP-04 / COMP-06 code paths
- [ ] `raid show` correctly displays both fields (manual check against SPEC-EPIC-2-01)
