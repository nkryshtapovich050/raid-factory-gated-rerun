"""COMP-08 — Summary Generator.

Builds the five-section markdown RAID summary. Writes output atomically.
Reads/writes raid-meta.json for last_summary_date tracking.
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

from raid import store
from raid.flagger import compute_flags

META_FILE = Path("raid-meta.json")


def _load_meta(meta_path: Path) -> dict:
    if not meta_path.exists():
        return {}
    try:
        return json.loads(meta_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _save_meta(meta: dict, meta_path: Path) -> None:
    tmp = meta_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    os.replace(tmp, meta_path)


def _word_count(text: str) -> int:
    return len(text.split())


def _build(items: list[dict], last_summary_date: str | None, today: date) -> str:
    lines: list[str] = [f"# RAID Summary — {today.strftime('%d %B %Y')}\n"]

    # 1. Top risks
    lines.append("\n## Top Risks\n")
    risks = [i for i in items if i["type"] == "Risk" and i["status"] != "Closed"]
    risks.sort(key=lambda x: {"High": 0, "Medium": 1, "Low": 2}.get(x["severity"], 9))
    if risks:
        for r in risks:
            owner = f" (owner: {r['owner']})" if r.get("owner") else ""
            lines.append(f"- **{r['title']}** [{r['severity']}]{owner}")
    else:
        lines.append("_No open risks._")

    # 2. New since last summary
    lines.append("\n## New Since Last Summary\n")
    if last_summary_date:
        new = [i for i in items if (i.get("created_date") or "") > last_summary_date]
    else:
        new = list(items)
    if new:
        for ni in new:
            lines.append(f"- [{ni['type']}] {ni['title']}")
    else:
        lines.append("_Nothing new since last summary._")

    # 3. Overdue and stale
    lines.append("\n## Overdue and Stale\n")
    health_flags = {"OVERDUE", "STALE"}
    flagged = [i for i in items if compute_flags(i, today) & health_flags]
    if flagged:
        for fi in flagged:
            fl = compute_flags(fi, today) & health_flags
            lines.append(f"- {fi['title']} [{', '.join(sorted(fl))}]")
    else:
        lines.append("_No overdue or stale items._")

    # 4. Blocked dependencies
    lines.append("\n## Blocked Dependencies\n")
    blocked = [
        i for i in items
        if i["type"] == "Dependency" and i["status"] != "Closed" and i.get("waiting_on")
    ]
    if blocked:
        for b in blocked:
            lines.append(f"- {b['title']} — waiting on {b['waiting_on']}")
    else:
        lines.append("_No blocked dependencies._")

    # 5. Client action required
    lines.append("\n## Client Action Required\n")
    client = [i for i in items if i.get("client_action") and i["status"] != "Closed"]
    if client:
        for c in client:
            lines.append(f"- {c['title']}")
    else:
        lines.append("_No items require client action._")

    prose = "\n".join(lines)

    # Reference table (IDs here, not in prose)
    table_lines = ["\n---\n", "| ID | Title | Status |", "|---|---|---|"]
    for i in sorted(items, key=lambda x: x.get("id", "")):
        table_lines.append(f"| {i['id']} | {i['title']} | {i['status']} |")

    return prose + "\n" + "\n".join(table_lines) + "\n"


def run(
    stdout: bool = False,
    log_path: Path = store.LOG_FILE,
    meta_path: Path = META_FILE,
    today: date | None = None,
) -> int:
    if today is None:
        today = date.today()

    items = store.load(log_path)
    meta = _load_meta(meta_path)
    last_summary_date = meta.get("last_summary_date")

    content = _build(items, last_summary_date, today)

    if stdout:
        print(content)
    else:
        out = Path(f"raid-summary-{today.isoformat()}.md")
        tmp = out.with_suffix(".md.tmp")
        tmp.write_text(content, encoding="utf-8")
        os.replace(tmp, out)
        print(f"Written: {out}")

    meta["last_summary_date"] = today.isoformat()
    _save_meta(meta, meta_path)
    return 0
