# Stage 6 review — security and delivery check

**Status:** DRAFT (awaiting owner approval) · **Date:** 2026-11-03
**Branch:** `learn/full-rerun` · **Commit:** `ef782c3`
**Produced:** `docs/threat-review.md`, `docs/release-note.md`, `docs/traceability.md` (SPEC → tests section added)
**Scope:** all 25 built specs. Knowledge used: `reference/epam/s6-release.md` (Blocks 2, 3, 5, Human-owned decisions, Delivery 4–6).

---

## Checks

| Check | Result |
|-------|--------|
| Full test run | `python -m pytest tests/ -q --tb=no`, 2026-11-03, Python 3.14 on Windows: **552 passed, 2 skipped** (Windows file-mode tests). No failures. |
| No network calls in `src/` | Confirmed. Import scan (ast): no `socket`, `urllib`, `http`, `requests`, `subprocess`, `os.system`, `eval`, `exec`, `pickle`, `logging` anywhere in `src/raid/`. The one URL in `src/` is the `$schema` identifier in `pending.schema.json`. `test_suite_runs_with_sockets_blocked` and `test_no_network_imports_in_src` both pass. |
| No keys in `src/` | Confirmed. No environment variable is read in `src/`. `test_commands_work_without_api_keys` passes. |
| Logging inspected | The `logging` module is not imported in any `src/raid/` file. Output goes only to the terminal and the three data files. No telemetry. Confirmed by `grep -r "import logging" src/`. |
| No secrets in the repo | `git grep -i "api.key\|apikey\|api_key\|secret\|password\|private.key\|access.token\|aws_\|github.token" -- src/ tests/ docs/` run 2026-11-03: every match is a documentation sentence, a spec description, or test scaffolding that sets a dummy key value to prove it gets removed. No actual credentials. No `.env`, key file, `raid-log.json`, `raid-config.json`, or `pending.json` is tracked. |
| Mitigations cite files and tests | Controls C-01 to C-23 in `docs/threat-review.md` each name at least one test. |
| Bypass cases tested | Planted import (C-11), planted write outside folder (C-13), invisible character in source (C-14), 71 contract violations (C-01/C-02), altered history (C-08), dropped item (C-08), injected save failures (C-07), control characters in all output paths (C-15), damaged-log fields (C-16), file-mode tests (C-17, POSIX only — skipped on Windows; not run this session), injection line in notes MANUAL (C-23). |
| Plain-English `raid summary` output | Owner read `raid summary` output on 2026-11-04: **PASS** (NFR-009 manual check). |

---

## New findings this review

| # | Severity | Finding | State |
|---|----------|---------|-------|
| F-06 | INFO | `raid flag` and `raid summary` confirmed never-write by `test_flag_does_not_write` and `test_summary_does_not_modify_log`. No issue; listed for completeness. | No action needed |

**BLOCKER findings: 0. MAJOR findings: 0. MINOR findings: 0.**

---

## Residual risks for owner decision

These are the owner's to make. I have not accepted any of them.

| # | Risk | Threat | Score (draft L×I) | What needs deciding | Owner decision 2026-11-04 |
|---|------|--------|-------------------|---------------------|--------------------------|
| R-01 | **G-11 (OPEN)** — 161 invisible formatting characters, including tag characters (U+E0001, U+E0020–U+E007F) and direction marks (U+200E, U+200F, U+061C), pass the validator and masking unchanged | TH-01, TH-02, TH-09 | Unchanged from prior review | Whether to refuse them. Options and trade-offs in `docs/threat-review.md` section 3a. Emoji flag sequences that use tag characters would also be refused under a blanket ban. | Deferred. Until G-11 is decided, `/raid-extract` is used on fixture files only, never on real client notes. |
| R-02 | **G-16 (OPEN)** — Whether Claude Code technically enforces `allowed-tools: Read, Write(pending.json)` in the extraction command's front matter | TH-09 | 2×4 = 8 Medium | Confirm or document unconfirmed. Behavioral compliance observed (MANUAL criterion 5); technical enforcement not confirmed. | Recorded as unconfirmed. |
| R-03 | **OQ-08 (OPEN)** — Client or project data in notes processed in an AI session (Claude Code + AWS Bedrock via CodeMie integration) | TH-10 | 2×4 = 8 Medium | Client approval before `/raid-extract` is used on real notes. Not needed for fixture files. | Client approval required for the Bedrock/CodeMie path before real notes are used. |
| R-04 | **Dependency scan** — Transitive packages of `jsonschema` (`attrs`, `jsonschema-specifications`, `referencing`, `rpds-py`) are not pinned and not scanned | TH-07 | Unchanged from prior review | Set as release condition on 2026-10-11. Not yet met. | Demo build, not for distribution. Release condition remains unmet. |
| R-05 | **TH-04** — Hand edit of `raid-log.json` fields or status, with history left alone, loads and lists as normal. Documented design limit (F-03 decision, 2026-10-11). | TH-04 | 2×3 = 6 Medium | No change from prior decision. Owner to reaffirm or reconsider for the full build. | Reaffirmed as known limitation. |
| R-06 | **TH-05** — The three data files are plain text, not encrypted | TH-05 | 2×3 = 6 Medium | No new mitigation. Owner to reaffirm or reconsider. | Reaffirmed as known limitation. |
| R-07 | **TH-09** — Instructions hidden in notes make the extraction session take unintended actions. Behavioral compliance confirmed (criterion 5 MANUAL). G-16 unsettled. | TH-09 | 2×4 = 8 Medium | Accept residual, retest, or settle G-16 first. | Deferred. Until G-11 is decided, `/raid-extract` is used on fixture files only, never on real client notes. |
| R-08 | **Windows file privacy** — File mode 0600 is not guaranteed on Windows (N-06, owner decision 2026-11-03). Stated in release note. | TH-05 partial | Known limitation | Owner reaffirm. | Reaffirmed as known limitation. |
| R-09 | **NFR-008 / Python 3.12** — Weekly-update timed walkthrough and Python 3.12 run not done this session | — | — | Run on Python 3.12 and time the weekly update before shipping. | Deferred. Python 3.12 run and timed walkthrough required before any real use. |

---

## Deviations from stage command

| # | Command says | What was done | Why |
|---|---|---|---|
| S-1 | Run `/security-review` or equivalent scanner | Not run. Import scan, secrets grep and bypass-case tests used instead | The `/security-review` skill was not invoked. Evidence recorded is from the methods listed above. |
| S-2 | How each NFR was verified | NFR-008 (timed walkthrough) and NFR-010 on Python 3.12 deferred; both noted as unverified | Not run this session |
