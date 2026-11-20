# ADR-001: Single-file JSON storage with atomic write

**Status:** Accepted

**Owner:** Architecture (Stage 3)

**Source and freshness:** `docs/requirements.md` REQ-004, REQ-005, REQ-015, NFR-002, NFR-004. Last reviewed: 2026-11-20.

**Review trigger:** Re-evaluate if the log regularly exceeds 10,000 items, if multi-user concurrent writes become a requirement, or if the project adds a web UI.

---

## Decision

Store the entire RAID log in a single JSON file (`raid-log.json`) in the project directory. Persist all writes atomically using the write-to-temp-then-`os.replace()` pattern:

1. Serialize the updated item list to a temp file in the same directory (same filesystem).
2. Call `os.replace(temp, target)` — atomic on POSIX; near-atomic on Windows (replaces the target in a single directory operation).
3. If the process dies between steps 1 and 2, the original file is untouched.

Metadata (`last_summary_date`) is stored in a separate sidecar file `raid-meta.json` using the same atomic write pattern.

---

## Alternatives considered

**1. SQLite (`raid.db`)**
- Pro: relational queries, concurrent read access, built-in ACID transactions.
- Con: harder to inspect and diff in a text editor or git; adds a database abstraction layer for a single-user tool; `sqlite3` stdlib module is available but the schema migration story adds complexity; binary format is harder to audit by eye (conflicts with NFR-004's auditability goal of human-readable records).
- Rejected: overkill for a single-user, single-project log. The log is expected to stay well under 10,000 items.

**2. Append-only JSONL (one item per line)**
- Pro: crash-safe appends (no rewrite needed), easy streaming.
- Con: updates and closes require a full rewrite anyway (must rewrite the item in place); ordering becomes complex; standard JSON tools don't work on JSONL without preprocessing.
- Rejected: provides no meaningful write-safety benefit over atomic JSON rewrite for a single-user workload, while adding parsing complexity.

**3. Event-sourced log (append-only change events)**
- Pro: natural audit trail (every event is durable), simple appends.
- Con: current-state queries require replaying all events; complexity far exceeds the tool's scope; reading a single item's current state becomes non-trivial.
- Rejected: disproportionate complexity. The `change_history` field inside each JSON item provides the same audit capability without event-sourcing infrastructure.

---

## Consequences

**Positive:**
- Human-readable and git-diffable: the delivery manager can open `raid-log.json` in any text editor.
- Crash-safe: `os.replace()` is atomic on the target filesystem; partial writes leave the previous file intact.
- Zero external dependencies: Python `json` stdlib is sufficient.
- Satisfies NFR-004: change history is embedded in each item, not in a separate audit table.

**Negative:**
- Full file is rewritten on every update (acceptable for expected log sizes of <1,000 items; meets NFR-001).
- No concurrent write protection: if two processes write simultaneously, one write is lost. Acceptable for the single-user scope; must be revisited if multi-user is added.
- Not queryable via SQL without loading the full JSON.

---

## Agent-readable summary

The RAID log is stored in `raid-log.json` as a single JSON array. All writes use write-to-temp-then-`os.replace()`. Do not introduce a database, append-only log, or in-place write pattern. If concurrent writes or large-scale queries are needed, file a new ADR before changing the storage layer.

**Driven by:** REQ-004, REQ-005, REQ-015, NFR-002, NFR-004
