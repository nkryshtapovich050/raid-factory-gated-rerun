-- Gold layer: checks. Every check writes rows into `findings`:
--   check_id, severity (ERROR / WARN / INFO), subject, file, line, detail
-- ERROR = the graph is broken (a link to nothing, a claim that contradicts the source).
-- WARN  = probably wrong, a human should look (heuristics, gaps).
-- INFO  = expected gaps that are already documented.

CREATE OR REPLACE TABLE findings(
    check_id VARCHAR, severity VARCHAR, subject VARCHAR,
    file VARCHAR, line INT, detail VARCHAR);

-- Helpers -------------------------------------------------------------------
CREATE OR REPLACE VIEW node_ids AS SELECT DISTINCT id, kind, status FROM nodes;

-- Spec <-> test file by naming convention: SPEC-EPIC-1-05 <-> test_spec_epic_1_05.py
CREATE OR REPLACE VIEW spec_testfile_convention AS
SELECT n.id AS spec_id, t.id AS testfile
FROM node_ids n
JOIN node_ids t ON t.kind = 'TESTFILE'
 AND t.id = 'test_' || lower(replace(n.id, '-', '_')) || '.py'
WHERE n.kind = 'SPEC';

-- Tests a spec names in its "## Test plan" table
CREATE OR REPLACE VIEW spec_planned_tests AS
SELECT DISTINCT source_id AS spec_id, target_id AS test_name, file, line
FROM edges_k
WHERE source_kind = 'SPEC' AND target_kind = 'TEST' AND section ILIKE '%test plan%';


-- C01 Dangling reference: points at an ID that is defined nowhere ----------
-- One row per (file, missing ID); the line is the first place it appears.
INSERT INTO findings
SELECT 'C01-dangling', 'ERROR', e.target_id, e.file, min(e.line),
       e.target_id || ' is defined nowhere; cited ' || count(*) || 'x in this file, first: '
       || left(arg_min(e.context, e.line), 140)
FROM edges_k e
WHERE e.target_kind NOT IN ('TEST', 'TESTFILE')
  AND e.target_id NOT IN (SELECT id FROM node_ids)
GROUP BY e.target_id, e.file;

-- C02 Test named in docs does not exist in tests/ ---------------------------
INSERT INTO findings
SELECT 'C02-missing-test',
       -- ERROR when a review / threat review / release note / traceability cites it
       -- as evidence; WARN when a spec merely plans it.
       CASE WHEN e.file LIKE 'docs/specs/%' THEN 'WARN' ELSE 'ERROR' END,
       e.target_id, e.file, e.line,
       CASE WHEN e.file LIKE 'docs/specs/%'
            THEN e.source_id || ' plans ' || e.target_id || ', no such test in tests/'
            ELSE 'cited as evidence, but ' || e.target_id || ' does not exist in tests/  | ' || left(e.context, 140)
       END
FROM edges_k e
WHERE e.target_kind IN ('TEST', 'TESTFILE')
  AND e.target_id NOT IN (SELECT id FROM node_ids);

-- C03 Link to a superseded node (ADR-006) from outside docs/adr/ -----------
INSERT INTO findings
SELECT 'C03-superseded', 'WARN', e.target_id, e.file, e.line,
       e.source_id || ' cites ' || e.target_id || ' which is ' || n.status
FROM edges_k e JOIN node_ids n ON n.id = e.target_id
WHERE n.status = 'Superseded'
  AND e.file NOT LIKE 'docs/adr/%'
  AND e.file NOT LIKE 'docs/reviews/%';   -- reviews are history, they may discuss it

-- C04 Same ID defined twice (tests excluded: pytest allows same name per module)
INSERT INTO findings
SELECT 'C04-duplicate-def', 'ERROR', id, min(file), min(line),
       'defined ' || count(*) || ' times: ' || string_agg(file || ':' || line, ', ')
FROM nodes WHERE kind <> 'TEST' GROUP BY id HAVING count(*) > 1;

