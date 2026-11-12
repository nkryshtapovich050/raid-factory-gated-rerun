-- Silver layer: turn raw mentions into a graph.
--   nodes(id, kind, file, line, section, how, status)   where each ID is DEFINED
--   edges(source_id, target_id, target_kind, label, section, file, line, context)
--                                                        every other mention = a link
-- Analogy: nodes = dbt models, edges = ref() calls.

-- 1. Definitions ------------------------------------------------------------
CREATE OR REPLACE TABLE nodes AS
WITH authority(kind, file) AS (
    -- Which file is allowed to DEFINE an ID through an "| ID |" table column.
    -- epics.md also has an "| ID |" table (resolved questions) but it only
    -- quotes OQ-/ASS- IDs, it does not define them.
    VALUES ('NEED', 'docs/requirements.md'), ('REQ', 'docs/requirements.md'),
           ('NFR',  'docs/requirements.md'), ('ASS', 'docs/requirements.md'),
           ('OQ',   'docs/requirements.md'), ('COMP', 'docs/architecture.md')
),
defs AS (
    -- a table row whose "ID" column holds the token, in its authoritative file
    SELECT m.token AS id, m.kind, m.file, m.line, m.section, 'id-column' AS how
    FROM mentions m JOIN authority a ON a.kind = m.kind AND a.file = m.file
    WHERE m.label = 'ID' AND m.token = m.row_key
    UNION ALL
    -- H1 of a file named after the ID: stories/EPIC-1-05.md, specs/SPEC-EPIC-1-05.md, adr/ADR-002-*.md
    SELECT token, kind, file, line, section, 'h1'
    FROM mentions
    WHERE label = 'h1' AND regexp_extract(file, '[^/]+$') LIKE token || '%'
    UNION ALL
    -- "## EPIC-1 — Extraction & Review" in epics.md
    SELECT token, kind, file, line, section, 'h2'
    FROM mentions WHERE file = 'docs/epics.md' AND label = 'h2' AND kind = 'EPIC'
    UNION ALL
    -- def test_xxx( in tests/
    SELECT token, 'TEST', file, line, section, 'def'
    FROM mentions WHERE label = 'def'
    UNION ALL
    -- each test file is itself a node
    SELECT DISTINCT regexp_extract(file, '[^/]+$'), 'TESTFILE', file, 1, NULL, 'file'
    FROM lines WHERE file LIKE 'tests/test_%.py'
)
SELECT d.*,
       -- first word after **Status:** in the defining file (ADRs use this)
       (SELECT regexp_extract(l.text, '^\*\*Status:\*\*\s*(\w+)', 1)
        FROM lines l
        WHERE l.file = d.file AND regexp_matches(l.text, '^\*\*Status:\*\*')
        LIMIT 1) AS status
FROM defs d;

-- 2. Links ------------------------------------------------------------------
-- Who is "speaking" when a line mentions an ID?
--   a) the row's own ID (requirements table: REQ-001 row mentions NEED-03)
--   b) the ID in the enclosing "## EPIC-n" section (epics.md)
--   c) the ID the file defines in its H1 (a spec mentioning REQ-018)
--   d) the test file (docstrings in tests/)
--   e) otherwise the file itself, e.g. FILE:docs/traceability.md
CREATE OR REPLACE TABLE edges AS
SELECT
    COALESCE(
        CASE WHEN m.row_key <> m.token THEN m.row_key END,
        sec.id,
        h1.id,
        CASE WHEN m.file LIKE 'tests/test_%.py' THEN regexp_extract(m.file, '[^/]+$') END,
        'FILE:' || m.file
    )              AS source_id,
    m.token        AS target_id,
    m.kind         AS target_kind,
    m.label, m.section, m.file, m.line, m.context
FROM mentions m
LEFT JOIN nodes sec ON sec.how = 'h2' AND sec.file = m.file AND sec.section = m.section
LEFT JOIN nodes h1  ON h1.how  = 'h1' AND h1.file  = m.file
WHERE NOT EXISTS (       -- a definition is not a link to itself
        SELECT 1 FROM nodes n
        WHERE n.file = m.file AND n.line = m.line AND n.id = m.token)
  AND m.label <> 'def';

-- 3. Convenience: which kind is the source? ---------------------------------
CREATE OR REPLACE VIEW edges_k AS
SELECT e.*, COALESCE(n.kind, 'FILE') AS source_kind
FROM edges e
LEFT JOIN (SELECT DISTINCT id, kind FROM nodes) n ON n.id = e.source_id;
