"""Mutation-readiness tests for l2_meta_harness."""

from __future__ import annotations

from pathlib import Path

import tomllib


def test_mutmut_configuration_present() -> None:
    root = Path(__file__).resolve().parents[2]
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    mut = data["tool"]["mutmut"]
    assert mut["paths_to_mutate"] == ["src/l2_meta_harness/"]
    assert mut["tests_dir"] == ["tests/"]
