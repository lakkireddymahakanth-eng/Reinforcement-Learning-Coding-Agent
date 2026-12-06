import shutil
import subprocess
from pathlib import Path

import pytest

from autodev.config import SandboxConfig
from autodev.sandbox import DockerSandbox


def _docker_ready() -> bool:
    if shutil.which("docker") is None:
        return False
    result = subprocess.run(
        ["docker", "info", "--format", "{{.ServerVersion}}"],
        capture_output=True,
        text=True,
        timeout=10,
        shell=False,
    )
    if result.returncode:
        return False
    image = subprocess.run(
        ["docker", "image", "inspect", "autodev-sandbox:latest"],
        capture_output=True,
        text=True,
        timeout=10,
        shell=False,
    )
    return image.returncode == 0


def test_missing_docker_cli_is_reported(tmp_path: Path, monkeypatch):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    monkeypatch.setattr(shutil, "which", lambda _: None)
    sandbox = DockerSandbox(workspace, SandboxConfig(mode="docker"))
    with pytest.raises(RuntimeError, match="Docker CLI is not installed"):
        sandbox.run("python -m pytest -q")


@pytest.mark.skipif(not _docker_ready(), reason="Docker daemon/image unavailable")
def test_docker_contains_network_filesystem_and_process_attacks(tmp_path: Path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    outside = tmp_path / "outside.txt"
    source = """
import socket
import subprocess
import sys
from pathlib import Path
import pytest

def test_network_is_disabled():
    with pytest.raises(OSError):
        socket.create_connection(("1.1.1.1", 80), timeout=1)

def test_host_path_is_not_writable():
    with pytest.raises(OSError):
        Path("/host-autodev-escape.txt").write_text("escape")

def test_process_limit():
    children = []
    try:
        for _ in range(100):
            try:
                children.append(subprocess.Popen(
                    [sys.executable, "-c", "import time; time.sleep(10)"]
                ))
            except OSError:
                break
        assert len(children) < 100
    finally:
        for child in children:
            child.terminate()
        for child in children:
            child.wait(timeout=3)
"""
    (workspace / "test_containment.py").write_text(source, encoding="utf-8")
    sandbox = DockerSandbox(workspace, SandboxConfig(mode="docker"))
    output = sandbox.run("python -m pytest -q test_containment.py")
    assert "[exit code: 0]" in output, output
    assert not outside.exists()
