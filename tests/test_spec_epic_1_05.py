"""SPEC-EPIC-1-05 — /raid-extract slash command.

Story EPIC-1-05. Covers REQ-018.
Automated tests only; MANUAL checks are recorded in docs/reviews/stage-5-extract-runs.md.
"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SPEC    = REPO / "docs" / "specs" / "SPEC-EPIC-1-05.md"
SCHEMA  = REPO / "src" / "raid" / "schemas" / "pending.schema.json"
COMMAND = REPO / ".claude" / "commands" / "raid-extract.md"

CONTRACT_KEYS = (
    "type", "title", "description", "owner",
    "severity", "due_date", "source_excerpt", "source_date",
)
REQUIRED_KEYS = {
    "type", "title", "description", "owner",
    "severity", "due_date", "source_excerpt",
}  # source_date is optional per the spec table


def test_schema_matches_contract_table():
    """ADR-004: schema required/all keys match the contract table in SPEC-EPIC-1-05 exactly."""
    rows = re.findall(r"^\| `(\w+)` \| (yes|no) \|",
                      SPEC.read_text(encoding="utf-8"), re.M)
    assert len(rows) == 8, f"expected 8 contract rows, found {len(rows)}"
    table = {key: req == "yes" for key, req in rows}

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    item = schema["properties"]["proposals"]["items"]
    assert set(item["properties"]) == set(table), (
        f"schema properties {set(item['properties'])} != table keys {set(table)}"
    )
    required_in_schema = set(item["required"])
    required_in_table = {k for k, req in table.items() if req}
    assert required_in_schema == required_in_table, (
        f"schema required {required_in_schema} != table required {required_in_table}"
    )
    assert item["additionalProperties"] is False


def test_command_file_mentions_all_keys():
    """REQ-018: every contract key appears in the command file so prompt and schema cannot drift."""
    text = COMMAND.read_text(encoding="utf-8")
    missing = [k for k in CONTRACT_KEYS if f"`{k}`" not in text and k not in text]
    assert not missing, f"command file does not mention: {missing}"
