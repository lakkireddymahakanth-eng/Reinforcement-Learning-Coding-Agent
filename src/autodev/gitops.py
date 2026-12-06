from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


class GitOps:
    def __init__(self, repo: Path):
        self.repo = repo.resolve()

    def _run(self, *args: str, check: bool = True) -> str:
        result = subprocess.run(
            ["git", "-c", "user.name=autodev", "-c", "user.email=autodev@local", *args],
            cwd=self.repo, capture_output=True, text=True, timeout=30, shell=False,
        )
        if check and result.returncode:
            raise GitError((result.stderr or result.stdout).strip())
        return result.stdout.strip()

    def initialize(self) -> None:
        self.repo.mkdir(parents=True, exist_ok=True)
        if not (self.repo / ".git").exists():
            self._run("init", "-q")
        gitignore = self.repo / ".gitignore"
        defaults = ("__pycache__/\n.pytest_cache/\n*.pyc\n.coverage\n.autodev/\n")
        if not gitignore.exists():
            gitignore.write_text(defaults, encoding="utf-8")

    def status(self) -> str:
        return self._run("status", "--porcelain")

    def commit(self, message: str, *, allow_empty: bool = False) -> str:
        self._run("add", "-A")
        args = ["commit", "-m", message]
        if allow_empty:
            args.append("--allow-empty")
        self._run(*args)
        return self._run("rev-parse", "HEAD")

    def reset_clean(self) -> None:
        self._run("reset", "--hard", "HEAD")
        self._run("clean", "-fd")

    def diff(self) -> str:
        self._run("add", "-N", "--", ".")
        return self._run("diff", "HEAD", "--")

    def log(self, count: int = 20) -> str:
        return self._run("log", f"-{count}", "--oneline")
