# EPIC-5-01 — Data safety and quality gates

**Story:** As a tool maintainer, I want the CI pipeline to enforce crash-safe writes, zero network calls, ≥80% test coverage, and green tests on Python 3.12+ across Windows, macOS, and Linux, so that every merge is verified against the reliability and security commitments.

**Parent epic:** EPIC-5

**Covers:** NFR-001, NFR-002, NFR-003, NFR-006, NFR-007

**Size:** S

**Dependencies:** EPIC-2-04

---

## Acceptance criteria

**AC1 — Performance: all commands ≤2s on 1,000-item log (NFR-001)**
Given a fixture `raid-log.json` with 1,000 items,
when each of `raid list`, `raid show R-500`, `raid flag`, `raid update R-500 severity=Low` is run,
then every command completes in ≤2 seconds wall-clock (measured by an automated timing test).

**AC2 — Crash safety: atomic write confirmed (NFR-002)**
Given a mock that raises after the temp file is written but before `os.replace()`,
when the write is interrupted and the CLI is restarted,
then `raid-log.json` is in its prior complete state; it is not truncated or empty;
the automated test confirms this by reading the file and verifying its JSON is valid and unchanged.

**AC3 — No network calls in CLI source (NFR-003)**
Given the Python source files under `src/`,
when a static analysis check (grep or AST scan) looks for `requests`, `httpx`, `urllib.request`, `socket`, and `http.client` imports,
then none are found in any CLI module.

**AC4 — Test coverage ≥80% (NFR-006)**
Given `pytest --cov=src --cov-report=term-missing` runs,
then the reported branch coverage is ≥80%.

**AC5 — Cross-platform: tests pass on three platforms (NFR-007)**
Given the CI matrix runs on `ubuntu-latest`, `macos-latest`, and `windows-latest` with Python 3.12,
when the full test suite runs on each platform,
then all tests pass with no platform-specific failures.
