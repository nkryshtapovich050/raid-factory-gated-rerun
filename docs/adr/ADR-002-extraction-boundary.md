# ADR-002: Extraction boundary — Claude Code command writes pending.json; Python CLI validates

**Status:** Accepted

**Owner:** Architecture (Stage 3)

**Source and freshness:** `docs/requirements.md` REQ-001, REQ-002, REQ-016, NFR-003. Last reviewed: 2026-11-20.

**Review trigger:** Re-evaluate if the tool is integrated into a CI pipeline where no interactive Claude Code session is available, or if the brief's "no API key" constraint is relaxed.

---

## Decision

Extraction is performed entirely inside a **Claude Code slash command** (`/raid-extract`), which is a markdown file in `.claude/commands/raid-extract.md`. The command:

1. Reads the notes file as plain text.
2. Uses Claude's context window to identify RAID item candidates.
3. Writes proposals to `pending.json` in the working directory.
4. Makes no call to the Python CLI; it is not a subprocess.

The **Python CLI** (`raid review`) treats `pending.json` as untrusted structured input:
- It validates the JSON schema (REQ-002) before reading any field content.
- It never executes or evaluates string values from `pending.json`.
- Schema validation failure exits non-zero and names the offending field.

This establishes a hard boundary: AI-generated content lives in `pending.json` and must pass schema validation before any interaction with the log. The Python CLI is deterministic and makes no AI calls.

---

## Alternatives considered

**1. Headless `claude -p` subprocess call from Python CLI**
- Description: `raid extract` subcommand spawns `claude -p "extract RAID items from: {notes}"` as a subprocess, captures stdout, and parses the result.
- Pro: single CLI entry point; user doesn't need to be in a Claude Code session.
- Con: requires Claude CLI to be installed and authenticated; ties extraction to a specific Claude CLI version and its output format; `claude -p` is not a stable machine-readable API; makes the Python CLI dependent on an external binary (conflicts with NFR-003's spirit — no credentials in the Python layer); the subprocess call is harder to test than a fixed schema.
- Rejected: introduces a runtime dependency on the Claude CLI and an authentication requirement in the Python tool; also makes the extraction boundary less explicit and harder to audit.

**2. Anthropic API call from Python CLI**
- Description: `raid extract` calls `anthropic.Anthropic().messages.create(...)` directly.
- Pro: fully automated; no Claude Code session needed.
- Con: requires an API key at runtime (explicitly prohibited by the brief: "no API key"); makes the Python CLI a network client (violates NFR-003); adds `anthropic` as a runtime dependency.
- Rejected: directly violates the "no network calls, no API key" constraint (NFR-003, NEED-12).

**3. User copies and pastes LLM output manually into pending.json**
- Description: user asks any LLM for extraction themselves and pastes the result.
- Pro: tool has no AI dependency at all.
- Con: entirely manual; defeats the stated goal of capturing items from notes (NEED-01); no prompt consistency; user error-prone.
- Rejected: does not satisfy NEED-01 or REQ-001.

---

## Consequences

**Positive:**
- The Python CLI is fully deterministic, testable with fixture `pending.json` files, and makes zero network calls (NFR-003).
- Extraction quality and prompt iteration happen in the Claude Code command without touching the Python code.
- The schema validation layer (COMP-03) is a clear trust boundary: AI output is never trusted until it passes schema checks.
- Input safety (REQ-016) is enforced at the command layer: the notes file is passed as plain text; the prompt instructs the model to treat file content as data.

**Negative:**
- Extraction requires an active Claude Code session; it cannot be run headlessly or in CI without a separate arrangement.
- The `/raid-extract` command is not covered by the Python test suite (it is tested with an adversarial fixture as described in EPIC-1-01 AC4); prompt-level behaviour changes must be validated manually.
- Two separate artifacts must be kept consistent: the Claude Code command and the JSON schema it must produce.

---

## Agent-readable summary

The Python CLI (`src/raid/`) makes no AI calls and requires no API key. Extraction is done by `/raid-extract` (a Claude Code slash command) which writes `pending.json`. The CLI treats `pending.json` as untrusted structured data, validates it against a fixed JSON schema before processing, and never evaluates string field content. Do not add AI calls, network calls, or subprocess invocations to the Python CLI.

**Driven by:** REQ-001, REQ-002, REQ-016, NFR-003
