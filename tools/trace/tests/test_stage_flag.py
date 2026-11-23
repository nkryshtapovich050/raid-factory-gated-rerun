import importlib.util
import re
import shutil
import subprocess
import sys
import csv
from pathlib import Path

import pytest

TRACE = Path(__file__).resolve().parents[1] / "trace.py"
REPO = Path(__file__).resolve().parents[3]

# Matches rows like "  ERROR C01-dangling   12" in the FINDINGS BY CHECK block
ROW = re.compile(r"^\s+(ERROR|WARN|INFO)\s+(C\d\d)-", re.MULTILINE)


def planted_repo(tmp_path, *, dangling_id=False, ghost_test=False):
    """Copy docs/ and tests/ of this repo and plant known defects in the copy.

    The tests no longer depend on which defects the real repo happens to have.
    """
    repo = tmp_path / "repo"
    shutil.copytree(REPO / "docs", repo / "docs")
    shutil.copytree(REPO / "tests", repo / "tests",
                    ignore=shutil.ignore_patterns("__pycache__"))
    if dangling_id:  # C01: a REQ id that is defined nowhere
        with (repo / "docs" / "release-note.md").open("a", encoding="utf-8") as f:
            f.write("\nSee REQ-999.\n")
    if ghost_test:  # C02: a review cites a test that does not exist
        with (repo / "docs" / "reviews" / "stage-6-review.md").open("a", encoding="utf-8") as f:
            f.write("\nEvidence: `test_ghost_that_does_not_exist` passed.\n")
    return repo


def run_trace(repo, stage):
    return subprocess.run(
        [sys.executable, str(TRACE), "--repo", str(repo),
         "--db", str(repo / "out" / "trace.duckdb"), "--stage", str(stage)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def read_findings(repo):
    path = repo / "out" / "findings.csv"
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def checks_in(result):
    return {m.group(2) for m in ROW.finditer(result.stdout)}


def test_stage_1_shows_only_stage_1_checks(tmp_path):
    repo = planted_repo(tmp_path, dangling_id=True)
    result = run_trace(repo, 1)
    assert result.returncode == 1          # C01 produces ERRORs, so exit code is 1
    found = checks_in(result)
    assert "C01" in found                  # guards against passing on empty output
    assert found <= {"C01", "C04", "C05"}  # no checks from later stages


def test_stage_6_is_clean_on_an_unplanted_copy(tmp_path):
    repo = planted_repo(tmp_path)
    result = run_trace(repo, 6)
    assert result.returncode == 0
    assert re.search(r"^0 ERROR finding\(s\)", result.stdout, re.MULTILINE)


def test_stage_1_csv_matches_console(tmp_path):
    repo = planted_repo(tmp_path, dangling_id=True)
    run_trace(repo, 1)
    ids = {row["check_id"][:3] for row in read_findings(repo)}
    assert "C01" in ids
    assert ids <= {"C01", "C04", "C05"}


def test_c02_reports_a_cited_missing_test_and_not_planned_tests(tmp_path):
    repo = planted_repo(tmp_path, ghost_test=True)
    result = run_trace(repo, 6)
    assert result.returncode == 1
    c02 = [r for r in read_findings(repo) if r["check_id"].startswith("C02")]
    assert len(c02) == 1  # only the planted citation
    assert c02[0]["file"].endswith("stage-6-review.md")
    assert not [r for r in c02 if r["file"].startswith("docs/specs/")]


def load_trace_module():
    # "import trace" would load the standard-library module of the same name
    spec = importlib.util.spec_from_file_location("trace_tool", TRACE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_run_checks_works_in_memory_and_filters_by_stage(tmp_path):
    trace_tool = load_trace_module()
    repo = planted_repo(tmp_path, dangling_id=True)
    con = trace_tool.run_checks(repo, ":memory:", 1)
    ids = {r[0] for r in con.execute(
        "SELECT DISTINCT left(check_id, 3) FROM findings").fetchall()}
    con.close()
    assert "C01" in ids
    assert ids <= {"C01", "C04", "C05"}


def state_text(*statuses):
    rows = "\n".join(
        f"| {i} Stage | {s} | |" for i, s in enumerate(statuses, start=1))
    return ("# Factory state\n| Stage | Status | Approved on |\n|---|---|---|\n"
            + rows + "\n")


@pytest.mark.parametrize("statuses, expected", [
    (["APPROVED"] * 6, 6),
    (["APPROVED"] * 3 + ["DRAFT"] + ["NOT STARTED"] * 2, 4),
    (["NOT STARTED"] * 6, 1),
])
def test_default_stage_is_first_stage_not_approved(statuses, expected):
    trace_tool = load_trace_module()
    assert trace_tool.default_stage(state_text(*statuses)) == expected


def test_default_stage_refuses_unreadable_state():
    trace_tool = load_trace_module()
    with pytest.raises(ValueError):
        trace_tool.default_stage("# nothing useful here\n")


def write_state(repo, *statuses):
    (repo / "docs").mkdir()
    (repo / "docs" / "state.md").write_text(state_text(*statuses), encoding="utf-8")


def test_resolve_stage_reads_state_file_when_no_flag(tmp_path):
    write_state(tmp_path, "APPROVED", "APPROVED", "APPROVED",
                "DRAFT", "NOT STARTED", "NOT STARTED")
    trace_tool = load_trace_module()
    assert trace_tool.resolve_stage(tmp_path, None) == 4


def test_resolve_stage_prefers_explicit_flag(tmp_path):
    write_state(tmp_path, "APPROVED", "APPROVED", "APPROVED",
                "DRAFT", "NOT STARTED", "NOT STARTED")
    trace_tool = load_trace_module()
    assert trace_tool.resolve_stage(tmp_path, 2) == 2
