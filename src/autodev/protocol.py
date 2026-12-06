from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

ACTION_SCHEMA = {
    "type": "object",
    "required": ["thought", "action"],
    "properties": {
        "thought": {"type": "string", "maxLength": 300},
        "action": {"type": "string", "enum": [
            "write_file", "edit_file", "read_file", "list_files", "search", "run", "finish"
        ]},
        "path": {"type": "string"},
        "content": {"type": "string"},
        "old": {"type": "string"},
        "new": {"type": "string"},
        "pattern": {"type": "string"},
        "cmd": {"type": "string"},
        "summary": {"type": "string"},
    },
}

REQUIRED_FIELDS = {
    "write_file": ("path", "content"),
    "edit_file": ("path", "old", "new"),
    "read_file": ("path",),
    "search": ("pattern",),
    "run": ("cmd",),
    "finish": ("summary",),
}


@dataclass(frozen=True)
class Action:
    name: str
    values: dict[str, Any]

    def signature(self) -> str:
        return json.dumps({"action": self.name, **self.values}, sort_keys=True)


class ProtocolError(ValueError):
    pass


def _first_object(text: str) -> str | None:
    start = text.find("{")
    if start < 0:
        return None
    depth = 0
    quoted = escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    return None


def parse_action(reply: str) -> Action:
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", reply.strip(), flags=re.IGNORECASE)
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        block = _first_object(text)
        if block is None:
            raise ProtocolError("Invalid JSON action.") from None
        try:
            value = json.loads(block)
        except json.JSONDecodeError as exc:
            raise ProtocolError("Invalid JSON action.") from exc
    if not isinstance(value, dict):
        raise ProtocolError("Action must be a JSON object.")
    name = value.get("action")
    if name not in {
        "write_file",
        "edit_file",
        "read_file",
        "list_files",
        "search",
        "run",
        "finish",
    }:
        raise ProtocolError(f"Unknown action: {name!r}.")
    if "thought" not in value:
        raise ProtocolError("Action is missing: thought.")
    missing = [field for field in REQUIRED_FIELDS.get(name, ()) if field not in value]
    if missing:
        raise ProtocolError(f"Action {name!r} is missing: {', '.join(missing)}.")
    if not isinstance(value["thought"], str):
        raise ProtocolError("thought must be a string.")
    if len(value["thought"]) > 300:
        raise ProtocolError("thought must be at most 300 characters.")
    for field in REQUIRED_FIELDS.get(name, ()):
        if not isinstance(value[field], str):
            raise ProtocolError(f"{field} must be a string.")
    return Action(name, value)
