"""Flagger (COMP-07): pure function returning flags for items (REQ-012)."""
from datetime import date

from raid.store import last_changed_on

STALE_DAYS = 14


def flags(items, today):
    """Return {item_id: set_of_flags} for each flagged non-Closed item.

    Flags: 'stale', 'overdue', 'unowned'.
    """
    result = {}
    for item in items:
        if item.get("status") == "Closed":
            continue
        item_flags = set()

        # Stale: last update strictly more than 14 days ago (REQ-012c)
        try:
            last = last_changed_on(item)
            if (today - last).days > STALE_DAYS:
                item_flags.add("stale")
        except (KeyError, ValueError, IndexError, TypeError):
            pass

        # Overdue: due_date strictly before today (REQ-012b)
        due = item.get("due_date")
        if due is not None:
            try:
                if date.fromisoformat(due) < today:
                    item_flags.add("overdue")
            except ValueError:
                pass

        # Unowned: empty, null, or whitespace owner (REQ-012a)
        if not (item.get("owner") or "").strip():
            item_flags.add("unowned")

        if item_flags:
            result[item["id"]] = item_flags
    return result
