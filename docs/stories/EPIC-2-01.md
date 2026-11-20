# EPIC-2-01 — List and show items

**Story:** As a project manager, I want to run `raid list` to see all open items and `raid show <id>` to see a single item in full detail, so that I can quickly find my items and verify their source and history.

**Parent epic:** EPIC-2

**Covers:** REQ-013

**Size:** S

**Dependencies:** EPIC-1-02

---

## Acceptance criteria

**AC1 — raid list: open items shown, closed excluded by default**
Given `raid-log.json` contains R-001 (Open), A-001 (Open), and I-001 (Closed),
when `raid list` runs,
then R-001 and A-001 are listed with at minimum: ID, type, title, owner, severity, status;
I-001 is not shown.

**AC2 — raid list --all: closed items included**
Given the same log,
when `raid list --all` runs,
then R-001, A-001, and I-001 are all shown.

**AC3 — raid show: all fields displayed including source excerpt and change history**
Given R-001 with `source_excerpt="the client security review for the new cloud tenant hasn't started"` and `change_history=[]`,
when `raid show R-001` runs,
then the output displays every field including `source_excerpt` and `change_history`.

**AC4 — raid show: unknown ID returns error**
Given no item with ID R-999,
when `raid show R-999` runs,
then the CLI exits non-zero and prints a message stating R-999 does not exist.
