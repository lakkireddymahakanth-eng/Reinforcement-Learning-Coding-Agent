import json
import subprocess
import sys

import pytest

from autodev.config import ConfigError, load_config
from autodev.protocol import ProtocolError, parse_action


def test_config_precedence_and_tuple_globs(tmp_path):
    path = tmp_path / "autodev.toml"
    path.write_text("[model]\nmodel='cached-model'\n[run]\nrounds=4\n")
    config = load_config(path, {"model.model": "local/path", "run.rounds": 2})
    assert config.model.model == "local/path"
    assert config.run.rounds == 2
    assert isinstance(config.sandbox.protected_globs, tuple)


def test_config_rejects_bad_mode(tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text("[sandbox]\nmode='unsafe'\n")
    with pytest.raises(ConfigError):
        load_config(path)


@pytest.mark.parametrize("reply", [
    '```json\n{"thought":"ok","action":"finish","summary":"done"}\n```',
    'Answer: {"thought":"ok","action":"finish","summary":"done"} end',
])
def test_action_parses_fenced_and_surrounded_json(reply):
    assert parse_action(reply).name == "finish"


def test_action_checks_required_fields_and_unknown_actions():
    with pytest.raises(ProtocolError, match="missing"):
        parse_action(json.dumps({"action": "write_file", "thought": ""}))
    with pytest.raises(ProtocolError, match="Unknown"):
        parse_action('{"action":"delete_file"}')
    with pytest.raises(ProtocolError, match="thought"):
        parse_action('{"action":"finish","summary":"done"}')
    with pytest.raises(ProtocolError, match="300"):
        parse_action(json.dumps({"action": "finish", "thought": "x" * 301, "summary": "done"}))


def test_action_extracts_balanced_object_with_braces_in_string():
    parsed = parse_action('prefix {"action":"finish","thought":"ok","summary":"{done}"} suffix')
    assert parsed.values["summary"] == "{done}"


def test_module_cli_entrypoints():
    for module in ("autodev", "autodev.cli"):
        result = subprocess.run(
            [sys.executable, "-m", module, "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert "usage: autodev" in result.stdout
