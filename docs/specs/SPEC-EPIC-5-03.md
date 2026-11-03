# SPEC-EPIC-5-03 — No network calls and no API key

**Story:** EPIC-5-03 · **Covers:** NFR-003 · **Components:** COMP-02–COMP-08 (whole Python tool)
**Build order:** 3 of 25 · **Risk tier:** MEDIUM (Suite-wide safety net; no product behaviour.) · **Depends on:** SPEC-EPIC-1-01

## Why

As a delivery manager, I want the Python tool to never contact any external service, so that client notes cannot leave my machine through it.

Client notes are confidential (NEED-07, NEED-16); the brief and ADR-002 require zero outbound connections and no API key.

## Capabilities

- `tests/conftest.py`: a session-scoped autouse fixture that replaces `socket.socket` with a function that raises `OSError("network blocked in tests")`; proves itself with a canary test.
- `tests/test_boundaries.py`: an import-check test that walks every `*.py` under `src/` and fails on any of: `import socket`, `import urllib`, `import http`, `import requests`, `import httpx`, `import subprocess` (used to start a model), or `import anthropic`. The `$schema` URI in the JSON schema file is a string, not an import, and is exempt.
- A test that runs each command built so far with `ANTHROPIC_API_KEY`, `ANTHROPIC_API_KEY_ID`, and any `*_API_KEY` variable removed from the environment.

## Constraints

- The Python code never calls a model, a subprocess that calls a model, or the network (ADR-002, NFR-003).
- `jsonschema` is the only third-party runtime dependency (ADR-004).

## Non-goals

- Checking what the Claude Code session does with the notes.
- OS-level firewalls or sandboxing.

## Success signal

The full suite passes with sockets blocked; the import check finds no forbidden import; every CLI command works with API key variables removed.

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_suite_runs_with_sockets_blocked` | 1 | The socket fixture is active; a canary that creates a real socket fails; all product tests pass. NFR-003. |
| `test_no_network_imports_in_src` | 2 | Zero forbidden imports under `src/`. NFR-003. |
| `test_import_check_catches_planted_import` | 2 | Failure path: the checker flags a test file that imports `urllib`. |
| `test_commands_work_without_api_keys` | 3 | Each command built so far exits correctly with all `*_API_KEY` and `ANTHROPIC_*` variables removed. NFR-003. |
| `test_only_one_third_party_dependency` | — | `pyproject.toml` lists exactly one runtime dependency (`jsonschema`). ADR-004. |

**Test data:** No product data. The canary test uses a localhost socket attempt.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its NFR.
- Later specs add their new commands to `test_commands_work_without_api_keys`.
- MEDIUM tier: show the owner the diff before committing.
