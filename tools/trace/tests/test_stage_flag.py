import importlib.util
import re
import subprocess
import sys
import csv
from pathlib import Path

import pytest

TRACE = Path(__file__).resolve().parents[1] / "trace.py"
REPO = Path(__file__).resolve().parents[3]

# Matches rows like "  ERROR C01-dangling   12" in the FINDINGS BY CHECK block
ROW = re.compile(r"^\s+(ERROR|WARN|INFO)\s+(C\d\d)-", re.MULTILINE)


def run_trace(stage):
    return subprocess.run(
        [sys.executable, str(TRACE), "--stage", str(stage)],
        cwd=REPO, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )


def checks_in(result):
    return {m.group(2) for m in ROW.finditer(result.stdout)}


def test_stage_1_shows_only_stage_1_checks():
    result = run_trace(1)
    assert result.returncode == 1          # C01 produces ERRORs, so exit code is 1
    found = checks_in(result)
    assert "C01" in found                  # guards against passing on empty output
    assert found <= {"C01", "C04", "C05"}  # no checks from later stages

def test_stage_6_keeps_the_known_baseline():
    result = run_trace(6)
    assert result.returncode == 1
    # last line looks like "27 ERROR finding(s). Full list: ..."
    m = re.search(r"^(\d+) ERROR finding\(s\)", result.stdout, re.MULTILINE)
    assert m is not None
    assert int(m.group(1)) == 27
    assert checks_in(result) == {
        "C01", "C02", "C03", "C06", "C08", "C09",
        "C10", "C11", "C12", "C13",
    }


def test_stage_1_csv_matches_console():
    run_trace(1)
    path = REPO / "tools" / "trace" / "out" / "findings.csv"
    with path.open(encoding="utf-8", newline="") as f:
        ids = {row["check_id"][:3] for row in csv.DictReader(f)}
    assert "C01" in ids
    assert ids <= {"C01", "C04", "C05"}


def read_findings():
    path = REPO / "tools" / "trace" / "out" / "findings.csv"
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_c02_does_not_report_planned_tests_of_specs():
    run_trace(6)
    c02_files = [r["file"] for r in read_findings() if r["check_id"].startswith("C02")]
    assert len(c02_files) == 3  # the three cited-but-missing evidence rows
    assert not [f for f in c02_files if f.startswith("docs/specs/")]


def load_trace_module():
    # "import trace" would load the standard-library module of the same name
    spec = importlib.util.spec_from_file_location("trace_tool", TRACE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_run_checks_works_in_memory_and_filters_by_stage():
    trace_tool = load_trace_module()
    con = trace_tool.run_checks(REPO, ":memory:", 1)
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
