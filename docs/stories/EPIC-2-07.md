# EPIC-2-07 — No-delete enforcement

**Epic:** EPIC-2 Log Management · **Covers:** REQ-016 · **Size:** S · **Build order:** 17 of 25
**Depends on:** EPIC-2-01

**Story:** As a project manager, I want it to be impossible to delete log items through the CLI, so that the audit trail required by the client PMO is always complete.

## Acceptance criteria

1. Given the CLI's help output, when it is checked, then no `delete` or `remove` sub-command is listed.

2. When `raid delete R-001` is run, then the command exits with code 1 and the message explains that items cannot be deleted; use `raid close` to close an item.

3. After the `raid delete` attempt in criterion 2, `raid-log.json` is byte-identical to before.

4. The test suite explicitly asserts that no `delete` sub-command is registered in the CLI entry point (REQ-016).

## Notes

`raid close` is the terminal state transition (REQ-011). This story can be built as soon as the CLI's command structure exists (EPIC-2-01 defines it); it does not depend on closed items existing.
