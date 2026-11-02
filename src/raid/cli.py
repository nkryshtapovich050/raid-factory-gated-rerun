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
    upd_cmd = commands.add_parser("update", help="edit one or more fields of an item")
    upd_cmd.add_argument("id", help="item ID")
    upd_cmd.add_argument("--title",          help="new title")
    upd_cmd.add_argument("--description",    help="new description")
    upd_cmd.add_argument("--owner",          help="new owner (empty string clears it)")
    upd_cmd.add_argument("--severity",       help="High, Medium or Low")
    upd_cmd.add_argument("--due-date",       dest="due_date",       help="YYYY-MM-DD or empty to clear")
    upd_cmd.add_argument("--status",            help="Open or Mitigating (use `raid close` for Closed)")
    upd_cmd.add_argument("--validation-method", dest="validation_method",
                         help="Assumption only: how the assumption will be validated")
    upd_cmd.add_argument("--blocking-party",    dest="blocking_party",
                         help="Dependency only: who or what we are waiting on")
    upd_cmd.add_argument("--source-excerpt",    dest="source_excerpt", help=argparse.SUPPRESS)
    close_cmd = commands.add_parser("close", help="close an item with a mandatory reason")
    close_cmd.add_argument("id", help="item ID")
    close_cmd.add_argument("--reason", help="reason for closing (required)")
    commands.add_parser("flag", help="flag stale, overdue, and unowned items")
    commands.add_parser("summary", help="generate a markdown summary of the RAID log")
    add_cmd = commands.add_parser("add", help="add an item manually without pending.json")
    add_cmd.add_argument("--type",        dest="item_type", help="Risk/Assumption/Issue/Dependency")
    add_cmd.add_argument("--title",       help="item title")
    add_cmd.add_argument("--description", default="", help="optional description")
    add_cmd.add_argument("--owner",       help="owner name")
    add_cmd.add_argument("--severity",    default="Medium", help="High, Medium or Low")
    add_cmd.add_argument("--due-date",    dest="due_date",  help="YYYY-MM-DD")
    args = parser.parse_args(argv)

    try:
        store = LogStore.load(project_dir)
        if args.command == "review":
            return review(project_dir, store, stdin=stdin, stdout=stdout, now=now)
        if args.command == "show":
            return _show(store, args.id, stdout)
        if args.command == "close":
            return _close(store, args, stdout, now=now)
        if args.command == "flag":
            return _flag(store, stdout, today=today)
        if args.command == "summary":
            return _summary(store, stdout, today=today, project_dir=project_dir)
        if args.command == "add":
            return _add(store, args, stdout, stdin, today=today, now=now)
        if args.command == "update":
            return _update(store, args, stdout, now=now)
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


def _summary(store, stdout, *, today, project_dir):
    """REQ-013: write raid-summary-YYYY-MM-DD.md and print the filename."""
    from raid.summary import render
    content = render(store.all(), today)
    filename = f"raid-summary-{today.isoformat()}.md"
    out_path = Path(project_dir) / filename
    out_path.write_text(content, encoding="utf-8")
    print(filename, file=stdout)
    print(content, end="", file=stdout)
    return 0


_FLAG_SECTIONS = [
    ("Unowned", "unowned"),
    ("Overdue", "overdue"),
    ("Stale (no update in 14+ days)", "stale"),
]


def _flag(store, stdout, *, today):
    """REQ-012: flag stale, overdue, and unowned items; grouped output."""
    from raid.flagger import flags
    items = store.all()
    item_flags = flags(items, today)
    if not item_flags:
        print("No items require attention.", file=stdout)
        return 0
    items_by_id = {item["id"]: item for item in items}
    for section_label, flag_name in _FLAG_SECTIONS:
        flagged = [(id_, items_by_id[id_]) for id_, f in item_flags.items()
                   if flag_name in f]
        if not flagged:
            continue
        print(f"{section_label}:", file=stdout)
        for id_, item in flagged:
            print(f"  {id_}  {mask(item['title'])}", file=stdout)
    return 0


def _prompt_owner(stdin, stdout):
    """Prompt for an item owner up to 3 times; return name or None on failure."""
    for _ in range(3):
        stdout.write("Owner: ")
        stdout.flush()
        line = stdin.readline()
        if line == "":
            break
        owner = line.strip()
        if owner:
            return owner
    print("An owner is required. The item was not added.", file=stdout)
    return None


def _add(store, args, stdout, stdin, *, today, now):
    """REQ-007: add an item manually without pending.json."""
    from raid.rules import TYPES
    if not args.item_type:
        print("--type is required (Risk, Assumption, Issue, or Dependency).", file=stdout)
        return 1
    if not args.title:
        print("--title is required.", file=stdout)
        return 1
    if args.item_type not in TYPES:
        print("--type must be Risk, Assumption, Issue, or Dependency.", file=stdout)
        return 1

    owner = args.owner
    if owner is None:
        owner = _prompt_owner(stdin, stdout)
        if owner is None:
            return 1

    from raid.identity import current_user as _cu
    try:
        user = _cu(store._path.parent, stdin=stdin, stdout=stdout)
    except NameRequired:
        return 1

    try:
        store.add_item(
            type=args.item_type,
            title=args.title,
            description=args.description or "",
            owner=owner or None,
            severity=args.severity,
            due_date=args.due_date,
            source_excerpt="manually added",
            source_date=today.isoformat(),
            user=user,
            now=now,
        )
    except LogError as error:
        print(error, file=stdout)
        return 1
    return 0


def _close(store, args, stdout, *, now):
    """REQ-011: close an item with a mandatory reason."""
    if not getattr(args, "reason", None):
        print(f"A reason is required: `raid close {args.id} --reason \"...\"`", file=stdout)
        return 1

    from raid.identity import current_user, NameRequired as NR
    try:
        user = current_user(store._path.parent, stdin=None, stdout=stdout)
    except NR:
        return 1

    try:
        store.close_item(args.id.upper(), args.reason, user=user, now=now)
    except Exception as error:
        print(error, file=stdout)
        return 1
    return 0


def _update(store, args, stdout, *, now):
    """REQ-010, REQ-019: edit fields and append history entries."""
    if getattr(args, "source_excerpt", None) is not None:
        print("source_excerpt is immutable and cannot be changed.", file=stdout)
        return 1
    if getattr(args, "status", None) == "Closed":
        print("Use `raid close <id> --reason \"...\"` to close an item.", file=stdout)
        return 1

    changes = {}
    for field in ("title", "description", "owner", "severity", "due_date", "status",
                  "validation_method", "blocking_party"):
        value = getattr(args, field if field != "due_date" else "due_date", None)
        if value is not None:
            changes[field] = value or None if field in ("owner", "due_date") else value

    if not changes:
        print("No fields to update.", file=stdout)
        return 0

    from raid.identity import current_user, NameRequired as NR
    try:
        user = current_user(store._path.parent, stdin=None, stdout=stdout)
    except NR:
        return 1

    try:
        store.update_item(args.id.upper(), changes, user=user, now=now)
    except Exception as error:
        print(error, file=stdout)
        return 1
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
        ("Validation method", "validation_method"),
        ("Blocking party", "blocking_party"),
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
