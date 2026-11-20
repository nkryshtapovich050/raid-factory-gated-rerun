"""SPEC-EPIC-5-01 — Data safety and quality gates.
Story EPIC-5-01. Covers NFR-001, NFR-002, NFR-003, NFR-006, NFR-007.

Note: test_coverage_gate is a pytest-config gate (--cov-fail-under=80),
not a test function. See pyproject.toml addopts. (stage-4-review MINOR-02)
"""
import ast
import time
from pathlib import Path
from unittest.mock import patch

import pytest

from raid import store
from raid.cli import cmd_flag, cmd_list, cmd_show, cmd_update
from tests.conftest import make_1000_items, make_log, open_risk_item

TODAY = __import__("datetime").date(2026, 11, 20)
SRC_DIR = Path(__file__).parent.parent / "src" / "raid"
NETWORK_SYMBOLS = {"requests", "httpx", "urllib.request", "socket", "http.client"}


# ------------------------------------------------------------------
# NFR-001 — Performance ≤2s on 1,000-item log
# ------------------------------------------------------------------

@pytest.fixture(scope="module")
def big_log(tmp_path_factory):
    p = tmp_path_factory.mktemp("perf") / "raid-log.json"
    import json
    p.write_text(json.dumps(make_1000_items()), encoding="utf-8")
    return p


def test_perf_list_1000_items(big_log):
    t = time.perf_counter()
    cmd_list(today=TODAY, log_path=big_log)
    assert time.perf_counter() - t < 2.0


def test_perf_show_1000_items(big_log):
    t = time.perf_counter()
    cmd_show("R-500", log_path=big_log)
    assert time.perf_counter() - t < 2.0


def test_perf_flag_1000_items(big_log):
    t = time.perf_counter()
    cmd_flag(today=TODAY, log_path=big_log)
    assert time.perf_counter() - t < 2.0


def test_perf_update_1000_items(tmp_path, big_log):
    import shutil
    log = tmp_path / "raid-log.json"
    shutil.copy(big_log, log)
    t = time.perf_counter()
    cmd_update("R-500", ["severity=Low"], today=TODAY, log_path=log)
    assert time.perf_counter() - t < 2.0


# ------------------------------------------------------------------
# NFR-002 — Atomic write crash safety
# ------------------------------------------------------------------

def test_atomic_write_crash_safe(tmp_path):
    log = make_log(tmp_path, [open_risk_item()])
    original = store.load(log)

    def _raise_before_replace(src, dst):
        raise OSError("simulated crash after temp write")

    with patch("os.replace", side_effect=_raise_before_replace):
        try:
            store.save([open_risk_item(id="R-002", title="New")], log)
        except OSError:
            pass

    assert store.load(log) == original


# ------------------------------------------------------------------
# NFR-003 — No network imports in CLI source
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# CLI entry() and argparse coverage
# ------------------------------------------------------------------

def test_build_parser_list_flags():
    from raid.cli import _build_parser
    p = _build_parser()
    args = p.parse_args(["list", "--all", "--owner", "Priya"])
    assert args.all is True
    assert args.owner == "Priya"


def test_build_parser_add_args():
    from raid.cli import _build_parser
    p = _build_parser()
    args = p.parse_args(["add", "--type", "Risk", "--title", "Budget risk",
                         "--severity", "High", "--owner", "Sean"])
    assert args.item_type == "Risk"
    assert args.title == "Budget risk"


def test_entry_list_command(tmp_path, monkeypatch, capsys):
    import sys
    from raid import store
    from raid.cli import entry
    make_log(tmp_path, [open_risk_item()])
    monkeypatch.setattr(sys, "argv", ["raid", "list"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0
    assert "R-001" in capsys.readouterr().out


def test_entry_flag_command(tmp_path, monkeypatch):
    import sys
    from raid import store
    from raid.cli import entry
    make_log(tmp_path, [open_risk_item()])
    monkeypatch.setattr(sys, "argv", ["raid", "flag"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0


def test_entry_add_command(tmp_path, monkeypatch, capsys):
    import sys
    from raid import store
    from raid.cli import entry
    make_log(tmp_path)
    monkeypatch.setattr(sys, "argv", ["raid", "add", "--type", "Risk",
                                      "--title", "New risk", "--severity", "High"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0
    items = store.load(tmp_path / "raid-log.json")
    assert items[0]["title"] == "New risk"


def test_entry_update_command(tmp_path, monkeypatch):
    import sys
    from raid import store
    from raid.cli import entry
    make_log(tmp_path, [open_risk_item()])
    monkeypatch.setattr(sys, "argv", ["raid", "update", "R-001", "severity=Low"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0
    items = store.load(tmp_path / "raid-log.json")
    assert items[0]["severity"] == "Low"


def test_entry_close_command(tmp_path, monkeypatch):
    import sys
    from raid import store
    from raid.cli import entry
    make_log(tmp_path, [open_risk_item()])
    monkeypatch.setattr(sys, "argv", ["raid", "close", "R-001", "--reason", "done"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0
    items = store.load(tmp_path / "raid-log.json")
    assert items[0]["status"] == "Closed"


def test_entry_show_command(tmp_path, monkeypatch, capsys):
    import sys
    from raid import store
    from raid.cli import entry
    make_log(tmp_path, [open_risk_item()])
    monkeypatch.setattr(sys, "argv", ["raid", "show", "R-001"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0
    assert "Security review" in capsys.readouterr().out


def test_entry_summary_stdout(tmp_path, monkeypatch, capsys):
    import sys
    from raid import store
    from raid.cli import entry
    from raid import summary as _summary
    make_log(tmp_path, [open_risk_item()])
    monkeypatch.setattr(sys, "argv", ["raid", "summary", "--stdout"])
    monkeypatch.setattr(store, "LOG_FILE", tmp_path / "raid-log.json")
    monkeypatch.setattr(_summary, "META_FILE", tmp_path / "raid-meta.json")
    with pytest.raises(SystemExit) as exc:
        entry()
    assert exc.value.code == 0
    assert "RAID Summary" in capsys.readouterr().out


def test_coverage_gate():
    """Verify that the --cov-fail-under=80 gate is wired in pyproject.toml (NFR-006)."""
    import tomllib
    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    config = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    addopts = (
        config.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("addopts", "")
    )
    assert "--cov-fail-under=80" in addopts, (
        "Coverage gate not found in pyproject.toml [tool.pytest.ini_options] addopts"
    )


def test_no_network_imports_in_cli():
    for py_file in SRC_DIR.glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in NETWORK_SYMBOLS, (
                        f"{py_file.name}: found network import '{alias.name}'"
                    )
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                root = module.split(".")[0]
                assert root not in NETWORK_SYMBOLS, (
                    f"{py_file.name}: found network import 'from {module}'"
                )
