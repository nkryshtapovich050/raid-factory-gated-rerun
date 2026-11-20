"""COMP-02 — CLI Entry Point.

Parses subcommands and dispatches to the appropriate component.
Entry point: raid.cli:entry (see pyproject.toml).

Each cmd_* function accepts explicit paths/dates so tests can inject
fixtures without touching the real raid-log.json.
"""
import argparse
import sys
from datetime import date
from pathlib import Path

from raid import store
from raid.flagger import compute_flags

_LOG = store.LOG_FILE

# ------------------------------------------------------------------
# raid list
# ------------------------------------------------------------------

def cmd_list(
    all_items: bool = False,
    owner: str | None = None,
    today: date | None = None,
    log_path: Path = _LOG,
) -> int:
    if today is None:
        today = date.today()
    items = store.load(log_path)
    if not all_items:
        items = [i for i in items if i.get("status") != "Closed"]
    if owner:
        items = [i for i in items if owner.lower() in (i.get("owner") or "").lower()]
    if not items:
        print("No items.")
        return 0
    _print_list(items, today)
    return 0


def _print_list(items: list[dict], today: date) -> None:
    hdr = f"{'ID':<8}{'Type':<13}{'Title':<42}{'Owner':<16}{'Sev':<8}{'Status':<12}Flags"
    print(hdr)
    print("-" * len(hdr))
    for item in items:
        flags = " ".join(f"[{f}]" for f in sorted(compute_flags(item, today)))
        print(
            f"{item['id']:<8}"
            f"{item['type']:<13}"
            f"{item['title'][:40]:<42}"
            f"{(item.get('owner') or '-'):<16}"
            f"{item['severity']:<8}"
            f"{item['status']:<12}"
            f"{flags}"
        )


# ------------------------------------------------------------------
# raid show
# ------------------------------------------------------------------

def cmd_show(item_id: str, log_path: Path = _LOG) -> int:
    items = store.load(log_path)
    matches = [i for i in items if i["id"] == item_id]
    if not matches:
        print(f"Error: no item with ID '{item_id}'", file=sys.stderr)
        return 1
    item = matches[0]
    for key, val in item.items():
        if key == "change_history":
            print(f"change_history: {len(val)} entries")
            for entry in val:
                print(
                    f"  [{entry.get('changed_date','')}] "
                    f"{entry.get('field','')}: "
                    f"{entry.get('old_value','')} → {entry.get('new_value','')}"
                )
        else:
            print(f"{key}: {val}")
    return 0


# ------------------------------------------------------------------
# raid update
# ------------------------------------------------------------------

_SYSTEM_FIELDS = {"id", "created_date", "change_history", "closed_date", "close_reason"}

def cmd_update(
    item_id: str,
    assignments: list[str],
    today: date | None = None,
    log_path: Path = _LOG,
) -> int:
    if today is None:
        today = date.today()
    today_str = today.isoformat()

    items = store.load(log_path)
    idx = next((i for i, x in enumerate(items) if x["id"] == item_id), None)
    if idx is None:
        print(f"Error: no item with ID '{item_id}'", file=sys.stderr)
        return 1

    item = items[idx]
    if item.get("status") == "Closed":
        print(f"Error: '{item_id}' is Closed and cannot be updated", file=sys.stderr)
        return 1

    for assignment in assignments:
        if "=" not in assignment:
            print(f"Error: invalid assignment '{assignment}'; expected field=value", file=sys.stderr)
            return 1
        field, _, value = assignment.partition("=")
        field = field.strip()
        if field in _SYSTEM_FIELDS:
            print(f"Error: '{field}' is a system field and cannot be updated", file=sys.stderr)
            return 1
        old = item.get(field)
        # Type coercion for boolean field
        if field == "client_action":
            value = value.strip().lower() in ("true", "1", "yes")
        item[field] = value
        store.append_history(item, {
            "field": field,
            "old_value": old,
            "new_value": value,
            "changed_date": today_str,
        })

    item["last_updated_date"] = today_str
    store.save(items, log_path)
    print(f"Updated {item_id}")
    return 0


# ------------------------------------------------------------------
# raid close
# ------------------------------------------------------------------

def cmd_close(
    item_id: str,
    reason: str,
    today: date | None = None,
    log_path: Path = _LOG,
) -> int:
    if today is None:
        today = date.today()
    today_str = today.isoformat()

    items = store.load(log_path)
    idx = next((i for i, x in enumerate(items) if x["id"] == item_id), None)
    if idx is None:
        print(f"Error: no item with ID '{item_id}'", file=sys.stderr)
        return 1
    item = items[idx]
    if item.get("status") == "Closed":
        print(f"Error: '{item_id}' is already Closed", file=sys.stderr)
        return 1
    old_status = item["status"]
    item["status"] = "Closed"
    item["closed_date"] = today_str
    item["close_reason"] = reason
    item["last_updated_date"] = today_str
    store.append_history(item, {
        "field": "status",
        "old_value": old_status,
        "new_value": "Closed",
        "changed_date": today_str,
    })
    store.save(items, log_path)
    print(f"Closed {item_id}")
    return 0


