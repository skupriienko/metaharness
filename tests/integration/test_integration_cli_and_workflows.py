"""Integration tests for meta-harness CLI and Rust worker."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from l2_meta_harness.rust_core import evaluate_directory, is_rust_available


def test_cli_pass_and_drift(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("# Agents\nKeep it concise.\n", encoding="utf-8")
    proc_ok = subprocess.run(
        [sys.executable, "-m", "l2_meta_harness.cli", str(tmp_path), "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc_ok.stdout)
    assert data["status"] == "PASS"

    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / "big_hook.sh").write_text("z" * 8005, encoding="utf-8")
    proc_drift = subprocess.run(
        [sys.executable, "-m", "l2_meta_harness.cli", str(tmp_path), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_drift.returncode == 1
    drift_data = json.loads(proc_drift.stdout)
    assert drift_data["status"] == "DRIFT"
    assert drift_data["oversized_hooks_count"] == 1


def test_rust_worker_integration(tmp_path: Path) -> None:
    rules = tmp_path / "rules"
    rules.mkdir()
    (rules / "r.md").write_text("hello world\n" * 10, encoding="utf-8")
    res = evaluate_directory(tmp_path, use_rust=is_rust_available())
    assert res["ok"] is True
    assert res["status"] == "PASS"
