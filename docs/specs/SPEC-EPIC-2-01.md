# SPEC-EPIC-2-01 — `raid list` with type / owner / status / severity filters

**Story:** EPIC-2-01 · **Covers:** REQ-008 · **Components:** COMP-03, COMP-05
**Build order:** 7 of 25 · **Risk tier:** LOW (Read-only filters on the existing list command.) · **Depends on:** SPEC-EPIC-1-01

## Why

As a project manager, I want to see only the items assigned to me without scanning the full log, so that I can find what needs updating quickly.

REQ-008 requires filtering by type, owner, status, and severity (NEED-10).

## Capabilities

- `cli.py`: `raid list` gains flags `--type`, `--owner`, `--status`, `--severity`; multiple flags may be combined (AND logic). Default view excludes Closed items.
- Owner match: exact, case-insensitive (resolved in epics.md). `--owner ""` is refused; use `raid flag` for unowned items.
- `--status Closed` is the only way to see Closed items via `raid list`.

## Constraints

- `raid list` never writes (ADR-001).
- Owner filter is exact match, case-insensitive (epics.md, OQ-007).

## Non-goals

- Partial or fuzzy name matching.
- Sorting the output.

## Success signal

With 3 items in the log, `raid list --owner "priya nair"` (lower-case) shows exactly the 2 owned by "Priya Nair".

## Test plan

| Test | Criteria | Checks |
|---|---|---|
| `test_list_default_excludes_closed` | 7 | Three items, one Closed: default list shows 2. REQ-008. |
| `test_list_type_filter` | 2 | `--type Risk`: only R-001 shown. REQ-008. |
| `test_list_owner_exact_case_insensitive` | 3, 4 | `--owner "Priya Nair"` and `--owner "priya nair"` both return A-001 and I-001. REQ-008. |
| `test_list_status_filter` | 5 | `--status Mitigating`: only I-001 shown. REQ-008. |
| `test_list_severity_filter` | 6 | `--severity High`: only R-001 shown. REQ-008. |
| `test_list_status_closed_shows_closed` | 7 | `--status Closed`: shows the Closed item only. REQ-008. |
| `test_list_empty_owner_refused` | 7 edge | `--owner ""`: exit 1 with a hint to use `raid flag`. REQ-008. |
| `test_list_no_matches_exits_zero` | 8 | `--owner "Lena"`: message "No items found"; exit 0. REQ-008. |
| `test_list_does_not_write` | — | Log byte-identical after `raid list`. ADR-001. |

**Test data:** A log with R-001 (Risk, Open, owner="Sean Murphy", severity=High), A-001 (Assumption, Open, owner="Priya Nair", severity=Medium), I-001 (Issue, Mitigating, owner="Priya Nair", severity=Medium), and one Closed item.

## Definition of done

- All tests pass; no Claude Code session, no network.
- Every test cites its REQ.
- LOW tier: proceed once tests are green, then commit.
