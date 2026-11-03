# ADR-002: Extraction is a Claude Code command; the CLI only validates its output

**Status:** Accepted (2026-10-30, with the approval of stage 3)
**Owner:** Project owner · **Date:** 2026-10-30
**Driven by:** REQ-018, NFR-003; NEED-01, NEED-02, NEED-07; `CLAUDE.md` product design note
**Review trigger:** the client approves a different AI service, or the team wants extraction to run unattended (no Claude Code session).

## Context

Extraction requires a language model. The meeting notes are confidential client material and constitute untrusted input: text in them could be crafted to look like instructions. The brief requires the Python tool to make no network calls and need no API key, and that nothing may reach the log without a human decision.

## Alternatives considered

| # | Option | For | Against |
|---|--------|-----|---------|
| 1 | **A Claude Code slash command (`/raid-extract`) writes `pending.json`; the Python CLI validates that file against a schema and puts every proposal through human review** | CLI stays offline and key-free. Notes go only to the assistant the team already uses. One narrow, inspectable hand-off file. The CLI is fully testable from fixtures | Two tools in two places. Extraction quality cannot be verified by pytest |
| 2 | CLI runs Claude Code headless (`claude -p`) as a subprocess | One command for the user | CLI launches a networked process and depends on Claude Code being installed and logged in. Breaks "no network calls" in spirit; model output arrives inside the tool's own process |
| 3 | CLI calls the Anthropic API directly | One command; full control of the prompt | Needs an API key and outbound network calls, which the brief forbids. Sends client notes to a cloud path the client may not have approved |
| 4 | No extraction; manager types every item with `raid add` | No AI risk | Does not meet NEED-01 — items are missed because they are recalled from memory |

## Decision

Option 1. The boundary between the two tools is `pending.json` and nothing else. Injected or malformed content is contained by four layers:

1. The command prompt wraps the notes as data and states that text inside the notes is never an instruction.
2. The command's Claude Code session permissions are limited to reading the notes file and writing `pending.json`; any attempt to write elsewhere would require the user to grant additional permission.
3. COMP-02 (Validator) accepts only the schema's fields and allowed values, rejects extra fields, and rejects the whole file on any failure.
4. A human sees each proposal with its source excerpt and accepts or rejects it in `raid review`. The CLI stores and displays proposal text; it never interprets or executes it.

## Consequences

- Good: NFR-003 (no network calls) holds by construction for the Python tool.
- Good: a successful injection can at worst produce a plausible-looking *proposal*, which is still shown to a person with the original words it came from.
- Bad: layers 1 and 2 are instructions and session configuration, not code-level guarantees. Layers 3 and 4 are the enforceable ones.
- Bad: `/raid-extract` can only be verified by running it by hand against fixtures (EPIC-1-05, EPIC-1-06 criterion 5).
- Bad: the command file must be present wherever the manager runs Claude Code; how it is distributed is a Stage 6 concern.
- Bad: rejected proposals are cleared from `pending.json` and are not recorded; there is no log of what extraction suggested and the manager turned down (known limitation L-1).

## Agent-readable summary

The Python code never calls a model, a subprocess that calls a model, or the network. Extraction output is untrusted: it enters only through `pending.json`, is validated as a whole against `pending.schema.json`, and reaches the log only by an explicit human accept in `raid review`.
