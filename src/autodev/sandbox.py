from __future__ import annotations

import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import IO, Any, Callable, Protocol

from autodev.config import SandboxConfig

ALLOWED = {"python", "python3", "pytest", "ruff", "mypy", "ls", "cat", "head",
           "tail", "grep", "wc", "git"}
GIT_READONLY = {"status", "diff", "log", "show"}
FORBIDDEN_OPERATORS = re.compile(r"(?:>>?|<|&&|;|`|\$\()")


class CommandPolicyError(ValueError):
    pass


class SandboxRunner(Protocol):
    @property
    def config(self) -> SandboxConfig: ...

    def run(self, command: str) -> str: ...

    def run_hidden_tests(self, hidden_tests: Path) -> str: ...


def ensure_docker_ready(image: str) -> None:
    docker = shutil.which("docker")
    if docker is None:
        raise RuntimeError("Docker CLI is not installed.")
    checks = (
        ([docker, "info", "--format", "{{.ServerVersion}}"], "Docker daemon"),
        ([docker, "image", "inspect", image], "sandbox image"),
    )
    for command, label in checks:
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=10,
                shell=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError(f"Could not verify {label}: {exc}") from exc
        if result.returncode:
            detail = (result.stderr or result.stdout or "").strip()
            raise RuntimeError(
                f"{label} is unavailable: {detail or 'Docker command failed'}"
            )


def _environment() -> dict[str, str]:
    keys = ("PATH", "LANG", "SYSTEMROOT", "WINDIR", "PATHEXT", "COMSPEC")
    env = {key: os.environ[key] for key in keys if key in os.environ}
    home = tempfile.gettempdir()
    env.update({"HOME": home, "TMP": home, "TEMP": home, "PYTHONDONTWRITEBYTECODE": "1"})
    return env


