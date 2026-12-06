from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, cast


class RunMemory:
    def __init__(self, run_dir: Path):
        self.run_dir = run_dir.resolve()
        self.run_dir.mkdir(parents=True, exist_ok=True)
        (self.run_dir / "transcripts").mkdir(exist_ok=True)
        self.state_path = self.run_dir / "state.json"
        self.log_path = self.run_dir / "log.jsonl"

    def read_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return {}
        state = json.loads(self.state_path.read_text(encoding="utf-8"))
        if not isinstance(state, dict) or any(
            not isinstance(key, str) for key in state
        ):
            raise ValueError(f"Run state must be a JSON object with string keys: {self.state_path}")
        return cast(dict[str, Any], state)

    def write_state(self, state: dict[str, Any]) -> None:
        fd, name = tempfile.mkstemp(prefix=".state-", suffix=".tmp", dir=self.run_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(state, stream, indent=2, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, self.state_path)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def append(self, record: dict[str, Any]) -> None:
        with self.log_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")

    def history(self) -> list[dict[str, Any]]:
        if not self.log_path.exists():
            return []
        with self.log_path.open(encoding="utf-8") as stream:
            return [json.loads(line) for line in stream if line.strip()]

    def transcript_path(self, round_number: int) -> Path:
        return self.run_dir / "transcripts" / f"round-{round_number:03}.jsonl"
