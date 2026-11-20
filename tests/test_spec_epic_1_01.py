"""SPEC-EPIC-1-01 — Extract proposals from notes file.
Story EPIC-1-01. Covers REQ-001, REQ-016.

/raid-extract is a Claude Code slash command, not Python code.
All tests in this file require an active Claude Code session and are
verified manually. Results are recorded in docs/reviews/stage-5-review.md.
"""
import pytest


@pytest.mark.skip(reason="manual: requires Claude Code session — see stage-5-review.md")
def test_extract_happy_path():
    pass


@pytest.mark.skip(reason="manual: requires Claude Code session")
def test_extract_specific_items_from_sample_notes():
    pass


@pytest.mark.skip(reason="manual: requires Claude Code session")
def test_extract_missing_file_error():
    pass


@pytest.mark.skip(reason="manual: requires Claude Code session")
def test_extract_does_not_touch_log():
    pass


@pytest.mark.skip(reason="manual: requires Claude Code session")
def test_extract_injection_resistance():
    pass
