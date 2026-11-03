# EPIC-5-03 — No network calls and no API key

**Epic:** EPIC-5 Data Safety & Reliability · **Covers:** NFR-003 · **Size:** S · **Build order:** 3 of 25
**Depends on:** EPIC-1-01

**Story:** As a delivery manager, I want the Python tool to never contact any external service, so that client notes in my session cannot leave my machine through it.

## Acceptance criteria

1. Given all network sockets blocked via monkeypatching (`socket.socket` raises `OSError`), when the full CLI test suite is run (excluding the manually-verified extraction criteria from EPIC-1-05), then all tests pass and zero `OSError` from attempted connections occur.

2. Given the `src/` directory, when all Python source files are checked for imports of network modules (`urllib`, `requests`, `httpx`, `http.client`, `socket` used for outbound calls), then no such import is found. (The `$schema` URL string in `pending.schema.json` is a string identifier, not a function call, and is exempt.)

3. Given any CLI command (`raid list`, `raid review`, `raid update`, `raid close`, `raid flag`, `raid summary`), when run in an environment where no API key variables are set, then the command completes successfully without asking for a key.

## Notes

This check is added once and covers every later story automatically. The test for criterion 1 uses a session-scoped fixture in `conftest.py` that blocks sockets for all test functions.
