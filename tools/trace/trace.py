"""Traceability as data: docs/ + tests/ -> DuckDB -> SQL checks.

    python tools/trace/trace.py            # build + report, exit 1 if any ERROR
    python tools/trace/trace.py --all      # also print INFO rows
    duckdb tools/trace/out/trace.duckdb    # then query nodes / edges / findings yourself

Layers (same idea as a medallion pipeline):
    bronze  extract.py   lines, mentions            raw text facts
    silver  model.sql    nodes, edges, edges_k      the graph
    gold    checks.sql   findings, coverage         what is broken
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from extract import extract  # noqa: E402

# From which stage each check applies (confirmed 2026-11-19, see PLAN.md)
FROM_STAGE = {
    "C01": 1, "C02": 5, "C03": 3, "C04": 1, "C05": 1, "C06": 2, "C07": 4,
    "C08": 5, "C09": 4, "C10": 2, "C11": 5, "C12": 4, "C13": 5,
}


def apply_stage(con, stage):
    """Drop findings of checks that only apply after `stage`."""
    later = [c for c, s in FROM_STAGE.items() if s > stage]
    if later:
        con.execute("DELETE FROM findings WHERE list_contains(?, left(check_id, 3))", [later])


# Matches table rows like "| 4 Specs | DRAFT | 2026-10-30 |": captures stage number and status
STATE_ROW = re.compile(r"^\|\s*([1-6])\s[^|]*\|\s*([A-Z ]+?)\s*\|", re.MULTILINE)


def default_stage(state_text):
    """First stage that is not APPROVED yet; 6 if all are approved.

    Raises ValueError when no stage rows are found, so a broken state.md
    can never silently turn into "report everything".
    """
    rows = sorted((int(n), status) for n, status in STATE_ROW.findall(state_text))
    if not rows:
        raise ValueError("no stage rows found in docs/state.md")
    for stage, status in rows:
        if status != "APPROVED":
            return stage
    return 6


def resolve_stage(repo, stage):
    """An explicit --stage wins; otherwise take the stage from docs/state.md."""
    if stage is not None:
        return stage
    state_file = Path(repo) / "docs" / "state.md"
    return default_stage(state_file.read_text(encoding="utf-8"))


def run_checks(repo, db, stage=None):
    """Build the graph, run all checks, drop findings of later stages.

    Returns an open DuckDB connection; the caller closes it.
    `db` may be a file path or ":memory:".
    """
    con = duckdb.connect(str(db))
    extract(Path(repo).resolve(), con)
    con.execute((HERE / "model.sql").read_text(encoding="utf-8"))
    con.execute((HERE / "checks.sql").read_text(encoding="utf-8"))
    if stage is not None:
        apply_stage(con, stage)
    return con


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=HERE.parent.parent)
    ap.add_argument("--db", type=Path, default=HERE / "out" / "trace.duckdb")
    ap.add_argument("--all", action="store_true", help="show INFO findings too")
    ap.add_argument("--stage", type=int, choices=range(1, 7), help="report only checks that apply from this stage and earlier")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):  # Windows console: keep → ≤ etc. printable
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    args.db.parent.mkdir(parents=True, exist_ok=True)
    stage = resolve_stage(args.repo, args.stage)
    con = run_checks(args.repo, args.db, stage)
    con.execute(f"COPY (SELECT * FROM findings ORDER BY severity, check_id, file, line) "
                f"TO '{(args.db.parent / 'findings.csv').as_posix()}' (HEADER)")


    n = con.execute("SELECT count(*) FROM nodes").fetchone()[0]
    e = con.execute("SELECT count(*) FROM edges").fetchone()[0]
    print(f"stage: {stage}" + (" (from docs/state.md)" if args.stage is None else ""))
    print(f"graph: {n} nodes, {e} edges  ->  {args.db}\n")


    print("COVERAGE")
    for hop, total, linked, pct in con.execute("SELECT * FROM coverage").fetchall():
        print(f"  {hop:<28} {linked:>4} / {total:<4} {pct:>4.0f}%")

    print("\nFINDINGS BY CHECK")
    for cid, sev, cnt in con.execute(
            "SELECT check_id, severity, count(*) FROM findings GROUP BY check_id, severity "
            "ORDER BY CASE severity WHEN 'ERROR' THEN 0 WHEN 'WARN' THEN 1 ELSE 2 END, check_id"
    ).fetchall():
        print(f"  {sev:<5} {cid:<28} {cnt:>4}")

    where = "" if args.all else "WHERE severity <> 'INFO'"
    rows = con.execute(
        f"SELECT severity, check_id, file, line, detail FROM findings {where} "
        "ORDER BY CASE severity WHEN 'ERROR' THEN 0 WHEN 'WARN' THEN 1 ELSE 2 END, "
        "check_id, file, line").fetchall()
    last = None
    for sev, cid, file, line, detail in rows:
        if cid != last:
            print(f"\n[{sev}] {cid}")
            last = cid
        print(f"  {file}:{line}  {detail}")

    errors = con.execute("SELECT count(*) FROM findings WHERE severity = 'ERROR'").fetchone()[0]
    print(f"\n{errors} ERROR finding(s). Full list: {args.db.parent / 'findings.csv'}")
    con.close()
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
