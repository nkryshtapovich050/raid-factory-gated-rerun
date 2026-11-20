# Epics — RAID Log Manager v1

_Stage 2 output. Sources: `docs/requirements.md`, stakeholder interviews._

---

## EPIC-1 — Extraction & Review

**Goal:** A delivery manager can paste meeting notes into `/raid-extract`, review the proposals with `raid review`, and have confirmed items land in `raid-log.json` with stable IDs, all required fields, and an atomic write.

**REQ/NFR covered:** REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-015, REQ-016

**Sequence rationale:** Must come first. Establishes the data model (`raid-log.json` schema) and the two-step extraction-then-review gate that all other epics depend on. Nothing else can be built without items in the log.

---

## EPIC-2 — Log Management

**Goal:** A project manager can view the full log, see item details with source excerpts and change history, update fields, close items with a reason, and manually add items — all without deleting records.

**REQ/NFR covered:** REQ-010, REQ-011, REQ-013, REQ-014, NFR-004

**Sequence rationale:** Builds directly on the items produced by EPIC-1. These are the day-to-day maintenance commands; they must exist before flags, duplicates, or the summary can be meaningful.

---

## EPIC-3 — Flags & Duplicates

**Goal:** Items are automatically marked [UNOWNED], [OVERDUE], or [STALE] in list output; `raid flag` surfaces them in one command; `raid list --owner` filters to one person; and `raid review` catches likely duplicate proposals before they enter the log.

**REQ/NFR covered:** REQ-007, REQ-008, REQ-009, REQ-017

**Sequence rationale:** Depends on EPIC-2 (needs items in the log to flag) and EPIC-1-02 (duplicate detection runs inside `raid review`). Flags are also consumed by the weekly summary in EPIC-4, so EPIC-3 must be complete first.

---

## EPIC-4 — Weekly Summary

**Goal:** Running `raid summary` generates a ≤500-word markdown document covering top risks, new items, overdue/stale items, blocked dependencies, and client action items — ready to send to a sponsor in one step.

**REQ/NFR covered:** REQ-012, NFR-005

**Sequence rationale:** Depends on flags from EPIC-3 (overdue/stale sections) and log entries from EPIC-1 and EPIC-2. The final user-facing deliverable; built last of the product features.

---

## EPIC-5 — Data Safety & Quality Gates

**Goal:** The CI pipeline enforces ≥80% test coverage, zero network calls, cross-platform compatibility, and a performance budget of ≤2 s per command on 1,000-item logs; a crash-safety test confirms atomic writes.

**REQ/NFR covered:** NFR-001, NFR-002, NFR-003, NFR-006, NFR-007

**Sequence rationale:** Cross-cutting. The atomic write pattern (REQ-015) is implemented as part of EPIC-1-02; this epic adds the CI-enforced quality gates and the crash-safety test. Can be worked on in parallel with EPIC-3/4 once EPIC-2 is complete.

---

## Not mapped

_None. All REQ and NFR are mapped to an epic above._