class RestrictedSandbox:
    """Best-effort policy sandbox. This does not isolate malicious Python code."""

    def __init__(self, workspace: Path, config: SandboxConfig):
        self.workspace = workspace.resolve()
        self.config = config

    def _parse(self, command: str) -> list[list[str]]:
        if FORBIDDEN_OPERATORS.search(command):
            raise CommandPolicyError(
                "Shell operators and redirections are blocked; use separate run actions."
            )
        if any(char in command for char in ("\n", "\r", "\x00")):
            raise CommandPolicyError("Commands must be a single line.")
        parts = re.split(r"(?<!\\)\|", command)
        pipeline: list[list[str]] = []
        for part in parts:
            try:
                args = shlex.split(part.strip(), posix=(os.name != "nt"))
            except ValueError as exc:
                raise CommandPolicyError(f"Invalid command syntax: {exc}") from exc
            if os.name == "nt":
                args = [
                    arg[1:-1] if len(arg) >= 2 and arg[0] == arg[-1] and arg[0] in {"'", '"'}
                    else arg
                    for arg in args
                ]
            if not args:
                raise CommandPolicyError("Empty command in pipeline.")
            executable = Path(args[0]).name.lower()
            if executable.endswith(".exe"):
                executable = executable[:-4]
            if executable not in ALLOWED:
                raise CommandPolicyError(f"Command is not allowed: {args[0]}")
            if executable == "git" and (len(args) < 2 or args[1] not in GIT_READONLY):
                raise CommandPolicyError(
                    "Only read-only git status/diff/log/show commands are allowed."
                )
            if executable in {"ls", "cat", "head", "tail", "wc", "grep"}:
                positional = [arg for arg in args[1:] if not arg.startswith("-")]
                if executable == "grep" and positional:
                    positional = positional[1:]
                for item in positional:
                    candidate = (self.workspace / item).resolve()
                    if candidate != self.workspace and self.workspace not in candidate.parents:
                        raise CommandPolicyError("File arguments must stay inside the workspace.")
            if executable in {"python", "python3"}:
                if any(arg in args for arg in ("-c", "-e")):
                    raise CommandPolicyError("Inline Python execution is blocked.")
                if "-m" in args:
                    module_index = args.index("-m")
                    module = args[module_index + 1] if module_index + 1 < len(args) else ""
                    if module not in {"pytest", "unittest"}:
                        raise CommandPolicyError("Only python -m pytest or unittest is allowed.")
                else:
                    script_args = [arg for arg in args[1:] if not arg.startswith("-")]
                    script = (
                        (self.workspace / script_args[0]).resolve()
                        if script_args
                        else self.workspace
                    )
                    if script != self.workspace and self.workspace not in script.parents:
                        raise CommandPolicyError("Python scripts must be inside the workspace.")
            pipeline.append(args)
        return pipeline

    def _preexec(self) -> Callable[[], None] | None:
        if os.name != "posix":
            return None
        timeout = self.config.command_timeout_s
        memory = self.config.memory_mb * 1024 * 1024

        def apply_limits() -> None:
            resource: Any = __import__("resource")
            resource.setrlimit(resource.RLIMIT_CPU, (timeout + 1, timeout + 1))
            resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
            resource.setrlimit(
                resource.RLIMIT_FSIZE, (50 * 1024 * 1024, 50 * 1024 * 1024)
            )
            if hasattr(resource, "RLIMIT_NPROC"):
                resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))

        return apply_limits

    def _popen(self, args: list[str], **kwargs: Any) -> subprocess.Popen[str]:
        options: dict[str, Any] = dict(
            cwd=self.workspace, text=True, env=_environment(), shell=False,
            preexec_fn=self._preexec(),
        )
        if os.name == "nt":
            options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        options.update(kwargs)
        return subprocess.Popen(args, **options)

    def _kill(self, process: subprocess.Popen[str]) -> None:
        if process.poll() is not None:
            return
        if os.name == "posix":
            try:
                signal_api: Any = signal
                signal_api.killpg(process.pid, signal_api.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            process.kill()

    def run(self, command: str) -> str:
        try:
            pipeline = self._parse(command)
            output = self._run_pipeline(pipeline)
            match = re.search(r"\n\[exit code: -?\d+\]$", output)
            if match:
                status = output[match.start():]
                body = output[:match.start()]
                remaining = max(0, self.config.output_cap_chars - len(status))
                return body[-remaining:] + status if remaining else status
            return output[-self.config.output_cap_chars:] or "(no output)"
        except CommandPolicyError as exc:
            return f"blocked command: {exc}"
        except subprocess.TimeoutExpired:
            return f"[timeout after {self.config.command_timeout_s}s]"
        except OSError as exc:
            return f"command error: {exc}"

    def run_hidden_tests(self, hidden_tests: Path) -> str:
        if not hidden_tests.is_dir():
            return f"hidden test directory not found: {hidden_tests}"
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-v",
                    "--disable-warnings",
                    str(hidden_tests.resolve()),
                ],
                cwd=self.workspace,
                env={**_environment(), "PYTHONPATH": str(self.workspace)},
                capture_output=True,
                text=True,
                timeout=self.config.command_timeout_s,
                shell=False,
            )
        except subprocess.TimeoutExpired:
            return f"[timeout after {self.config.command_timeout_s}s]"
        except OSError as exc:
            return f"hidden test execution error: {exc}"
        output = (result.stdout + result.stderr).strip()
        return (output + f"\n[exit code: {result.returncode}]").strip()

    def _run_pipeline(self, commands: list[list[str]]) -> str:
        if len(commands) == 1:
            process = self._popen(commands[0], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  start_new_session=(os.name == "posix"))
            try:
                stdout, stderr = process.communicate(timeout=self.config.command_timeout_s)
            except subprocess.TimeoutExpired:
                self._kill(process)
                process.communicate()
                raise
            text = stdout + stderr
            return (text + f"\n[exit code: {process.returncode}]").strip()

        processes: list[subprocess.Popen[str]] = []
        previous: IO[str] | None = None
        try:
            for index, args in enumerate(commands):
                proc = self._popen(
                    args, stdin=previous, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE if index == len(commands) - 1 else subprocess.DEVNULL,
                    start_new_session=(os.name == "posix"),
                )
                if previous is not None:
                    previous.close()
                previous = proc.stdout
                processes.append(proc)
            try:
                stdout, stderr = processes[-1].communicate(timeout=self.config.command_timeout_s)
            except subprocess.TimeoutExpired:
                for proc in processes:
                    self._kill(proc)
                for proc in processes:
                    proc.communicate()
                raise
            failures = [proc.returncode for proc in processes if proc.returncode]
            status = f"\n[exit code: {failures[-1]}]" if failures else ""
            return (stdout + stderr + status).strip()
        finally:
            for proc in processes:
                if proc.poll() is None:
                    self._kill(proc)
                    proc.wait()


