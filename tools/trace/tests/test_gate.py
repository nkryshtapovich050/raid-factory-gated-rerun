import json
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import gate  # noqa: E402
import pytest

BEFORE = """| Stage | Status | Approved on |
|---|---|---|
| 5 Build | APPROVED | 2026-11-20 |
| 6 Release | DRAFT | |
"""


GATE = Path(__file__).parent.parent / "gate.py"


def run_gate(payload: dict) -> subprocess.CompletedProcess:
    """Run gate.py the way Claude Code does: JSON on stdin."""
    return subprocess.run(
        [sys.executable, str(GATE)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
    )


def test_edit_of_other_file_is_allowed():
    payload = {
        "tool_name": "Edit",
        "tool_input": {
            "file_path": r"C:\raid-factory\raid-factory\docs\architecture.md",
            "old_string": "a",
            "new_string": "b",
        },
    }
    assert run_gate(payload).returncode == 0


def test_approved_stages_finds_newly_approved_stage():
    after = BEFORE.replace("| 6 Release | DRAFT | |", "| 6 Release | APPROVED | 2026-11-23 |")
    assert gate.approved_stages(BEFORE, after) == [6]


def test_approved_stages_ignores_already_approved_stage():
    assert gate.approved_stages(BEFORE, BEFORE) == []


def test_text_after_edit_applies_replacement():
    payload = {"tool_name": "Edit", "tool_input": {
        "file_path": "docs/state.md",
        "old_string": "| 6 Release | DRAFT | |",
        "new_string": "| 6 Release | APPROVED | 2026-11-23 |",
    }}
    after = gate.text_after(payload, BEFORE)
    assert "| 6 Release | APPROVED | 2026-11-23 |" in after
    assert "| 5 Build | APPROVED | 2026-11-20 |" in after


def test_text_after_write_uses_new_content():
    payload = {"tool_name": "Write", "tool_input": {
        "file_path": "docs/state.md",
        "content": "| 6 Release | APPROVED | 2026-11-23 |\n",
    }}
    assert gate.text_after(payload, BEFORE) == "| 6 Release | APPROVED | 2026-11-23 |\n"

STATE_PATH = r"C:\raid-factory\raid-factory\docs\state.md"

TWO_DRAFTS = """| Stage | Status | Approved on |
|---|---|---|
| 5 Build | DRAFT | |
| 6 Release | DRAFT | |
"""


def approve_6(path=STATE_PATH):
    return {"tool_name": "Edit", "tool_input": {
        "file_path": path,
        "old_string": "| 6 Release | DRAFT | |",
        "new_string": "| 6 Release | APPROVED | 2026-11-23 |",
    }}


def fake_trace(code, text=""):
    return lambda stage: (code, text)


def test_blocks_approval_when_trace_has_errors():
    code, msg = gate.decide(approve_6(), BEFORE, fake_trace(1, "C05 orphan NEED-12"))
    assert code == 2
    assert "C05 orphan NEED-12" in msg


def test_allows_approval_when_trace_is_clean():
    code, _ = gate.decide(approve_6(), BEFORE, fake_trace(0))
    assert code == 0


def test_blocks_approval_of_two_stages_at_once():
    payload = {"tool_name": "Write", "tool_input": {
        "file_path": STATE_PATH,
        "content": TWO_DRAFTS.replace("DRAFT | |", "APPROVED | 2026-11-23 |"),
    }}
    code, msg = gate.decide(payload, TWO_DRAFTS, fake_trace(0))
    assert code == 2
    assert "one stage at a time" in msg


def test_blocks_when_trace_crashes():
    code, msg = gate.decide(approve_6(), BEFORE, fake_trace(3, "ModuleNotFoundError: duckdb"))
    assert code == 2
    assert "duckdb" in msg


def test_ignores_other_files():
    other = r"C:\raid-factory\raid-factory\docs\architecture.md"
    code, _ = gate.decide(approve_6(other), BEFORE, fake_trace(1, "should not matter"))
    assert code == 0


def run_gate_raw(text: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(GATE)], input=text, capture_output=True, text=True
    )


def test_garbage_input_blocks():
    assert run_gate_raw("this is not json").returncode == 2


def test_empty_input_blocks():
    assert run_gate_raw("").returncode == 2


ROOT_WIN = r"C:\raid-factory\raid-factory"


def edit_of(path):
    return {"tool_name": "Edit", "tool_input": {
        "file_path": path, "old_string": "a", "new_string": "b"}}


@pytest.mark.parametrize("path", [
    ROOT_WIN + r"\docs\reviews\trace-accepted.md",
    ROOT_WIN + r"\tools\trace\checks.sql",
    ROOT_WIN + r"\tools\trace\gate.py",
    ROOT_WIN + r"\tools\trace\tests\test_gate.py",
    ROOT_WIN + r"\.claude\settings.json",
    ROOT_WIN + r"\.claude\settings.local.json",
])
def test_protected_files_are_blocked(path):
    code, msg = gate.decide(edit_of(path), BEFORE, fake_trace(0))
    assert code == 2
    assert "owner" in msg


def test_trace_output_folder_is_not_protected():
    path = ROOT_WIN + r"\tools\trace\out\findings.csv"
    code, _ = gate.decide(edit_of(path), BEFORE, fake_trace(0))
    assert code == 0


def bash(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


@pytest.mark.parametrize("command", [
    'echo "| 6 Release | APPROVED | x |" > docs/state.md',
    "(Get-Content docs/state.md) -replace 'DRAFT','APPROVED' | Set-Content docs/state.md",
    "sed -i 's/DRAFT/APPROVED/' docs/state.md",
    "Copy-Item other.md docs\\state.md",
])
def test_bash_writes_to_state_md_are_blocked(command):
    code, msg = gate.decide(bash(command), BEFORE, fake_trace(0))
    assert code == 2
    assert "owner" in msg


@pytest.mark.parametrize("command", [
    "cat docs/state.md",
    "Select-String APPROVED docs/state.md",
    "python tools/trace/trace.py --stage 6",
    "git --no-pager status --short",
])
def test_bash_reads_are_allowed(command):
    code, _ = gate.decide(bash(command), BEFORE, fake_trace(0))
    assert code == 0

def powershell(command):
    return {"tool_name": "PowerShell", "tool_input": {"command": command}}


def test_powershell_writes_to_state_md_are_blocked():
    cmd = "(Get-Content docs/state.md) -replace 'DRAFT','APPROVED' | Set-Content docs/state.md"
    code, msg = gate.decide(powershell(cmd), BEFORE, fake_trace(0))
    assert code == 2