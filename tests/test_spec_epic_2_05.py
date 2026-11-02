"""SPEC-EPIC-2-05 — raid add: manual item entry without pending.json.

Story EPIC-2-05. Covers REQ-007.
"""
from helpers import log_items, log_path, reviewed_project, run, TODAY, P1_TITLE


def test_add_creates_next_id(tmp_path):
    """REQ-007: raid add creates R-002 with status=Open and raised_date=today."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "add", "--type", "Risk",
                  "--title", "Key analyst on leave in November",
                  "--owner", "Sean Murphy", "--severity", "Medium")
    assert code == 0
    items = log_items(folder)
    assert "R-002" in items
    item = items["R-002"]
    assert item["status"] == "Open"
    from raid.store import created_on
    assert created_on(item) == TODAY


def test_add_source_excerpt_is_manually_added(tmp_path):
    """REQ-007: source_excerpt is exactly 'manually added'."""
    folder = reviewed_project(tmp_path)
    run(folder, "add", "--type", "Risk",
        "--title", "Key analyst on leave", "--owner", "Sean Murphy",
        "--severity", "Medium")
    _, output = run(folder, "show", "R-002")
    assert "manually added" in output


def test_add_assigns_correct_type_id(tmp_path):
    """REQ-004: --type Dependency creates D-002 (D-001 already exists)."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "add", "--type", "Dependency",
                  "--title", "Waiting on legal sign-off", "--owner", "Sean Murphy",
                  "--severity", "High")
    assert code == 0
    assert "D-002" in log_items(folder)


def test_add_without_owner_prompts(tmp_path):
    """REQ-006: if --owner omitted, CLI prompts for owner."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "add", "--type", "Risk",
                  "--title", "Test risk", "--severity", "Low",
                  answers="Lena Chen\n")
    assert code == 0
    r002 = log_items(folder).get("R-002")
    assert r002 is not None
    assert r002["owner"] == "Lena Chen"


def test_add_empty_owner_prompt_repeats(tmp_path):
    """REQ-006: empty Enter repeats the owner prompt."""
    folder = reviewed_project(tmp_path)
    code, _ = run(folder, "add", "--type", "Risk",
                  "--title", "Test risk", "--severity", "Low",
                  answers="\nLena Chen\n")
    assert code == 0
    assert log_items(folder)["R-002"]["owner"] == "Lena Chen"


def test_add_no_type_refused(tmp_path):
    """REQ-007: omitting --type exits 1; log unchanged."""
    folder = reviewed_project(tmp_path)
    before = log_path(folder).read_bytes()
    code, _ = run(folder, "add", "--title", "Some risk")
    assert code == 1
    assert log_path(folder).read_bytes() == before


def test_add_no_duplicate_check(tmp_path):
    """EPIC-1-04: adding with same title as existing item is accepted without warning."""
    folder = reviewed_project(tmp_path)
    code, output = run(folder, "add", "--type", "Risk",
                       "--title", P1_TITLE, "--owner", "Sean Murphy",
                       "--severity", "Medium")
    assert code == 0
    assert "duplicate" not in output.lower()