class DockerSandbox:
    """Run each command in a disposable, offline, resource-limited container."""

    def __init__(self, workspace: Path, config: SandboxConfig):
        self.workspace = workspace.resolve()
        self.config = config
        self._policy = RestrictedSandbox(workspace, config)
        self._ready = False

    def _ensure_ready(self) -> None:
        if self._ready:
            return
        ensure_docker_ready(self.config.docker_image)
        self._ready = True

    def _run_container(
        self,
        command: list[str],
        *,
        extra_mount: tuple[Path, str] | None = None,
    ) -> str:
        docker = shutil.which("docker")
        if docker is None:
            raise RuntimeError("Docker CLI is not installed.")
        if not self.workspace.is_dir():
            raise FileNotFoundError(f"Docker workspace does not exist: {self.workspace}")
        self._ensure_ready()
        cid_dir = Path(tempfile.mkdtemp(prefix="autodev-"))
        cidfile = cid_dir / "container.cid"
        mounts = [
            "--mount",
            f"type=bind,source={self.workspace.as_posix()},target=/workspace",
        ]
        if extra_mount is not None:
            host_path, container_path = extra_mount
            mounts.extend(
                [
                    "--mount",
                    f"type=bind,source={host_path.resolve().as_posix()},target={container_path},readonly",
                ]
            )
        args = [
            docker,
            "run",
            "--rm",
            "--cidfile",
            str(cidfile),
            "--network=none",
            "--memory=1g",
            "--cpus=1",
            "--pids-limit=64",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=64m",
            "--workdir=/workspace",
            "--env=PYTHONDONTWRITEBYTECODE=1",
            "--env=PYTHONPATH=/workspace",
            *mounts,
            self.config.docker_image,
            *command,
        ]
        process: subprocess.Popen[str] | None = None
        try:
            process = subprocess.Popen(
                args,
                cwd=self.workspace,
                env=_environment(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                shell=False,
            )
            try:
                stdout, stderr = process.communicate(
                    timeout=self.config.command_timeout_s
                )
            except subprocess.TimeoutExpired:
                container_id = (
                    cidfile.read_text(encoding="utf-8").strip()
                    if cidfile.exists()
                    else ""
                )
                if container_id:
                    subprocess.run(
                        [docker, "kill", container_id],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        shell=False,
                    )
                process.kill()
                stdout, stderr = process.communicate()
                body = (stdout + stderr).strip()
                return self._cap_output(
                    body + f"\n[timeout after {self.config.command_timeout_s}s]"
                )
            body = (stdout + stderr).strip()
            return self._cap_output(body + f"\n[exit code: {process.returncode}]")
        except (OSError, subprocess.SubprocessError) as exc:
            return f"docker execution error: {exc}"
        finally:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait()
            shutil.rmtree(cid_dir)

    def _cap_output(self, output: str) -> str:
        status_match = re.search(r"\n\[(?:exit code: -?\d+|timeout after \d+s)\]$", output)
        if status_match:
            status = output[status_match.start():]
            body = output[:status_match.start()]
            cap = max(0, self.config.output_cap_chars - len(status))
            return body[-cap:] + status if cap else status
        return output[-self.config.output_cap_chars:] or "(no output)"

    def run(self, command: str) -> str:
        try:
            pipeline = self._policy._parse(command)
            if len(pipeline) != 1:
                raise CommandPolicyError(
                    "Docker mode does not support pipelines; run one command per action."
                )
            return self._run_container(pipeline[0])
        except CommandPolicyError as exc:
            return f"blocked command: {exc}"

    def run_hidden_tests(self, hidden_tests: Path) -> str:
        if not hidden_tests.is_dir():
            return f"hidden test directory not found: {hidden_tests}"
        return self._run_container(
            ["python", "-m", "pytest", "-v", "--disable-warnings", "/hidden"],
            extra_mount=(hidden_tests, "/hidden"),
        )


def create_sandbox(workspace: Path, config: SandboxConfig) -> SandboxRunner:
    if config.mode == "docker":
        return DockerSandbox(workspace, config)
    if config.mode == "restricted":
        return RestrictedSandbox(workspace, config)
    raise ValueError(f"Unsupported sandbox mode: {config.mode}")
