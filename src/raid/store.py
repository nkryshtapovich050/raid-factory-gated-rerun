"""COMP-06 — Log Store.

Single owner of raid-log.json. All writes are atomic: write to a temp file in the
same directory, then os.replace(). See ADR-001.

fsync scope note (ADR-001): os.replace() provides atomicity at the filesystem
rename level. fsync() (durability against power loss before the kernel flushes)
is out of scope for v1 per ADR-001, which does not require it.
"""
import json
import os
from pathlib import Path

LOG_FILE = Path("raid-log.json")

_TYPE_PREFIX = {
    "Risk": "R",
    "Assumption": "A",
    "Issue": "I",
    "Dependency": "D",
}


def load(path: Path = LOG_FILE) -> list[dict]:
    """Return the list of RAID items from *path*. Returns [] if the file does not exist."""
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(
            f"{path} contains data in an unexpected format (expected a JSON array). "
            "If this is from a previous version, back it up and delete it."
        )
    return data


def save(items: list[dict], path: Path = LOG_FILE) -> None:
    """Write *items* to *path* atomically: temp file → os.replace().

    Tests must pass a path inside tmp_path; never call save() without an
    explicit path in a test, to avoid touching the real raid-log.json.
    """
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def next_id(item_type: str, path: Path = LOG_FILE) -> str:
    """Return the next unused ID for *item_type* (e.g. 'R-003')."""
    if item_type not in _TYPE_PREFIX:
        raise ValueError(f"Unknown type: '{item_type}'; must be one of {sorted(_TYPE_PREFIX)}")
    prefix = _TYPE_PREFIX[item_type]
    items = load(path)
    used = [
        int(i["id"].split("-")[1])
        for i in items
        if isinstance(i.get("id"), str) and i["id"].startswith(prefix + "-")
    ]
    return f"{prefix}-{max(used, default=0) + 1:03d}"


def append_history(item: dict, change: dict) -> None:
    """Append *change* to item['change_history'] in memory. No I/O."""
    item.setdefault("change_history", []).append(change)
