# ADR-003: Duplicate detection — rule-based fuzzy title match

**Status:** Accepted

**Owner:** Architecture (Stage 3)

**Source and freshness:** `docs/requirements.md` REQ-007. Last reviewed: 2026-11-20.

**Review trigger:** Re-evaluate if users report unacceptable false-positive or false-negative rates after three months of real use, or if the tool adds an AI call path elsewhere.

---

## Decision

Duplicate detection uses `difflib.SequenceMatcher` from the Python standard library with a **≥0.80 ratio threshold**, comparing the normalised (lowercase, stripped) titles of a proposal and existing log items **of the same type only**.

Algorithm:
1. For each proposal in `pending.json`, filter existing items by the same `type`.
2. Compute `SequenceMatcher(None, norm(proposal.title), norm(item.title)).ratio()` for each candidate.
3. Return all candidates with ratio ≥ 0.80 as "likely duplicates."
4. Present candidates to the user during `raid review`; the user decides: merge / keep-both / reject.

The threshold and algorithm are configuration constants in `src/raid/dedup.py` to allow adjustment in Stage 4 without changing the architecture.

---

## Alternatives considered

**1. Model-assisted detection (LLM similarity judgement)**
- Description: for each proposal, ask the LLM "is this a duplicate of any of these existing items?" with the full item list in context.
- Pro: semantic understanding; catches paraphrases ("cloud security review overdue" ≈ "pending security sign-off for new tenant") that string similarity misses.
- Con: requires an AI call from the Python CLI, which violates NFR-003 (no network calls); requires an API key; adds non-determinism to what should be a deterministic review loop; much harder to test; latency per proposal would be seconds.
- Rejected: NFR-003 prohibits network calls from the Python CLI. Model-assisted detection would require rearchitecting the extraction boundary (ADR-002).

**2. Embedding-based semantic similarity**
- Description: pre-compute sentence embeddings for each item title using a local model (e.g. `sentence-transformers`); compare cosine similarity at review time.
- Pro: semantic similarity; catches paraphrases better than string matching.
- Con: requires a heavy ML dependency (`sentence-transformers`, torch); download of a model (~100 MB+); conflicts with NFR-006 (minimal dependencies); adds significant installation complexity; overkill for titles that are typically 5–15 words.
- Rejected: dependency footprint is disproportionate to the problem size.

**3. Exact-match only (case-insensitive)**
- Description: flag only proposals whose title is an exact case-insensitive match to an existing item.
- Pro: zero false positives; trivial to implement.
- Con: does not satisfy REQ-007 ("≥80% fuzzy similarity"), which was explicitly requested to handle the common case of the same risk described in slightly different words across meetings.
- Rejected: does not meet the requirement.

**4. Token-overlap (Jaccard similarity)**
- Description: split titles into word tokens; compute intersection over union.
- Pro: standard library only; intuitive for bag-of-words matching.
- Con: `SequenceMatcher` is already in stdlib and captures sequence order (not just token overlap), making it more accurate for short titles; Jaccard is weaker for titles with common filler words.
- Rejected: `SequenceMatcher` is strictly better for short, ordered text at no extra cost.

---

## Consequences

**Positive:**
- Zero external dependencies: `difflib` is in the Python standard library (NFR-006, NFR-003).
- Deterministic and testable: given the same inputs, always returns the same candidates.
- Threshold is a named constant; can be tuned based on user feedback without an architecture change.
- Type-scoped comparison prevents spurious cross-type matches (e.g. a Risk and an Assumption with similar titles are not flagged).

**Negative:**
- String similarity does not capture semantic paraphrases ("cloud security sign-off" vs "pending approval for cloud tenant"). Users may still encounter duplicates that the dedup engine misses.
- False positives are possible for short, common titles (e.g. "timeline risk" vs "timeline issue" — but these are different types so not compared).
- `SequenceMatcher` ratio is not a well-known metric; the 0.80 threshold was chosen heuristically and may need adjustment after real-world use.

---

## Agent-readable summary

Duplicate detection uses `difflib.SequenceMatcher` with ratio ≥ 0.80, comparing normalised titles within the same item type. The threshold lives in `src/raid/dedup.py`. Do not introduce LLM calls, embedding models, or external similarity libraries. If the threshold proves wrong, change the constant and document the rationale; if semantic matching is ever needed, write a new ADR before adding any network or model dependency.

**Driven by:** REQ-007
