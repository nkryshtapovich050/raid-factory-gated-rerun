"""Summary renderer (COMP-08): markdown string, at most 50 lines (REQ-013)."""
from datetime import timedelta

from raid.flagger import flags
from raid.rules import mask
from raid.store import created_on

_SEV_ORDER = {"High": 0, "Medium": 1, "Low": 2}
_MAX_ITEMS_PER_SECTION = 5


def render(items, today):
    """Render a markdown summary. Returns a string with at most 50 lines."""
    sections = _build_sections(items, today)
    lines = _format(sections)
    return "\n".join(lines) + "\n"


def _build_sections(items, today):
    week_ago = today - timedelta(days=7)
    item_flags = flags(items, today)

    def _sev_key(item):
        return (_SEV_ORDER.get(item.get("severity"), 99), created_on(item))

    top_risks = sorted(
        [i for i in items if i["type"] == "Risk" and i["status"] != "Closed"],
        key=_sev_key,
    )
    new_items = [
        i for i in items if i["status"] != "Closed" and created_on(i) >= week_ago
    ]
    overdue = [i for i in items if "overdue" in item_flags.get(i["id"], set())]
    unowned = [i for i in items if "unowned" in item_flags.get(i["id"], set())]
    needs = [
        i for i in items
        if i.get("status") in ("Open", "Mitigating") and i["id"] in item_flags
    ]

    return [
        ("## Top Risks",            top_risks, "risk"),
        ("## New This Week",        new_items, "general"),
        ("## Overdue",              overdue,   "general"),
        ("## Unowned Items",        unowned,   "general"),
        ("## Needs a Decision",     needs,     "general"),
    ]


def _format_item(item):
    return f"- {item['id']} {mask(item['title'])} ({item['type']}, {item['severity']})"


def _format(sections):
    lines = []
    for idx, (header, items, _kind) in enumerate(sections):
        if idx > 0:
            lines.append("")
        lines.append(header)
        shown = items[:_MAX_ITEMS_PER_SECTION]
        rest = len(items) - len(shown)
        if shown:
            for item in shown:
                lines.append(_format_item(item))
            if rest > 0:
                lines.append(f"{rest} more item{'s' if rest != 1 else ''} in the log")
        else:
            lines.append("None.")

    # If total lines > 50, trim further (unlikely with 5-item cap, but enforced)
    while len(lines) > 50:
        # Drop the last non-header, non-None, non-"more" item line
        removed = False
        for i in range(len(lines) - 1, -1, -1):
            if lines[i].startswith("- "):
                lines.pop(i)
                removed = True
                break
        if not removed:
            break

    return lines
