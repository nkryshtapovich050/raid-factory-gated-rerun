"""Bronze layer: read docs/ and tests/ as plain text, write raw facts to DuckDB.

No interpretation here. Two tables:

  lines(file, line, section, text)              every line of every scanned file
                                                (section = heading, or test function)
  mentions(file, line, section, row_key, label,  every ID / test name found,
           token, kind, context)                 with where it sits

  section  = nearest markdown heading above the line ("## Non-goals")
  row_key  = if the line is a table row whose first cell is an ID, that ID
  label    = what the token is "under": the table column header, or the
             nearest **Bold label:** to its left on the same line, or
             'heading' / 'def' / 'docstring'

Everything else (what is a node, what is an edge, what is broken) is SQL in
model.sql and checks.sql, so it can be read and changed without touching Python.
"""
from __future__ import annotations

import re
from pathlib import Path

# Longest/most specific first. The lookbehind stops EPIC-1-05 from also
# matching inside SPEC-EPIC-1-05.
ID_PATTERNS = [
    ("SPEC", r"SPEC-EPIC-\d+-\d+"),
    ("STORY", r"EPIC-\d+-\d+"),
    ("EPIC", r"EPIC-\d+"),
    ("NEED", r"NEED-\d+"),
    ("REQ", r"REQ-\d+"),
    ("NFR", r"NFR-\d+"),
    ("ADR", r"ADR-\d+"),
    ("ASS", r"ASS-\d+"),
    ("OQ", r"OQ-\d+"),
    ("COMP", r"COMP-\d+"),
    ("TESTFILE", r"test_[a-z0-9_]+\.py"),
    ("TEST", r"test_[a-z0-9_]+"),
]
TOKEN_RE = re.compile(
    "|".join(f"(?P<{k}>(?<![\\w-]){p}(?![\\w-]))" for k, p in ID_PATTERNS)
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BOLD_LABEL_RE = re.compile(r"\*\*([^*]+?):\*\*")
DEF_RE = re.compile(r"^\s*def\s+(test_[a-z0-9_]+)\s*\(")

# Not part of the trace chain: tool telemetry.
SKIP_DIRS = {"codemie", "__pycache__"}


def split_row(text: str) -> list[str]:
    """'| a | b |' -> ['a', 'b']  (no escaping of '|' in this repo's tables)."""
    inner = text.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    return [c.strip() for c in inner.split("|")]


def is_separator(cells: list[str]) -> bool:
    return all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)


def scan_markdown(rel: str, text: str):
    section = ""
    header: list[str] | None = None
    prev_was_table = False
    for n, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip("\r")
        h = HEADING_RE.match(line)
        if h:
            section = line.strip()
        yield ("line", rel, n, section, line)

        if h:
            header, prev_was_table = None, False
            for m in TOKEN_RE.finditer(h.group(2)):
                yield ("mention", rel, n, section, None, f"h{len(h.group(1))}",
                       m.group(), m.lastgroup, line.strip())
            continue

        is_table = line.lstrip().startswith("|")
        if not is_table:
            header, prev_was_table = None, False
        if is_table:
            cells = split_row(line)
            if not prev_was_table:  # first row of a table = header
                header, prev_was_table = cells, True
                continue
            if is_separator(cells):
                continue
            first = TOKEN_RE.fullmatch(cells[0]) if cells else None
            row_key = first.group() if first else None
            for i, cell in enumerate(cells):
                col = header[i] if header and i < len(header) else f"col{i}"
                for m in TOKEN_RE.finditer(cell):
                    yield ("mention", rel, n, section, row_key, col,
                           m.group(), m.lastgroup, line.strip())
            continue

        # Plain line: label = nearest **Label:** to the left of the token.
        labels = [(m.start(), m.group(1).strip()) for m in BOLD_LABEL_RE.finditer(line)]
        for m in TOKEN_RE.finditer(line):
            left = [lab for pos, lab in labels if pos < m.start()]
            yield ("mention", rel, n, section, None, left[-1] if left else "text",
                   m.group(), m.lastgroup, line.strip())


def scan_python(rel: str, text: str):
    in_doc = False
    func = ""
    for n, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip("\r")
        d = DEF_RE.match(line)
        if re.match(r"^\s*def\s", line) and not d:
            func = ""
        yield ("line", rel, n, d.group(1) if d else func, line)
        if d:
            func = d.group(1)
            yield ("mention", rel, n, func, None, "def", func, "TEST", line.strip())
            continue
        quotes = line.count('"""') + line.count("'''")
        inside = in_doc or quotes > 0
        if quotes % 2 == 1:
            in_doc = not in_doc
        # IDs only from docstrings/comments, not from code (avoid fixture strings).
        if inside or line.lstrip().startswith("#"):
            for m in TOKEN_RE.finditer(line):
                if m.lastgroup in ("TEST", "TESTFILE"):
                    continue
                yield ("mention", rel, n, func, None, "docstring",
                       m.group(), m.lastgroup, line.strip())


def iter_files(repo: Path):
    for p in sorted((repo / "docs").rglob("*.md")):
        if not SKIP_DIRS & set(p.parts):
            yield p, scan_markdown
    for p in sorted((repo / "tests").glob("*.py")):
        yield p, scan_python


def extract(repo: Path, con) -> None:
    con.execute("CREATE OR REPLACE TABLE lines(file VARCHAR, line INT, section VARCHAR, text VARCHAR)")
    con.execute("""CREATE OR REPLACE TABLE mentions(
        file VARCHAR, line INT, section VARCHAR, row_key VARCHAR, label VARCHAR,
        token VARCHAR, kind VARCHAR, context VARCHAR)""")
    lines, mentions = [], []
    for path, scanner in iter_files(repo):
        rel = path.relative_to(repo).as_posix()
        text = path.read_text(encoding="utf-8")
        for rec in scanner(rel, text):
            (lines if rec[0] == "line" else mentions).append(rec[1:])
    # executemany() is row-by-row and slow on a file database; pass whole
    # columns as lists and let DuckDB unnest them in one statement instead.
    for table, rows in (("lines", lines), ("mentions", mentions)):
        if not rows:
            continue
        cols = list(zip(*rows))
        unnest = ", ".join(f"unnest(${i + 1})" for i in range(len(cols)))
        con.execute(f"INSERT INTO {table} SELECT {unnest}", [list(c) for c in cols])
