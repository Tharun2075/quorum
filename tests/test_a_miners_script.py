"""start_local_miners.sh: hub-resolvable M1 id and a doctor-ready API key in the export line."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run_script(tmp_path: Path, mode: str, *, llama: bool = True) -> tuple[str, Path]:
    (tmp_path / "scripts").mkdir()
    shutil.copy(ROOT / "scripts" / "start_local_miners.sh", tmp_path / "scripts" / "start_local_miners.sh")
    stub_bin = tmp_path / "bin"
    stub_bin.mkdir()
    log = tmp_path / "calls.log"
    for name in ("mlx_lm.server", "ollama", "python3") + (("llama-server",) if llama else ()):
        stub = stub_bin / name
        stub.write_text(f'#!/bin/sh\necho "{name} $*" >> "{log}"\n', encoding="utf-8")
        stub.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith("QUORUM_")}
    env["PATH"] = f"{stub_bin}:{env.get('PATH', '/usr/bin:/bin')}" if llama else f"{stub_bin}:/usr/bin:/bin"
    out = subprocess.run(
        ["bash", str(tmp_path / "scripts" / "start_local_miners.sh"), mode],
        env=env, capture_output=True, text=True, check=True, timeout=30,
    )
    return out.stdout, log


def test_a_mlx_m1_default_is_hub_model_id(tmp_path: Path) -> None:
    stdout, log = _run_script(tmp_path, "mlx")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and not (log.exists() and log.read_text(encoding="utf-8").count("\n") >= 3):
        time.sleep(0.05)  # the script launches the servers in the background
    m1_line = next(line for line in log.read_text(encoding="utf-8").splitlines() if "--port 8082" in line)
    # A bare local folder name only resolves inside /Users/Shared/models; a hub id resolves anywhere.
    assert "--model mlx-community/Qwen2.5-VL-7B-Instruct-8bit " in m1_line
    assert "mlx-community/Qwen2.5-VL-7B-Instruct-8bit|m1" in (tmp_path / ".env").read_text(encoding="utf-8")
    # The coordinator agent runs on m3 (Qwen3), which returns native tool_calls for the handoff.
    assert "QUORUM_LOCAL_MODEL=mlx-community/Qwen3-8B-4bit " in stdout
    assert "QUORUM_TOOL_CALL_STRATEGY=native" in stdout


def test_a_export_line_sets_doctor_api_key(tmp_path: Path) -> None:
    for mode in ("mlx", "ollama"):
        sub = tmp_path / mode
        sub.mkdir()
        stdout, _ = _run_script(sub, mode)
        assert "export QUORUM_LOCAL_API_KEY=local-mlx " in stdout
        assert 'QUORUM_LOCAL_API_KEY="local-mlx"' in (sub / ".env").read_text(encoding="utf-8")


def test_a_m3_server_has_thinking_off(tmp_path: Path) -> None:
    _stdout, log = _run_script(tmp_path, "mlx")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and not (log.exists() and log.read_text(encoding="utf-8").count("\n") >= 3):
        time.sleep(0.05)
    lines = log.read_text(encoding="utf-8").splitlines()
    m3_line = next(line for line in lines if "--port 8092" in line)
    # The closure judge's structured call carries no think switch; only the server default can turn it off.
    assert '--chat-template-args {"enable_thinking":false}' in m3_line
    assert all("enable_thinking" not in line for line in lines if "--port 8092" not in line)


def _wait_lines(log: Path, n: int) -> list[str]:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and not (log.exists() and log.read_text(encoding="utf-8").count("\n") >= n):
        time.sleep(0.05)
    return log.read_text(encoding="utf-8").splitlines()


def test_a_mlx_routes_closure_judge_to_json_grammar_server(tmp_path: Path) -> None:
    stdout, log = _run_script(tmp_path, "mlx")
    lines = _wait_lines(log, 5)
    judge = next(line for line in lines if line.startswith("llama-server "))
    router = next(line for line in lines if line.startswith("python3 "))
    assert "-hf unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF:Q4_K_M " in judge
    assert "--alias quorum-judge" in judge and "--port 8093" in judge
    assert "-m quorum.judge_router --port 8094 --agent-upstream http://127.0.0.1:8092/v1" in router
    # Agent calls go through the router; only the forced ClosureJudgment call reaches llama-server.
    assert "QUORUM_LOCAL_BASE_URL=http://127.0.0.1:8094/v1 " in stdout
    assert "OPENMINION_BRAIN_REFLECT_MODEL=quorum-judge" in stdout
    assert 'OPENMINION_BRAIN_REFLECT_MODEL="quorum-judge"' in (tmp_path / ".env").read_text(encoding="utf-8")


def test_a_without_llama_server_judge_stays_on_m3(tmp_path: Path) -> None:
    stdout, log = _run_script(tmp_path, "mlx", llama=False)
    lines = _wait_lines(log, 3)
    assert not any(line.startswith(("llama-server ", "python3 ")) for line in lines)
    assert "QUORUM_LOCAL_BASE_URL=http://127.0.0.1:8092/v1 " in stdout
    assert "OPENMINION_BRAIN_REFLECT_MODEL=''" in stdout
