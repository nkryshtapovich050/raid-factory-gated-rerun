# SPEC-EPIC-5-01 — Data safety and quality gates

**Story:** EPIC-5-01
**Covers:** NFR-001, NFR-002, NFR-003, NFR-006, NFR-007

## Why

Add automated quality gates for performance, crash safety, no-network, test coverage, and cross-platform compatibility so every merge is verified against the tool's reliability and security commitments (NFR-001, NFR-002, NFR-003, NFR-006, NFR-007).

## Capabilities

- **Performance tests** (`tests/test_spec_epic_5_01.py`): generate a 1,000-item fixture `raid-log.json` using a helper; time `raid list`, `raid show <id>`, `raid flag`, `raid update <id> field=value` using `time.perf_counter()`; assert each completes in ≤2.0 s.

- **Crash-safety test**: mock `os.replace` in `src/raid/store.py` to raise `OSError` after the temp file is written; call `store.save(items)` and catch the exception; assert `raid-log.json` is in its prior complete state (re-read and compare).

- **No-network static check**: use `ast.parse` or subprocess grep to scan all `.py` files under `src/raid/`; assert zero occurrences of `import requests`, `import httpx`, `import urllib.request`, `import socket`, `import http.client`.

- **Coverage gate**: `pytest --cov=src/raid --cov-fail-under=80` configured in `pyproject.toml` or `pytest.ini`; CI fails if coverage drops below 80%.

- **CI matrix** (`.github/workflows/ci.yml` or equivalent): matrix `python-version: ["3.12"]`, `os: [ubuntu-latest, macos-latest, windows-latest]`; runs `pytest` on all three.

## Constraints

- Atomic write pattern is already in COMP-06 from SPEC-EPIC-1-02; this spec adds the test, not the implementation — ADR-001
- No network calls in CLI source — ADR-002 / NFR-003

## Non-goals

- Load testing beyond 1,000 items
- Packaging or distribution (`pip install`)
- Multi-platform CI beyond Python 3.12

## Success signal

CI pipeline green on all 3 platforms; `pytest --cov` reports ≥80%; grep/AST scan finds zero network imports; timing assertions pass with 1,000-item fixture; crash-safety assertion passes.

## Test plan

| ID | Name | Scenario | Type |
|---|---|---|---|
| T01 | test_perf_list_1000_items | `raid list` on 1,000-item log → ≤2.0 s | happy |
| T02 | test_perf_show_1000_items | `raid show R-500` on 1,000-item log → ≤2.0 s | happy |
| T03 | test_perf_flag_1000_items | `raid flag` on 1,000-item log → ≤2.0 s | happy |
| T04 | test_perf_update_1000_items | `raid update R-500 severity=Low` on 1,000-item log → ≤2.0 s | happy |
| T05 | test_atomic_write_crash_safe | Mock os.replace raises → original log intact | failure |
| T06 | test_no_network_imports_in_cli | AST/grep scan of src/raid/ → 0 network imports | edge |
| T07 | test_coverage_gate | `pytest --cov-fail-under=80` → passes | happy |

**Test data:** Programmatically generated 1,000-item log fixture (helper function in `tests/conftest.py`).

## Definition of done

- [ ] All tests listed above pass
- [ ] CI matrix configured and green on all 3 platforms
- [ ] `pytest --cov` reports ≥80% and is configured as a CI gate
- [ ] No new network calls (grep clean)