-- C05 Orphan NEED: no REQ/NFR row in requirements.md derives from it --------
INSERT INTO findings
SELECT 'C05-orphan-need', 'ERROR', n.id, n.file, n.line, n.id || ': no REQ/NFR lists it as Source'
FROM nodes n
WHERE n.kind = 'NEED'
  AND NOT EXISTS (SELECT 1 FROM edges_k e
                  WHERE e.target_id = n.id AND e.source_kind IN ('REQ', 'NFR')
                    AND e.file = 'docs/requirements.md');

-- C06 REQ/NFR not covered by any story (**Covers:** in docs/stories/) -------
INSERT INTO findings
SELECT 'C06-uncovered-req',
       CASE WHEN EXISTS (SELECT 1 FROM edges_k x            -- epics.md says "Not mapped" on purpose
                         WHERE x.target_id = n.id AND x.file = 'docs/epics.md'
                           AND x.section ILIKE '%not mapped%') THEN 'INFO' ELSE 'ERROR' END,
       n.id, n.file, n.line, n.id || ': no story has it under **Covers:**'
FROM nodes n
WHERE n.kind IN ('REQ', 'NFR')
  AND NOT EXISTS (SELECT 1 FROM edges_k e
                  WHERE e.target_id = n.id AND e.source_kind = 'STORY' AND e.label = 'Covers');

-- C07 Story without a spec ---------------------------------------------------
INSERT INTO findings
SELECT 'C07-story-no-spec', 'ERROR', n.id, n.file, n.line, 'no SPEC has **Story:** ' || n.id
FROM nodes n
WHERE n.kind = 'STORY'
  AND NOT EXISTS (SELECT 1 FROM edges_k e
                  WHERE e.target_id = n.id AND e.source_kind = 'SPEC' AND e.label = 'Story');

-- C08 Spec whose own test plan is mostly not implemented --------------------
-- (the test file may exist, but the tests the spec asks for do not)
INSERT INTO findings
SELECT 'C08-spec-test-gap',
       'WARN', spec_id, any_value(file), min(line),
       found || ' of ' || planned || ' planned test names exist in tests/'
       || ' (renamed, or never written: a human must decide which)'
FROM (SELECT p.spec_id, p.file, p.line,
             count(*) OVER w AS planned,
             count(n.id) OVER w AS found
      FROM spec_planned_tests p
      LEFT JOIN node_ids n ON n.id = p.test_name AND n.kind = 'TEST'
      WINDOW w AS (PARTITION BY p.spec_id))
WHERE found < planned
GROUP BY spec_id, planned, found;

-- C09 Spec and its story disagree on which REQs are covered ------------------
INSERT INTO findings
WITH spec_story AS (
    SELECT source_id AS spec_id, target_id AS story_id, file, line
    FROM edges_k WHERE source_kind = 'SPEC' AND label = 'Story'),
covers AS (
    SELECT source_id, list_sort(list(DISTINCT target_id)) AS reqs
    FROM edges_k WHERE label = 'Covers' AND source_kind IN ('SPEC', 'STORY')
    GROUP BY source_id)
SELECT 'C09-covers-mismatch', 'WARN', s.spec_id, s.file, s.line,
       'spec covers ' || coalesce(cs.reqs::VARCHAR, '[]') ||
       ', story ' || s.story_id || ' covers ' || coalesce(ct.reqs::VARCHAR, '[]')
FROM spec_story s
LEFT JOIN covers cs ON cs.source_id = s.spec_id
LEFT JOIN covers ct ON ct.source_id = s.story_id
WHERE cs.reqs IS DISTINCT FROM ct.reqs;

-- C10 traceability.md says something the source documents do not ------------
-- Claimed pairs come from rows of the "By requirement" table; actual pairs
-- come from requirements.md (Source column) and stories (**Covers:**).
INSERT INTO findings
WITH trace_rows AS (
    SELECT line, label, target_id
    FROM edges_k
    WHERE file = 'docs/traceability.md' AND section ILIKE '%by requirement%'),
claimed AS (
    SELECT r.target_id AS req, x.target_id AS other, x.label AS col, r.line
    FROM trace_rows r JOIN trace_rows x ON x.line = r.line
    WHERE r.label = 'REQ / NFR' AND x.label IN ('NEED(s)', 'STORY')),
