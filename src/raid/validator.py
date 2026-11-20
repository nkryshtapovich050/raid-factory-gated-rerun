"""COMP-03 — Schema Validator.

Accepts the {"proposals": [...]} format produced by /raid-extract (ADR-002).
Also accepts a plain JSON array for forward compatibility.
The optional 'source_date' field from /raid-extract is accepted and ignored.

Deviation from SPEC-EPIC-1-01 (plain array): tracked as Defect D-002.
"""
import json
from datetime import date
from pathlib import Path

REQUIRED_FIELDS = {"type", "title", "description", "owner", "severity", "source_excerpt"}
VALID_TYPES = {"Risk", "Assumption", "Issue", "Dependency"}
VALID_SEVERITIES = {"High", "Medium", "Low"}


class ValidationError(Exception):
    pass


def validate_pending(path: Path) -> list[dict]:
    """Load and validate pending.json. Returns the list of proposals.

    Raises ValidationError with the offending field name on failure.
    Raises ValidationError wrapping JSONDecodeError on parse failure.
    Never modifies raid-log.json.
    """
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValidationError(f"pending.json could not be parsed: {e}") from e

    # Accept {"proposals": [...]} (from /raid-extract) or plain array
    if isinstance(raw, dict):
        if "proposals" not in raw:
            raise ValidationError("pending.json object must have a 'proposals' key")
        proposals = raw["proposals"]
    elif isinstance(raw, list):
        proposals = raw
    else:
        raise ValidationError(
            "pending.json must be a JSON array or an object with a 'proposals' key"
        )

    if not isinstance(proposals, list):
        raise ValidationError("'proposals' must be a JSON array")

    for i, p in enumerate(proposals):
        for field in REQUIRED_FIELDS:
            if field not in p:
                raise ValidationError(
                    f"proposal[{i}] missing required field: '{field}' (expected type: string)"
                )
        if p["type"] not in VALID_TYPES:
            raise ValidationError(
                f"proposal[{i}] invalid type: '{p['type']}'; "
                f"must be one of {sorted(VALID_TYPES)}"
            )
        if p["severity"] not in VALID_SEVERITIES:
            raise ValidationError(
                f"proposal[{i}] invalid severity: '{p['severity']}'; "
                f"must be one of {sorted(VALID_SEVERITIES)}"
            )
        if not isinstance(p["title"], str) or not p["title"].strip():
            raise ValidationError(f"proposal[{i}] 'title' must be a non-empty string")
        if not isinstance(p["source_excerpt"], str) or not p["source_excerpt"].strip():
            raise ValidationError(
                f"proposal[{i}] 'source_excerpt' must be a non-empty string"
            )
        if p.get("due_date") is not None:
            try:
                date.fromisoformat(p["due_date"])
            except (ValueError, AttributeError):
                raise ValidationError(
                    f"proposal[{i}] 'due_date' is not a valid ISO-8601 date: '{p['due_date']}'"
                )

    return proposals
