# EPIC-1-03 — Source excerpt stored and immutable

**Epic:** EPIC-1 Extraction & Review · **Covers:** REQ-017 · **Size:** S · **Build order:** 6 of 25
**Depends on:** EPIC-1-01

**Story:** As a delivery manager, I want every accepted item to store the exact text it came from and for that text to be locked, so that I can show the client what was actually said when they challenge an item.

## Acceptance criteria

1. Given a proposal with source_excerpt="Tom said the client security review for the new cloud tenant hasn't started; Lena thinks it could take 3-4 weeks. If it slips past 28 Oct we miss the cutover window.", when the proposal is accepted, then `raid show R-001` displays that exact excerpt, character for character.

2. Given accepted item R-001, when `raid update R-001 --source-excerpt "changed text"` is run, then the command exits with code 1 with a message that `source_excerpt` is immutable, and `raid show R-001` still shows the original excerpt.

3. Given `raid show R-001` is run, then `raid-log.json` is byte-identical before and after the command.

## Notes

`source_excerpt` is a required field in `pending.json` (REQ-002 validates this). The field is stored exactly as given by the extraction output; the Python CLI does not parse or modify it.
