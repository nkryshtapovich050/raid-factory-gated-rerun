# Traceability — NEED → REQ/NFR → EPIC → STORY

_Stage 2 · Generated from `docs/requirements.md` (approved 2026-10-29) and `docs/epics.md`._

---

## By requirement

| NEED(s) | REQ / NFR | Priority | EPIC | STORY |
|---------|-----------|----------|------|-------|
| NEED-01, NEED-17 | REQ-001 | Must | EPIC-1 | EPIC-1-01, EPIC-1-06 |
| NEED-02 | REQ-002 | Must | EPIC-1 | EPIC-1-01 |
| NEED-02 | REQ-003 | Must | EPIC-1 | EPIC-1-01, EPIC-1-02 |
| NEED-01, NEED-13 | REQ-004 | Must | EPIC-1 | EPIC-1-01 |
| NEED-05 | REQ-005 | Must | EPIC-1 | EPIC-1-04 |
| NEED-04 | REQ-006 | Must | EPIC-1 | EPIC-1-02 |
| NEED-01 | REQ-007 | Should | EPIC-2 | EPIC-2-05 |
| NEED-10 | REQ-008 | Must | EPIC-2 | EPIC-2-01 |
| NEED-03, NEED-15 | REQ-009 | Must | EPIC-2 | EPIC-2-02 |
| NEED-12, NEED-13 | REQ-010 | Must | EPIC-2 | EPIC-2-03 |
| NEED-12, NEED-13 | REQ-011 | Must | EPIC-2 | EPIC-2-04 |
| NEED-11 | REQ-012 | Must | EPIC-3 | EPIC-3-01, EPIC-3-02, EPIC-3-03, EPIC-3-04 |
| NEED-06, NEED-14 | REQ-013 | Must | EPIC-4 | EPIC-4-01, EPIC-4-02, EPIC-4-03 |
| NEED-14 | REQ-014 | Should | EPIC-4 | EPIC-4-03 |
| NEED-12 | REQ-015 | Must | EPIC-5 | EPIC-5-01 |
| NEED-13 | REQ-016 | Must | EPIC-2 | EPIC-2-07 |
| NEED-03 | REQ-017 | Must | EPIC-1 | EPIC-1-03 |
| NEED-01, NEED-07 | REQ-018 | Must | EPIC-1 | EPIC-1-05 |
| NEED-13, NEED-15 | REQ-019 | Must | EPIC-2, EPIC-5 | EPIC-2-02, EPIC-2-03, EPIC-5-02 |
| NEED-08 | REQ-020 | Should | EPIC-1 | EPIC-1-06 |
| NEED-09 | REQ-021 | Should | EPIC-1 | EPIC-1-06 |
| NEED-07, NEED-16 | REQ-022 | Must | EPIC-5 | EPIC-5-04 |
| NEED-13 | REQ-023 | Must | EPIC-2 | EPIC-2-06 |
| — | NFR-001 | — | EPIC-5 | EPIC-5-05 |
| — | NFR-002 | — | EPIC-5 | EPIC-5-01 |
| — | NFR-003 | — | EPIC-5 | EPIC-5-03 |
| — | NFR-004 | — | EPIC-5 | EPIC-5-04 |
| — | NFR-005 | — | EPIC-5 | EPIC-5-02 |
| — | NFR-006 | — | — | Stage 6 walkthrough (not a story) |
| — | NFR-007 | — | EPIC-5 | EPIC-5-05 |
| — | NFR-008 | — | EPIC-5 | EPIC-5-05 |
| NEED-14 | NFR-009 | — | EPIC-4 | EPIC-4-03 |
| — | NFR-010 | — | EPIC-5 | EPIC-5-02 |

---

## By need

