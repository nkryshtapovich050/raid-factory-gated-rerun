# ADR-003: Duplicates are found by a rule-based title-similarity check in the CLI

**Status:** Accepted (2026-10-30, with the approval of stage 3)
**Owner:** Project owner · **Date:** 2026-10-30
**Driven by:** REQ-005; NEED-05; OQ-001 (resolved in Stage 2: rule-based, stdlib, pure function)
**Review trigger:** Stage 5 tuning on the test-notes fixture shows the rule misses too many real duplicates or raises too many false ones.

## Context

Sean's main complaint is the same risk appearing three times. REQ-005 requires: same type plus a similar title → show the match, let the manager decide. The open choice is how "similar" is measured. The check must be deterministic (testable with exact assertions), offline, and needs no new library.

## Alternatives considered

| # | Option | For | Against |
|---|--------|-----|---------|
| 1 | **Rule-based, Python stdlib only: same type, and a normalised title-similarity score above a tunable threshold. Two candidate sub-options: (a) `difflib.SequenceMatcher` ratio on lowercased, stripped titles; (b) word-overlap fraction on tokenised titles. The exact sub-option and threshold are tuned in Stage 5** | Deterministic: exact pytest assertions. Offline. No new dependency. Threshold is a single constant to tune against the sample notes fixture | Blind to rewording ("supplier delay" vs "vendor running late") |
| 2 | Model-assisted: `/raid-extract` reads the existing log and marks likely duplicates | Understands rewording; no threshold to tune | Extraction command would need to read the log, widening what it can touch (ADR-002). Results are non-deterministic and cannot be asserted in pytest. A duplicate marker arriving in `pending.json` is untrusted |
| 3 | No detection; rely on the manager spotting duplicates manually | Nothing to build | Does not meet REQ-005; Sean's direct stated problem |

## Decision

Option 1. COMP-06 (Duplicate finder) is a pure function that takes a proposal and the log's items and returns the IDs of likely duplicates. It runs when a proposal is shown and re-runs if the type or title is edited. It only suggests — the manager decides. The exact similarity sub-option (difflib or word-overlap) and threshold are implementation decisions for Stage 4 specs, to be validated in Stage 5 against the sample notes fixture (`inputs/sample-meeting-notes.md`), where the security-review risk is mentioned twice and should be detected as a likely duplicate.

## Consequences

- Good: every case in REQ-005 and EPIC-1-04 can be an exact, repeatable pytest assertion.
- Good: no new runtime dependency and no change to the extraction boundary (ADR-002).
- Bad: reworded duplicates are missed. The mitigation in v1 is the manager's eye during review.
- Bad: a merge updates the existing item's description (not a sources list); the original description is overwritten (known accepted trade-off for simplicity).
- Bad: `raid add` does not run the duplicate check (EPIC-2-05 notes).
- Stage 5 note: the similarity threshold must be tuned so that the two mentions of the cloud security review in `inputs/sample-meeting-notes.md` produce a duplicate suggestion when the second one is reviewed. The tuning note belongs in the Stage 4 spec for EPIC-1-04.

## Agent-readable summary

Duplicate detection is a deterministic pure function on type and normalised title. Do not call a model for it; do not let `/raid-extract` read the log. It never merges automatically; a merge happens only when the manager chooses it in `raid review`.
