# ADR-004: `pending.json` is defined by one JSON Schema file, validated with the `jsonschema` library

**Status:** Accepted (2026-10-30, with the approval of stage 3)
**Owner:** Project owner · **Date:** 2026-10-30
**Driven by:** REQ-002, NFR-003; brief ("the CLI validates `pending.json` against a schema")
**Review trigger:** the tool must be installed on machines that cannot install any third-party Python package.

## Context

`pending.json` is the only path through which model output enters the tool (ADR-002). Two parties need the same definition of "valid": the extraction command, which must produce it, and COMP-02 (Validator), which must enforce it. The brief names no validation library.

## Alternatives considered

| # | Option | For | Against |
|---|--------|-----|---------|
| 1 | **One `pending.schema.json` file in standard JSON Schema format, enforced by the `jsonschema` library** | Single source of truth the command can read and the validator enforces. The schema lists each field, its allowed values, and its type. Mature library; error paths name the offending field | Adds the tool's only third-party runtime dependency. Installing it requires a package index once |
| 2 | Hand-written validator using only the stdlib | No dependency | Rules live in Python code, not in a readable schema file. The extraction command's description of the contract becomes a second copy that can drift. More code to maintain at the exact trust boundary |
| 3 | `pydantic` typed models | Good error messages; also usable for the log | Heavier dependency with compiled parts. Contract is Python code, which the extraction command cannot read as a contract |

## Decision

Option 1. `pending.schema.json` defines every field, its type, and its allowed values (type enum: Risk/Assumption/Issue/Dependency; severity enum: High/Medium/Low; status enum for the log — not present in `pending.json`). The validator (COMP-02) runs the schema over the whole file; any failure rejects the whole file with the proposal index, field name, and reason. `jsonschema` is pinned to a fixed version and used offline; the schema contains no external `$ref` URIs that would cause network lookups.

## Consequences

- Good: the contract is one file a reviewer can read in under a minute; Stage 5 fixture files are checked against the same schema the command is told to follow.
- Good: REQ-002's "message names the field" comes from the library's structured error paths.
- Bad: one third-party dependency to install, pin, and keep working across Python 3.12 and 3.13 (NFR-008).
- Bad: the library's raw error messages are technical; COMP-02 must translate them into plain language for the manager.
- Note: `pending.json` does not include a `status` field (status is assigned by COMP-05 on acceptance, always starting as Open).

## Agent-readable summary

`pending.schema.json` is the single definition of a valid `pending.json`. Change the contract by editing that file only. `jsonschema` is the only third-party runtime dependency; do not add others without a new ADR.
