from __future__ import annotations

import fnmatch
import re
from pathlib import Path

from autodev.protocol import Action
from autodev.sandbox import SandboxRunner

MAX_FILE_BYTES = 200 * 1024
EXCLUDED = {".git", ".autodev", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


class ToolExecutor:
    def __init__(self, workspace: Path, sandbox: SandboxRunner):
        self.workspace = workspace.resolve()
        self.sandbox = sandbox

    def _path(self, relative: str, *, write: bool = False) -> Path:
        path = (self.workspace / relative).resolve()
        if path != self.workspace and self.workspace not in path.parents:
            raise ValueError("path escapes workspace")
        rel = path.relative_to(self.workspace).as_posix()
        if write and any(
            fnmatch.fnmatch(rel, pattern)
            for pattern in self.sandbox.config.protected_globs
        ):
            raise ValueError(f"writes to protected path are blocked: {rel}")
        return path

    def execute(self, action: Action) -> str:
        try:
            values = action.values
            if action.name == "write_file":
                path = self._path(values["path"], write=True)
                content = values["content"]
                if len(content.encode("utf-8")) > MAX_FILE_BYTES:
                    return "error: files are limited to 200 KB."
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                return f"wrote {values['path']} ({len(content)} characters)"
            if action.name == "edit_file":
                path = self._path(values["path"], write=True)
                content = path.read_text(encoding="utf-8")
                old = values["old"]
                if content.count(old) != 1:
                    return "error: old text must occur exactly once."
                updated = content.replace(old, values["new"], 1)
                if len(updated.encode("utf-8")) > MAX_FILE_BYTES:
                    return "error: files are limited to 200 KB."
                path.write_text(updated, encoding="utf-8")
                return f"edited {values['path']}"
            if action.name == "read_file":
                path = self._path(values["path"])
                lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
                start = max(1, int(values.get("start", 1)))
                end = max(start, int(values.get("end", len(lines))))
                text = "".join(lines[start - 1:end])
                return text[:6000] + ("\n[truncated]" if len(text) > 6000 else "")
            if action.name == "list_files":
                files = sorted(
                    path.relative_to(self.workspace).as_posix()
                    for path in self.workspace.rglob("*")
                    if path.is_file() and not EXCLUDED.intersection(path.parts)
                )
                return "\n".join(files)[:6000] or "(empty)"
            if action.name == "search":
                pattern = re.compile(values["pattern"])
                root = self._path(values.get("path", "."))
                candidates = [root] if root.is_file() else (
                    path for path in root.rglob("*") if path.is_file()
                    and not EXCLUDED.intersection(path.parts)
                )
                hits: list[str] = []
                for path in candidates:
                    try:
                        source_lines = path.read_text(encoding="utf-8").splitlines()
                        for line_no, line in enumerate(source_lines, 1):
                            if pattern.search(line):
                                hits.append(
                                    f"{path.relative_to(self.workspace)}:{line_no}:{line[:300]}"
                                )
                                if len(hits) >= 50:
                                    return "\n".join(hits)
                    except (UnicodeDecodeError, OSError):
                        continue
                return "\n".join(hits) or "(no matches)"
            if action.name == "run":
                return self.sandbox.run(values["cmd"])
            return "finished"
        except (OSError, ValueError, KeyError, TypeError) as exc:
            return f"error: {exc}"
