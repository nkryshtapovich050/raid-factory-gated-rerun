"""SPEC-EPIC-2-07 — no-delete enforcement.

Story EPIC-2-07. Covers REQ-016.
"""
import inspect
import io

from helpers import log_path, reviewed_project, TODAY


def test_help_has_no_delete(tmp_path):
    """REQ-016: --help output contains no delete or remove sub-command."""
    from raid.cli import main
    out = io.StringIO()
    try:
        main(["--help"], today=TODAY, stdin=io.StringIO(), stdout=out, project_dir=tmp_path)
    except SystemExit:
        pass
    help_text = out.getvalue().lower()
    assert "delete" not in help_text
    assert "remove" not in help_text


def test_raid_delete_exits_nonzero(tmp_path):
    """REQ-016: raid delete R-001 exits non-zero."""
    folder = reviewed_project(tmp_path)
    from raid.cli import main
    out = io.StringIO()
    try:
        code = main(["delete", "R-001"], today=TODAY,
                    stdin=io.StringIO(), stdout=out, project_dir=folder)
        assert code != 0
    except SystemExit as exc:
        assert exc.code != 0


def test_log_unchanged_after_delete_attempt(tmp_path):
    """REQ-016: log byte-identical after raid delete attempt."""
    folder = reviewed_project(tmp_path)
    before = log_path(folder).read_bytes()
    from raid.cli import main
    out = io.StringIO()
    try:
        main(["delete", "R-001"], today=TODAY,
             stdin=io.StringIO(), stdout=out, project_dir=folder)
    except SystemExit:
        pass
    assert log_path(folder).read_bytes() == before


def test_store_has_no_delete_function(tmp_path):
    """REQ-016: no delete/remove function in store.py."""
    from raid import store
    for name, obj in inspect.getmembers(store):
        if callable(obj):
            assert "delete" not in name.lower()
            assert "remove" not in name.lower()
