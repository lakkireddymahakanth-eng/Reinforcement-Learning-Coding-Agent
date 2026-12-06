from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

try:
    import tomllib
except ImportError:
    import tomli as tomllib

from autodev.config import ConfigError, SandboxConfig, default_config_path, load_config
from autodev.llm import TransformersClient
from autodev.orchestrator import run_project, slugify
from autodev.report import generate_report
from autodev.sandbox import ensure_docker_ready


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="autodev",
        description="Build and improve projects using a local model.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="build a new project and improve it")
    group = run.add_mutually_exclusive_group(required=True)
    group.add_argument("--goal")
    group.add_argument("--goals", type=Path, help="TOML project queue")
    run.add_argument("--workspace", type=Path, default=Path("runs"))
    run.add_argument("--model")
    run.add_argument("--adapter")
    run.add_argument("--rounds", type=int)
    run.add_argument("--steps", type=int)
    run.add_argument("--config", type=Path, default=default_config_path())

    resume = sub.add_parser("resume", help="continue an interrupted run")
    resume.add_argument("run_dir", type=Path)
    resume.add_argument("--config", type=Path, default=default_config_path())
    resume.add_argument("--model")
    resume.add_argument("--adapter")
    resume.add_argument("--rounds", type=int)
    resume.add_argument("--steps", type=int)

    report = sub.add_parser("report", help="regenerate a run report")
    report.add_argument("run_dir", type=Path)
    sub.add_parser("doctor", help="check the local Python/model environment")
    return parser


def _overrides(args: argparse.Namespace) -> dict:
    return {
        "model.model": getattr(args, "model", None),
        "model.adapter": getattr(args, "adapter", None),
        "run.rounds": getattr(args, "rounds", None),
        "run.steps_per_episode": getattr(args, "steps", None),
    }


def _load_goals(path: Path) -> list[tuple[str, str]]:
    with path.open("rb") as stream:
        data = tomllib.load(stream)
    projects = data.get("projects")
    if not isinstance(projects, list) or not projects:
        raise ConfigError("goals TOML must contain one or more [[projects]] entries.")
    result = []
    for index, project in enumerate(projects, 1):
        if not isinstance(project, dict) or not project.get("goal"):
            raise ConfigError(f"Project entry {index} must contain a goal.")
        name = str(project.get("name") or f"project-{index}")
        result.append((name, str(project["goal"])))
    return result


def _doctor(model: str, sandbox: SandboxConfig) -> int:
    failures = 0
    python_status = "OK" if sys.version_info >= (3, 10) else "requires 3.10+"
    print(f"Python: {sys.version.split()[0]} {python_status}")
    if sys.version_info < (3, 10):
        failures += 1
    git_ok = shutil.which("git") is not None
    print(f"Git: {'available' if git_ok else 'not found'}")
    failures += not git_ok
    pytest_ok = find_spec("pytest") is not None
    print(f"pytest: {'available' if pytest_ok else 'not installed'}")
    failures += not pytest_ok
    torch_ok = find_spec("torch") is not None
    transformers_ok = find_spec("transformers") is not None
    local_install = 'not installed (pip install -e ".[local]")'
    print(f"PyTorch: {'available' if torch_ok else local_install}")
    print(f"Transformers: {'available' if transformers_ok else local_install}")
    failures += not (torch_ok and transformers_ok)
    model_path = Path(model).expanduser()
    cached = model_path.exists()
    if not cached and find_spec("huggingface_hub"):
        try:
            from huggingface_hub import try_to_load_from_cache
            cached = try_to_load_from_cache(model, "config.json") is not None
        except (OSError, ValueError):
            cached = False
    print(f"Model: {model} - {'available locally' if cached else 'not found in local files/cache'}")
    failures += not cached
    try:
        ensure_docker_ready(sandbox.docker_image)
    except RuntimeError as exc:
        print(f"Docker: unavailable ({exc})")
        failures += 1
    else:
        print(f"Docker: daemon and image {sandbox.docker_image} available")
    print("Network: not used; model loading is offline-only.")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "doctor":
            config = load_config(default_config_path())
            return _doctor(config.model.model, config.sandbox)
        if args.command == "report":
            print(generate_report(args.run_dir))
            return 0
        config = load_config(args.config, _overrides(args))
        llm = TransformersClient(config.model)
        if args.command == "run":
            if args.goal:
                goal = args.goal
                run_dir = args.workspace / slugify(goal)
                report = run_project(run_dir, goal, config.model.model, llm, config)
                print(report)
            else:
                for name, goal in _load_goals(args.goals):
                    report = run_project(args.workspace / slugify(name), goal,
                                         config.model.model, llm, config)
                    print(report)
            return 0
        if args.command == "resume":
            state_path = args.run_dir / "state.json"
            if not state_path.exists():
                raise ConfigError(f"No state.json found in {args.run_dir}")
            state = json.loads(state_path.read_text(encoding="utf-8"))
            report = run_project(args.run_dir, state["goal"], config.model.model, llm, config)
            print(report)
            return 0
    except (ConfigError, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"autodev: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