| NEED | REQs / NFRs | Stories |
|------|-------------|---------|
| NEED-01 | REQ-001, REQ-007, REQ-018 | EPIC-1-01, EPIC-1-05, EPIC-1-06, EPIC-2-05 |
| NEED-02 | REQ-002, REQ-003, REQ-006 | EPIC-1-01, EPIC-1-02 |
| NEED-03 | REQ-017, REQ-009 | EPIC-1-03, EPIC-2-02 |
| NEED-04 | REQ-006 | EPIC-1-02 |
| NEED-05 | REQ-005 | EPIC-1-04 |
| NEED-06 | REQ-013 | EPIC-4-01, EPIC-4-02, EPIC-4-03 |
| NEED-07 | REQ-018, REQ-022 | EPIC-1-05, EPIC-5-04 |
| NEED-08 | REQ-020 | EPIC-1-06 |
| NEED-09 | REQ-021 | EPIC-1-06 |
| NEED-10 | REQ-008 | EPIC-2-01 |
| NEED-11 | REQ-012 | EPIC-3-01, EPIC-3-02, EPIC-3-03, EPIC-3-04 |
| NEED-12 | REQ-010, REQ-011, REQ-015, REQ-019 | EPIC-2-03, EPIC-2-04, EPIC-5-01, EPIC-5-02 |
| NEED-13 | REQ-004, REQ-016, REQ-019, REQ-023 | EPIC-1-01, EPIC-2-06, EPIC-2-07, EPIC-5-02 |
| NEED-14 | REQ-013, REQ-014, NFR-009 | EPIC-4-01, EPIC-4-02, EPIC-4-03 |
| NEED-15 | REQ-009, REQ-019 | EPIC-2-02, EPIC-5-02 |
| NEED-16 | REQ-022 | EPIC-5-04 |
| NEED-17 | REQ-001 | EPIC-1-01 |

---

## Through SPEC → tests

_Added Stage 6 · 2026-11-03 · All 25 specs on `learn/full-rerun`_

| Spec | Test file(s) | Tests pass? |
|------|-------------|-------------|
| SPEC-EPIC-1-01 | test_spec_epic_1_01.py | ✓ |
| SPEC-EPIC-1-02 | test_spec_epic_1_02.py | ✓ |
| SPEC-EPIC-1-03 | test_spec_epic_1_03.py | ✓ |
| SPEC-EPIC-1-04 | test_spec_epic_1_04.py | ✓ |
| SPEC-EPIC-1-05 | test_spec_epic_1_05.py (2 auto) + 7 MANUAL | ✓ / PASS |
| SPEC-EPIC-1-06 | test_spec_epic_1_06.py | ✓ |
| SPEC-EPIC-2-01 | test_spec_epic_2_01.py | ✓ |
| SPEC-EPIC-2-02 | test_spec_epic_2_02.py | ✓ |
| SPEC-EPIC-2-03 | test_spec_epic_2_03.py | ✓ |
| SPEC-EPIC-2-04 | test_spec_epic_2_04.py | ✓ |
| SPEC-EPIC-2-05 | test_spec_epic_2_05.py | ✓ |
| SPEC-EPIC-2-06 | test_spec_epic_2_06.py | ✓ |
| SPEC-EPIC-2-07 | test_spec_epic_2_07.py | ✓ |
| SPEC-EPIC-3-01 | test_spec_epic_3_01.py | ✓ |
| SPEC-EPIC-3-02 | test_spec_epic_3_02.py | ✓ |
| SPEC-EPIC-3-03 | test_spec_epic_3_03.py | ✓ |
| SPEC-EPIC-3-04 | test_spec_epic_3_04.py | ✓ |
| SPEC-EPIC-4-01 | test_spec_epic_4_01.py | ✓ |
| SPEC-EPIC-4-02 | test_spec_epic_4_02.py | ✓ |
| SPEC-EPIC-4-03 | test_spec_epic_4_03.py | ✓ |
| SPEC-EPIC-5-01 | test_spec_epic_5_01.py | ✓ |
| SPEC-EPIC-5-02 | test_spec_epic_5_02.py | ✓ |
| SPEC-EPIC-5-03 | test_boundaries.py | ✓ |
| SPEC-EPIC-5-04 | test_threat_review_findings.py (mode tests) | skipped on Windows; POSIX tests exist, not run this session |
| SPEC-EPIC-5-05 | test_performance.py + test_spec_epic_5_05.py (identity) | ✓ |

Verified 2026-11-03 on Python 3.14 Windows: 552 passed, 2 skipped. Not run on Python 3.12 this session.