actual AS (
    SELECT source_id AS req, target_id AS other, 'NEED(s)' AS col
    FROM edges_k WHERE file = 'docs/requirements.md'
      AND source_kind IN ('REQ', 'NFR') AND target_kind = 'NEED'
    UNION
    SELECT target_id, source_id, 'STORY'
    FROM edges_k WHERE source_kind = 'STORY' AND label = 'Covers'),
req_line AS (
    SELECT target_id AS req, min(line) AS line FROM trace_rows
    WHERE label = 'REQ / NFR' GROUP BY 1)
SELECT 'C10-trace-extra', 'ERROR', c.req, 'docs/traceability.md', c.line,
       'traceability.md links ' || c.req || ' -> ' || c.other || ', source documents do not'
FROM claimed c
WHERE NOT EXISTS (SELECT 1 FROM actual a WHERE a.req = c.req AND a.other = c.other AND a.col = c.col)
UNION ALL
SELECT 'C10-trace-missing', 'ERROR', a.req, 'docs/traceability.md', rl.line,
       'source documents link ' || a.req || ' -> ' || a.other || ', traceability.md does not'
FROM actual a JOIN req_line rl ON rl.req = a.req
WHERE NOT EXISTS (SELECT 1 FROM claimed c WHERE a.req = c.req AND a.other = c.other AND a.col = c.col);

