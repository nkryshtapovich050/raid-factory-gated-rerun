# EPIC-5-05 — Performance, portability, and test coverage

**Epic:** EPIC-5 Data Safety & Reliability · **Covers:** NFR-001, NFR-007, NFR-008 · **Size:** S · **Build order:** 25 of 25
**Depends on:** EPIC-4-03 (all commands built)

**Story:** As a delivery manager, I want the tool to respond quickly on large logs, run on any supported Python version, and have a well-covered test suite so I can trust it.

## Acceptance criteria

1. Given a fixture with 500 items, when `raid list`, `raid flag`, `raid summary`, and `raid show <id>` are each run, then each completes within 2 seconds (measured by `time.time()` in pytest).

2. Given `python3.12 -m pytest`, then the full test suite passes with no failures or errors.

3. Given `python3.13 -m pytest`, then the full test suite passes with no failures or errors.

4. Given `pytest --cov=src --cov-report=term`, then the reported line coverage for `src/` is ≥ 80%.

## Notes

NFR-006 (a PM can update their items in under 5 minutes per week) is verified by a timed walkthrough in the Stage 6 demo script, not by pytest. Coverage of 80% is a floor; higher is better. The 500-item fixture is generated programmatically in `tests/fixtures/`.
