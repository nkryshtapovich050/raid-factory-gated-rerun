"""CLI (COMP-03): parses commands, prints results, sets exit codes."""
import argparse
import sys
from datetime import datetime, time
from pathlib import Path

from raid.identity import NameRequired
from raid.review import review
from raid.rules import mask
from raid.store import LogError, LogStore

LIST_COLUMNS = (
    ("ID", "id"),
    ("Type", "type"),
    ("Title", "title"),
    ("Owner", "owner"),
    ("Severity", "severity"),
    ("Due date", "due_date"),
    ("Status", "status"),
)


def main(argv, *, today, stdin, stdout, project_dir, now=None):
    """Run one command. Returns 0 on success, 1 on a refused or failed action.

    `today` is the date the rules use; `now` is the date and time written to
    history. Without `now` the time is midnight of `today`. Both must be the same day.
    """
    if now is None:
        now = datetime.combine(today, time.min)
    elif now.date() != today:
        raise ValueError(f"now ({now.isoformat()}) is not on today's date ({today.isoformat()})")

    parser = argparse.ArgumentParser(prog="raid", description="RAID Log Manager")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("review", help="decide each proposal in pending.json")
    list_cmd = commands.add_parser("list", help="list the items in this folder's log")
    list_cmd.add_argument("--type",     dest="type_filter",     metavar="TYPE",
                          help="show only items of this type (Risk/Assumption/Issue/Dependency)")
    list_cmd.add_argument("--owner",    dest="owner_filter",    metavar="OWNER",
                          help="show only items owned by OWNER (exact, case-insensitive)")
    list_cmd.add_argument("--status",   dest="status_filter",   metavar="STATUS",
                          help="show items with this status (Open/Mitigating/Closed); default excludes Closed")
    list_cmd.add_argument("--severity", dest="severity_filter", metavar="SEVERITY",
                          help="show only items with this severity (High/Medium/Low)")
    show_cmd = commands.add_parser("show", help="show all fields and history of one item")
    show_cmd.add_argument("id", help="item ID (e.g. R-001, case-insensitive)")
    args = parser.parse_args(argv)

    try:
        store = LogStore.load(project_dir)
        if args.command == "review":
            return review(project_dir, store, stdin=stdin, stdout=stdout, now=now)
        if args.command == "show":
            return _show(store, args.id, stdout)
        return _list(store, stdout,
                     owner=getattr(args, "owner_filter", None),
                     type_filter=getattr(args, "type_filter", None),
                     status_filter=getattr(args, "status_filter", None),
                     severity_filter=getattr(args, "severity_filter", None))
    except (LogError, NameRequired) as error:
        print(error, file=stdout)
        return 1


def _list(store, stdout, *, owner=None, type_filter=None, status_filter=None, severity_filter=None):
    # REQ-008: --owner "" is invalid; use `raid flag` for unowned items
    if owner is not None and not owner.strip():
        print("--owner cannot be empty. Use `raid flag` to find unowned items.", file=stdout)
        return 1

    items = store.all()

    # Default: exclude Closed; --status Closed shows them; explicit status filters as-is
    if status_filter is None:
        items = [i for i in items if i.get("status") != "Closed"]
    else:
        items = [i for i in items if i.get("status") == status_filter]

    if type_filter:
        items = [i for i in items if i.get("type") == type_filter]

    if owner is not None:
        items = [i for i in items if (i.get("owner") or "").lower() == owner.lower()]

    if severity_filter:
        items = [i for i in items if i.get("severity") == severity_filter]

    if not items:
        print("No items found.", file=stdout)
        return 0

    rows = [[mask(item[key] or "-") for _, key in LIST_COLUMNS] for item in items]
    header = [label for label, _ in LIST_COLUMNS]
    widths = [max(len(row[i]) for row in [header, *rows]) for i in range(len(header))]
    for row in [header, *rows]:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip(),
              file=stdout)
    return 0


def _show(store, item_id, stdout):
    """REQ-009: print all fields and history of one item."""
    # Case-insensitive lookup
    target = item_id.upper()
    item = next((i for i in store.all() if i.get("id", "").upper() == target), None)
    if item is None:
        print(f"No item {mask(item_id)} found in the log.", file=stdout)
        return 1

    # Core fields
    for label, key in (
        ("ID", "id"), ("Type", "type"), ("Title", "title"),
        ("Description", "description"), ("Owner", "owner"),
        ("Severity", "severity"), ("Status", "status"),
        ("Due date", "due_date"), ("Closed date", "closed_date"),
        ("Close reason", "close_reason"),
    ):
        value = item.get(key)
        if value:
            print(f"  {label}: {mask(value)}", file=stdout)

    # Source(s)
    sources = item.get("sources") or []
    for src in sources:
        print(f"  Source date: {src.get('date', '-')}", file=stdout)
        print(f"  Source excerpt:", file=stdout)
        from raid.rules import mask_long_text
        print(f"    {mask_long_text(src.get('excerpt', ''))}", file=stdout)

    # History
    history = item.get("history") or []
    if not history:
        print("  History: (none)", file=stdout)
    else:
        print("  History:", file=stdout)
        for entry in history:
            ts = entry.get("timestamp", "?")
            user = entry.get("user", "?")
            kind = entry.get("kind", "?")
            if kind == "updated":
                field = entry.get("field", "?")
                old = entry.get("old", "-")
                new = entry.get("new", "-")
                print(f"    {ts}  {mask(user)}  {kind}: {field} {mask(str(old))} → {mask(str(new))}", file=stdout)
            else:
                print(f"    {ts}  {mask(user)}  {kind}", file=stdout)
    return 0


def entry():
    """Console command `raid`: the system clock, read once, and the current folder (REQ-010)."""
    now = datetime.now()
    return main(
        sys.argv[1:],
        today=now.date(),
        now=now,
        stdin=sys.stdin,
        stdout=sys.stdout,
        project_dir=Path.cwd(),
    )