-- C11 Test file docstring names a spec that does not match the file ---------
-- Expected spec = naming convention, or the "Through SPEC -> tests" table.
INSERT INTO findings
WITH said AS (
    SELECT source_id AS testfile, target_id AS spec_id, min(file) AS file, min(line) AS line
    FROM edges_k WHERE source_kind = 'TESTFILE' AND target_kind = 'SPEC'
      AND line = 1                     -- the title line: """SPEC-EPIC-x-y — ...
    GROUP BY ALL),
expected AS (
    SELECT testfile, spec_id FROM spec_testfile_convention
    UNION
    SELECT t.target_id, s.target_id
    FROM edges_k s JOIN edges_k t ON t.file = s.file AND t.line = s.line
    WHERE s.file = 'docs/traceability.md' AND s.label = 'Spec' AND t.label = 'Test file(s)')
SELECT 'C11-test-claims-other-spec', 'WARN', s.testfile, s.file, s.line,
       s.testfile || ' docstring says ' || s.spec_id || '; expected ' ||
       coalesce((SELECT string_agg(spec_id, ', ') FROM expected x WHERE x.testfile = s.testfile), '(nothing)')
FROM said s
WHERE NOT EXISTS (SELECT 1 FROM expected x WHERE x.testfile = s.testfile AND x.spec_id = s.spec_id);

-- C13 Test file header says it covers other REQs than its spec ------------
-- Header line 3 of every test file: "Story EPIC-1-04. Covers REQ-012, REQ-040."
INSERT INTO findings
WITH test_says AS (
    SELECT source_id AS testfile, min(line) AS line,
           list_sort(list(DISTINCT target_id)) AS reqs
    FROM edges_k
    WHERE source_kind = 'TESTFILE' AND target_kind IN ('REQ', 'NFR')
      AND regexp_matches(context, '^Story EPIC-')
    GROUP BY 1),
spec_says AS (
    SELECT c.testfile, c.spec_id, list_sort(list(DISTINCT e.target_id)) AS reqs
    FROM spec_testfile_convention c
    JOIN edges_k e ON e.source_id = c.spec_id AND e.label = 'Covers'
    GROUP BY ALL)
SELECT 'C13-test-covers-other-reqs',
       CASE WHEN len(list_intersect(t.reqs, s.reqs)) = 0 THEN 'ERROR' ELSE 'WARN' END,
       s.testfile, 'tests/' || s.testfile, t.line,
       'test header covers ' || t.reqs::VARCHAR || ', ' || s.spec_id || ' covers ' || s.reqs::VARCHAR ||
       CASE WHEN len(list_intersect(t.reqs, s.reqs)) = 0
            THEN '  (no overlap: written against a different set of requirements)' ELSE '' END
FROM spec_says s JOIN test_says t USING (testfile)
WHERE t.reqs <> s.reqs;

-- C12 Suspicious Non-goals delegation (heuristic) ---------------------------
-- "Resisting instructions in notes (SPEC-EPIC-1-06)": the link is valid, the
-- target exists, but does the target talk about that topic at all? We take the
-- content words of the non-goal line and look for them (first 5 letters) in the
-- target spec(s), outside the target's own Non-goals section.
INSERT INTO findings
WITH ng AS (
    SELECT file, line, any_value(source_id) AS source_id,
           list(DISTINCT target_id) AS targets, any_value(context) AS context
    FROM edges_k
    WHERE section ILIKE '%non-goals%' AND target_kind = 'SPEC' AND source_id <> target_id
    GROUP BY file, line),
words AS (
    SELECT ng.*, w
    FROM ng, unnest(regexp_split_to_array(
            lower(regexp_replace(regexp_replace(context, '\(.*?\)', '', 'g'), '[`*]', '', 'g')),
            '[^a-z0-9_]+')) AS t(w)
    WHERE length(w) >= 4
      AND w NOT IN ('this', 'that', 'with', 'from', 'spec', 'specs', 'does', 'only', 'already',
                    'those', 'these', 'being', 'every', 'replace', 'routine', 'simply', 'save')),
body AS (
    SELECT n.id, lower(string_agg(l.text, ' ')) AS txt
    FROM nodes n JOIN lines l ON l.file = n.file
    WHERE n.kind = 'SPEC' AND coalesce(l.section, '') NOT ILIKE '%non-goals%'
    GROUP BY n.id),
scored AS (
    SELECT w.file, w.line, w.source_id, w.targets, w.context, w.w,
           bool_or(contains(b.txt, left(w.w, 5))) AS hit
    FROM words w JOIN body b ON list_contains(w.targets, b.id)
    GROUP BY ALL)
SELECT 'C12-suspicious-delegation', 'WARN', source_id, file, line,
       'delegates to ' || targets::VARCHAR || ' but ' ||
       count(*) FILTER (WHERE NOT hit) || '/' || count(*) ||
       ' topic words are absent there: ' ||
       string_agg(w, ', ') FILTER (WHERE NOT hit) || '  | ' || left(context, 100)
FROM scored
GROUP BY file, line, source_id, targets, context
HAVING avg(hit::INT) < 0.34;


-- Coverage summary ----------------------------------------------------------
CREATE OR REPLACE VIEW coverage AS
WITH lvl AS (
    SELECT 'NEED -> REQ/NFR' AS hop, 1 AS ord, n.id,
           EXISTS (SELECT 1 FROM edges_k e WHERE e.target_id = n.id AND e.source_kind IN ('REQ','NFR')
                   AND e.file = 'docs/requirements.md') AS ok
    FROM nodes n WHERE n.kind = 'NEED'
    UNION ALL
    SELECT 'REQ/NFR -> STORY', 2, n.id,
           EXISTS (SELECT 1 FROM edges_k e WHERE e.target_id = n.id AND e.source_kind = 'STORY' AND e.label = 'Covers')
    FROM nodes n WHERE n.kind IN ('REQ', 'NFR')
    UNION ALL
    SELECT 'STORY -> SPEC', 3, n.id,
           EXISTS (SELECT 1 FROM edges_k e WHERE e.target_id = n.id AND e.source_kind = 'SPEC' AND e.label = 'Story')
    FROM nodes n WHERE n.kind = 'STORY'
    UNION ALL
    SELECT 'SPEC -> any automated test', 4, n.id,
           EXISTS (SELECT 1 FROM spec_planned_tests p JOIN node_ids t ON t.id = p.test_name WHERE p.spec_id = n.id)
           OR EXISTS (SELECT 1 FROM spec_testfile_convention c WHERE c.spec_id = n.id)
    FROM nodes n WHERE n.kind = 'SPEC'
    UNION ALL
    SELECT 'planned test -> exists', 5, p.spec_id || '/' || p.test_name,
           EXISTS (SELECT 1 FROM node_ids t WHERE t.id = p.test_name)
    FROM spec_planned_tests p
)
SELECT hop, count(*) AS total, count(*) FILTER (WHERE ok) AS linked,
       round(100.0 * count(*) FILTER (WHERE ok) / count(*), 0) AS pct
FROM lvl GROUP BY hop, ord ORDER BY ord;
