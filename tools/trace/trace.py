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
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from extract import extract  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=HERE.parent.parent)
    ap.add_argument("--db", type=Path, default=HERE / "out" / "trace.duckdb")
    ap.add_argument("--all", action="store_true", help="show INFO findings too")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):  # Windows console: keep → ≤ etc. printable
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    args.db.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(args.db))
    extract(args.repo.resolve(), con)
    con.execute((HERE / "model.sql").read_text(encoding="utf-8"))
    con.execute((HERE / "checks.sql").read_text(encoding="utf-8"))
    con.execute(f"COPY (SELECT * FROM findings ORDER BY severity, check_id, file, line) "
                f"TO '{(args.db.parent / 'findings.csv').as_posix()}' (HEADER)")

    n = con.execute("SELECT count(*) FROM nodes").fetchone()[0]
    e = con.execute("SELECT count(*) FROM edges").fetchone()[0]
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
