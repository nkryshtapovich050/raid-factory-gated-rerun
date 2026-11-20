# Stage 6 Self-Check Review

_Reviewer: Stage 6 self-check. Date: 2026-11-20._

---

## Test run (stage-6 final)

```
89 passed, 11 skipped, 0 failed
Branch coverage: 86.89%  (threshold: 80%) ✓
```

Skipped: 5 manual Claude Code command tests in `test_spec_epic_1_01.py` (require an active session;
NOT RUN — manual test pending, to be performed by the owner; see EPIC-1-01 note in stage-5-review.md); 4 dedup review-integration tests in
`test_spec_epic_3_03.py` (covered by unit tests and test_spec_epic_1_02.py integration tests);
2 CLI-integration tests in `test_spec_epic_3_01.py` (flag display covered via entry() tests in
test_spec_epic_5_01.py).

---

## Secrets scan

```
git grep -i "api.key|apikey|api_key|secret|password|token|bearer|private.key|sk-|OPENAI|ANTHROPIC" \
         -- src/ tests/ .github/
Exit: 1 (no matches)
```

No secrets, credentials, or API key patterns found in source, tests, or CI workflow. ✓

---

## Traceability check (stage 6)

```
python tools/trace/trace.py --stage 5   (stage 6 uses same check level)
0 ERROR finding(s). 0 WARN finding(s).
NEED → REQ/NFR: 14/14    REQ/NFR → STORY: 24/24
STORY → SPEC: 12/12      SPEC → test: 12/12    planned test → exists: 84/84
```

Traceability.md updated: added Spec and Test file(s) columns through stage 6.

---

## Findings

### BLOCKER findings

None.

### MAJOR findings

None.

### MINOR findings

None. All issues from stages 1–5 are recorded in their respective review documents.

---

## Residual risks — human acceptance required

The following risks cannot be accepted by this tool or its automated checks. A named human
must accept each one before the tool is used with real client data.

| Ref | Risk | Severity (L×I) | Required decision | Suggested re-eval trigger |
|---|---|---|---|---|
| R-01 | Client data processed in AI session (T-C-01). Claude Code may route the extraction request to a cloud endpoint. Data in notes files leaves the local machine. | Critical (5×4=20) | Confirm with client Legal that Claude Code on the delivery team's approved machines is covered by the existing contract (OQ-05). Do not use the tool with real client notes until this is confirmed. | If the AI session infrastructure changes (e.g., switch from local to cloud routing) |
| R-02 | raid-log.json readable to other OS users (T-C-02). File permissions are not set by the current build; on a shared machine all logged data is readable. | Critical (5×3=15) | Either restrict the project folder to a single-user machine, or run `chmod 600 raid-log.json pending.json` after first use. | If the tool is deployed on a new machine or shared environment |
| R-03 | Prompt injection not fully eliminable (T-AI-01). The /raid-extract prompt reduces but cannot guarantee elimination of LLM01. | Medium (2×4=8) — NOTE: the Likelihood score of 2 was informed partly by a functional injection test that was NOT RUN; actual likelihood and therefore the rating may be higher until that test is performed. | Accept that human review (`raid review`) is the primary control; a rushed reviewer may accept a falsified item. Train users to read source excerpts critically. | If the /raid-extract command prompt is changed |

---

## Deviations from spec or ADR recorded in this stage

None new. All prior deviations are in `docs/reviews/stage-5-review.md`.

---

## Human-owned decisions summary

Per the EPAM security reference (Block 3), these decisions require a named individual:

1. **Residual-risk acceptance** — R-01, R-02, R-03 above, each with an owner, expiry, and trigger.
2. **Kill-switch** — Not applicable: the tool makes no autonomous or irreversible network actions. The delivery manager can stop using the tool at any time; there is no running agent to terminate.
3. **EU AI Act classification** — The `/raid-extract` command uses an LLM to extract structured data from documents. Whether this constitutes a "general-purpose AI system" or falls under a specific Annex I / Annex III category is a legal determination. Delivery manager's Legal team to screen before production use.
