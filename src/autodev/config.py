from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import tomllib
except ImportError:
    import tomli as tomllib


class ConfigError(ValueError):
    """Invalid or unavailable configuration."""


@dataclass(frozen=True)
class ModelConfig:
    model: str = "deepseek-ai/deepseek-coder-1.3b-instruct"
    adapter: str | None = None
    temperature: float = 0.2
    max_new_tokens: int = 2048
    timeout_s: int = 900
    local_files_only: bool = True


@dataclass(frozen=True)
class RunConfig:
    rounds: int = 10
    steps_per_episode: int = 25
    build_steps: int = 50
    plateau_rounds: int = 5
    wall_clock_minutes: int = 0
    max_total_tokens: int = 0


@dataclass(frozen=True)
class SandboxConfig:
    mode: str = "docker"
    command_timeout_s: int = 120
    output_cap_chars: int = 3000
    memory_mb: int = 2048
    docker_image: str = "autodev-sandbox:latest"
    protected_globs: tuple[str, ...] = (".git/**", ".autodev/**", "gate.toml")


@dataclass(frozen=True)
class GateConfig:
    require_coverage: bool = False
    max_coverage_drop: float = 0.5
    require_lint: bool = False
    require_types: bool = False
    flaky_rerun: bool = True


@dataclass(frozen=True)
class AppConfig:
    model: ModelConfig = field(default_factory=ModelConfig)
    run: RunConfig = field(default_factory=RunConfig)
    sandbox: SandboxConfig = field(default_factory=SandboxConfig)
    gate: GateConfig = field(default_factory=GateConfig)


def _section(data: dict[str, Any], name: str) -> dict[str, Any]:
    value = data.get(name, {})
    if not isinstance(value, dict):
        raise ConfigError(f"Configuration section [{name}] must be a table.")
    return value


def load_config(path: Path | None = None, overrides: dict[str, Any] | None = None) -> AppConfig:
    """Load defaults, TOML values, then explicit CLI overrides."""
    data: dict[str, Any] = {}
    if path and path.exists():
        with path.open("rb") as stream:
            data = tomllib.load(stream)
    elif path and path.name != "autodev.toml":
        raise ConfigError(f"Configuration file not found: {path}")

    model = _section(data, "model")
    run = _section(data, "run")
    sandbox = _section(data, "sandbox")
    gate = _section(data, "gate")
    mapping = {
        "model": model,
        "run": run,
        "sandbox": sandbox,
        "gate": gate,
    }
    for key, value in (overrides or {}).items():
        section, _, field_name = key.partition(".")
        if section not in mapping or not field_name:
            raise ConfigError(f"Unknown configuration override: {key}")
        if value is not None:
            mapping[section][field_name] = value

    try:
        model_config = ModelConfig(**model)
        run_config = RunConfig(**run)
        sandbox_config = SandboxConfig(**{
            **sandbox,
            "protected_globs": tuple(sandbox.get(
                "protected_globs", SandboxConfig.protected_globs
            )),
        })
        gate_config = GateConfig(**gate)
    except TypeError as exc:
        raise ConfigError(f"Unknown or invalid configuration value: {exc}") from exc

    if model_config.temperature < 0 or model_config.max_new_tokens < 1:
        raise ConfigError("temperature must be non-negative and max_new_tokens positive.")
    if model_config.adapter is not None and not model_config.adapter.strip():
        raise ConfigError("model.adapter cannot be empty when set.")
    if run_config.rounds < 0 or run_config.steps_per_episode < 1 or run_config.build_steps < 1:
        raise ConfigError("rounds must be non-negative; episode step limits must be positive.")
    if sandbox_config.mode not in {"docker", "restricted"}:
        raise ConfigError("sandbox.mode must be 'docker' or 'restricted'.")
    if sandbox_config.command_timeout_s < 1 or sandbox_config.memory_mb < 64:
        raise ConfigError("Sandbox timeout must be positive and memory limit at least 64 MB.")
    if not sandbox_config.docker_image.strip():
        raise ConfigError("sandbox.docker_image cannot be empty.")
    if model_config.timeout_s < 1:
        raise ConfigError("model.timeout_s must be positive.")
    return AppConfig(model_config, run_config, sandbox_config, gate_config)


def default_config_path() -> Path:
    return Path(os.environ.get("AUTODEV_CONFIG", "autodev.toml"))
