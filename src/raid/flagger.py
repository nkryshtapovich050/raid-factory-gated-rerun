"""COMP-07 — Flagger.

Pure function: given one item and today's date, returns applicable flag labels.
Called per-item by CLI Entry Point; has no I/O and no side effects.
"""
from datetime import date

STALE_DAYS = 14


def compute_flags(item: dict, today: date) -> set[str]:
    """Return subset of {'UNOWNED', 'OVERDUE', 'STALE'} for *item* as of *today*.

    Closed items always return an empty set regardless of field values.
    """
    if item.get("status") == "Closed":
        return set()

    flags: set[str] = set()

    if not item.get("owner"):
        flags.add("UNOWNED")

    due = item.get("due_date")
    if due:
        try:
            if date.fromisoformat(due) < today:
                flags.add("OVERDUE")
        except (ValueError, TypeError):
            pass

    last_updated = item.get("last_updated_date")
    if last_updated:
        try:
            if (today - date.fromisoformat(last_updated)).days > STALE_DAYS:
                flags.add("STALE")
        except (ValueError, TypeError):
            pass

    return flags
