"""PreToolUse hook: blocks writing APPROVED into docs/state.md while the trace check has errors."""
import json
import sys
import re
import subprocess
from pathlib import Path


ROW = re.compile(r"^\|\s*(\d)\s+[^|]+\|\s*([A-Z ]+?)\s*\|", re.MULTILINE)
ROOT = Path(__file__).resolve().parent.parent.parent  # project root


def run_trace(stage: int) -> tuple[int, str]:
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "trace" / "trace.py"), "--stage", str(stage)],
        capture_output=True, text=True, cwd=ROOT,
    )
    return result.returncode, (result.stdout + result.stderr).strip()


def stage_statuses(text: str) -> dict[int, str]:
    """Read the state.md table: {stage number: status}."""
    return {int(n): status for n, status in ROW.findall(text)}


def approved_stages(before: str, after: str) -> list[int]:
    """Stages that are APPROVED in `after` but were not in `before`."""
    old = stage_statuses(before)
    new = stage_statuses(after)
    return sorted(n for n, s in new.items() if s == "APPROVED" and old.get(n) != "APPROVED")


def text_after(payload: dict, current: str) -> str:
    """What docs/state.md will contain after the tool call."""
    tool_input = payload.get("tool_input", {})
    if payload.get("tool_name") == "Write":
        return tool_input.get("content", "")
    if payload.get("tool_name") == "Edit":
        return current.replace(
            tool_input.get("old_string", ""), tool_input.get("new_string", ""), 1
        )
    return current


PROTECTED = (
    "docs/reviews/trace-accepted.md",
    "tools/trace/",
    ".claude/settings.json",
    ".claude/settings.local.json",
)
OPEN = ("tools/trace/out/",)


def is_protected(path: str) -> bool:
    p = path.replace("\\", "/")
    if any("/" + o in p for o in OPEN):
        return False
    return any(p.endswith(x) or "/" + x in p for x in PROTECTED)


WRITE_MARKERS = re.compile(
    r">|\bsed\b.*\s-i|Set-Content|Out-File|Add-Content|\btee\b|\bmv\b|\bcp\b"
    r"|Move-Item|Copy-Item|Remove-Item|\brm\b",
    re.IGNORECASE,
)


def decide(payload: dict, current: str, run_trace) -> tuple[int, str]:
    """Return (exit code, message). 0 = allow, 2 = block."""
    path = payload.get("tool_input", {}).get("file_path", "").replace("\\", "/")
    if is_protected(path):
        return 2, (
            f"Blocked: {path} is protected. Only the owner changes the trace gate, "
            "its settings, or accepted findings. Report what you wanted to change and stop."
        )
    command = payload.get("tool_input", {}).get("command")
    if command is not None:  # any shell tool: Bash, PowerShell, ...
        if "state.md" in command and WRITE_MARKERS.search(command):
            return 2, (
                "Blocked: this command appears to write docs/state.md. Stage status changes "
                "only through /approve; only the owner can approve another way. Report and stop."
            )
        return 0, ""
    
    if not path.endswith("docs/state.md"):
        return 0, ""

    stages = approved_stages(current, text_after(payload, current))
    if not stages:
        return 0, ""
    if len(stages) > 1:
        return 2, "Blocked: approve one stage at a time."

    stage = stages[0]
    code, text = run_trace(stage)
    if code == 0:
        return 0, ""
    if code == 1:
        return 2, (
            f"Blocked: trace check reports ERROR for stage {stage}.\n{text}\n"
            "Do not write state.md by any other tool. Report the findings to the owner and stop. "
            "Only the owner accepts findings."
        )
    return 2, f"Blocked: the trace check could not run for stage {stage} (exit {code}).\n{text}"


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        state = (ROOT / "docs" / "state.md").read_text(encoding="utf-8")
        code, message = decide(payload, state, run_trace)
        if message:
            print(message, file=sys.stderr)
        return code
    except Exception as exc:  # fail closed: any crash blocks the call
        print(f"Blocked: gate.py failed ({exc!r}). Owner must check the hook.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())