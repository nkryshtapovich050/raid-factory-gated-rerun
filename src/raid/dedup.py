"""COMP-05 — Dedup Engine.

Stateless fuzzy-title duplicate detection using difflib.SequenceMatcher.
See ADR-003: threshold 0.80, type-scoped, no network or model calls.
"""
from difflib import SequenceMatcher

SIMILARITY_THRESHOLD = 0.80


def _normalise(s: str) -> str:
    return s.strip().lower()


def find_duplicates(proposal: dict, existing: list[dict]) -> list[dict]:
    """Return existing items of the same type whose normalised title is >= SIMILARITY_THRESHOLD similar."""
    prop_type = proposal.get("type")
    prop_norm = _normalise(proposal.get("title", ""))
    return [
        item for item in existing
        if item.get("type") == prop_type
        and SequenceMatcher(
            None, prop_norm, _normalise(item.get("title", ""))
        ).ratio() >= SIMILARITY_THRESHOLD
    ]
