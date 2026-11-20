"""COMP-04 — Review Flow.

Orchestrates the two-step gate: validate pending.json → present each proposal
to the user (accept / edit / reject) → write accepted items to the log via
COMP-06. Calls COMP-05 for duplicate detection and COMP-03 for validation.

Accepts an injectable input_fn for testing (default: built-in input()).
"""
import sys
from datetime import date
from pathlib import Path

from raid import store, validator
from raid.dedup import find_duplicates

PENDING = Path("pending.json")


def _get(prompt: str, input_fn) -> str:
    print(prompt, end="", flush=True)
    return input_fn()


def _show(proposal: dict) -> None:
    print(
        f"\n  [{proposal['type']}] {proposal['title']}"
        f"\n  Severity: {proposal['severity']}  "
        f"Owner: {proposal.get('owner') or '-'}"
        f"\n  Excerpt: {proposal.get('source_excerpt', '')[:120]}"
    )


def _edit(proposal: dict, input_fn) -> dict:
    p = dict(proposal)
    editable = ["type", "title", "description", "owner", "severity", "due_date"]
    while True:
        field = _get(
            f"  Field to edit ({', '.join(editable)}): ", input_fn
        ).strip()
        if field not in editable:
            print(f"  Unknown field. Choose from: {', '.join(editable)}")
            continue
        value = _get(f"  New value for '{field}' (empty clears owner/due_date): ", input_fn)
        if field in ("owner", "due_date") and value.strip() == "":
            p[field] = None
        else:
            p[field] = value.strip() if value.strip() else p.get(field)
        return p


def _build_item(proposal: dict, new_id: str, today: str, **extra) -> dict:
    item = {
        "id": new_id,
        "type": proposal["type"],
        "title": proposal["title"],
        "description": proposal.get("description", ""),
        "owner": proposal.get("owner") or None,
        "severity": proposal.get("severity", "Medium"),
        "status": "Open",
        "due_date": proposal.get("due_date"),
        "source_excerpt": proposal.get("source_excerpt", ""),
        "created_date": today,
        "last_updated_date": today,
        "closed_date": None,
        "close_reason": None,
        "client_action": False,
        "change_history": [],
    }
    if proposal["type"] == "Assumption":
        item["validation_method"] = extra.get("validation_method", "")
    if proposal["type"] == "Dependency":
        item["waiting_on"] = extra.get("waiting_on", "")
    return item


def run(
    pending_path: Path = PENDING,
    log_path: Path = store.LOG_FILE,
    input_fn=None,
    today: str | None = None,
) -> int:
    """Run the interactive review loop. Returns 0 on success, 1 on validation error."""
    if input_fn is None:
        input_fn = input
    if today is None:
        today = date.today().isoformat()

    try:
        proposals = validator.validate_pending(pending_path)
    except validator.ValidationError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if not proposals:
        print("Nothing to review.")
        return 0

    items = store.load(log_path)

    for proposal in list(proposals):
        proposal = dict(proposal)

        # Duplicate detection
        dupes = find_duplicates(proposal, items)
        if dupes:
            print(f"\n⚠ Possible duplicate(s) for: {proposal['title']}")
            for d in dupes:
                print(f"  Existing {d['id']}: {d['title']}")
            choice = _get("  [m]erge / [k]eep-both / [r]eject? ", input_fn).strip().lower()
            if choice == "r":
                continue
            if choice == "m":
                target = next(i for i in items if i["id"] == dupes[0]["id"])
                for k in ("description", "owner", "severity", "due_date"):
                    if proposal.get(k):
                        target[k] = proposal[k]
                target["last_updated_date"] = today
                store.append_history(target, {
                    "field": "merge",
                    "old_value": None,
                    "new_value": f"merged from: {proposal['title']}",
                    "changed_date": today,
                })
                items = [target if i["id"] == target["id"] else i for i in items]
                store.save(items, log_path)
                items = store.load(log_path)
                continue
            # "k" falls through to normal accept

        # Normal accept / edit / reject
        _show(proposal)
        while True:
            choice = _get("Accept, edit or reject? (a/e/r): ", input_fn).strip().lower()
            if choice == "r":
                break
            if choice == "e":
                proposal = _edit(proposal, input_fn)
                _show(proposal)
                continue
            if choice == "a":
                extra = {}
                if proposal["type"] == "Assumption":
                    extra["validation_method"] = _get(
                        "  Validation method (how will this be checked)?"
                        " [leave blank to skip]: ",
                        input_fn,
                    ).strip()
                elif proposal["type"] == "Dependency":
                    extra["waiting_on"] = _get(
                        "  Waiting on (who/what)? [leave blank to skip]: ",
                        input_fn,
                    ).strip()
                new_id = store.next_id(proposal["type"], log_path)
                item = _build_item(proposal, new_id, today, **extra)
                items = store.load(log_path)
                items.append(item)
                store.save(items, log_path)
                items = store.load(log_path)
                print(f"  Added {new_id}")
                break

    return 0