# ------------------------------------------------------------------
# raid add
# ------------------------------------------------------------------

_VALID_TYPES = {"Risk", "Assumption", "Issue", "Dependency"}
_VALID_SEVERITIES = {"High", "Medium", "Low"}


def cmd_add(
    item_type: str,
    title: str,
    owner: str | None = None,
    severity: str = "Medium",
    due: str | None = None,
    description: str = "",
    today: date | None = None,
    log_path: Path = _LOG,
) -> int:
    if today is None:
        today = date.today()
    today_str = today.isoformat()

    if item_type not in _VALID_TYPES:
        print(
            f"Error: invalid type '{item_type}'; must be one of {sorted(_VALID_TYPES)}",
            file=sys.stderr,
        )
        return 1
    if severity not in _VALID_SEVERITIES:
        print(
            f"Error: invalid severity '{severity}'; must be one of {sorted(_VALID_SEVERITIES)}",
            file=sys.stderr,
        )
        return 1

    new_id = store.next_id(item_type, log_path)
    item: dict = {
        "id": new_id,
        "type": item_type,
        "title": title,
        "description": description,
        "owner": owner or None,
        "severity": severity,
        "status": "Open",
        "due_date": due,
        "source_excerpt": "",
        "created_date": today_str,
        "last_updated_date": today_str,
        "closed_date": None,
        "close_reason": None,
        "client_action": False,
        "change_history": [],
    }
    if item_type == "Assumption":
        item["validation_method"] = ""
    if item_type == "Dependency":
        item["waiting_on"] = ""

    items = store.load(log_path)
    items.append(item)
    store.save(items, log_path)
    print(f"Added {new_id}")
    return 0


# ------------------------------------------------------------------
# raid flag
# ------------------------------------------------------------------

def cmd_flag(today: date | None = None, log_path: Path = _LOG) -> int:
    if today is None:
        today = date.today()
    items = store.load(log_path)
    flagged = [(i, compute_flags(i, today)) for i in items]
    flagged = [(i, fl) for i, fl in flagged if fl]
    if not flagged:
        print("No flagged items.")
        return 0
    _print_list([i for i, _ in flagged], today)
    return 0


# ------------------------------------------------------------------
# raid summary
# ------------------------------------------------------------------

def cmd_summary(stdout: bool = False, today: date | None = None, log_path: Path = _LOG) -> int:
    from raid.summary import META_FILE, run as _run
    return _run(stdout=stdout, log_path=log_path, meta_path=META_FILE, today=today)


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="raid", description="RAID Log Manager")
    sub = p.add_subparsers(dest="command")

    sub.add_parser("review", help="Review pending.json proposals")

    lp = sub.add_parser("list", help="List RAID items")
    lp.add_argument("--all", action="store_true", help="Include closed items")
    lp.add_argument("--owner", metavar="NAME", help="Filter by owner (substring, case-insensitive)")

    sp = sub.add_parser("show", help="Show one item in full")
    sp.add_argument("id", metavar="ID")

    up = sub.add_parser("update", help="Update item fields")
    up.add_argument("id", metavar="ID")
    up.add_argument("assignments", nargs="+", metavar="field=value")

    cp = sub.add_parser("close", help="Close an item")
    cp.add_argument("id", metavar="ID")
    cp.add_argument("--reason", required=True, metavar="TEXT")

    ap = sub.add_parser("add", help="Manually add an item")
    ap.add_argument("--type", required=True, dest="item_type", metavar="TYPE")
    ap.add_argument("--title", required=True, metavar="TITLE")
    ap.add_argument("--owner", metavar="NAME")
    ap.add_argument("--severity", default="Medium", metavar="LEVEL")
    ap.add_argument("--due", metavar="YYYY-MM-DD")
    ap.add_argument("--description", default="", metavar="TEXT")

    sub.add_parser("flag", help="List flagged items")

    summ = sub.add_parser("summary", help="Generate weekly RAID summary")
    summ.add_argument("--stdout", action="store_true", help="Print to stdout instead of file")

    return p


def entry() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        sys.exit(1)

    today = date.today()
    # Read store.LOG_FILE dynamically so tests can monkeypatch it.
    log = store.LOG_FILE

    if args.command == "review":
        from raid.review import run
        sys.exit(run(log_path=log))
    elif args.command == "list":
        sys.exit(cmd_list(all_items=args.all, owner=args.owner, today=today, log_path=log))
    elif args.command == "show":
        sys.exit(cmd_show(args.id, log_path=log))
    elif args.command == "update":
        sys.exit(cmd_update(args.id, args.assignments, today=today, log_path=log))
    elif args.command == "close":
        sys.exit(cmd_close(args.id, args.reason, today=today, log_path=log))
    elif args.command == "add":
        sys.exit(cmd_add(
            item_type=args.item_type,
            title=args.title,
            owner=args.owner,
            severity=args.severity,
            due=args.due,
            description=args.description,
            today=today,
            log_path=log,
        ))
    elif args.command == "flag":
        sys.exit(cmd_flag(today=today, log_path=log))
    elif args.command == "summary":
        sys.exit(cmd_summary(stdout=args.stdout, today=today, log_path=log))
