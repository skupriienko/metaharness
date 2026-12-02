"""Unit tests for l2_meta_harness bug fixes and core ceilings."""

from __future__ import annotations

from pathlib import Path

from l2_meta_harness import (
    MAX_HOOK_CHARS,
    MAX_SKILL_BYTES,
    EvalResult,
    MetaHarness,
    OversizedHook,
    OversizedSkill,
    __version__,
)


def test_exports_and_version() -> None:
    assert __version__ == "1.1.0"
    assert MAX_HOOK_CHARS == 8_000
    assert MAX_SKILL_BYTES == 24_576
    hook = OversizedHook(path="hooks/pre.py", char_count=8001)
    assert hook.to_dict()["limit_chars"] == 8_000
    skill = OversizedSkill(path="s/SKILL.md", size_bytes=25000)
    assert skill.to_dict()["limit_bytes"] == 24_576


def test_skill_under_rules_not_double_counted(tmp_path: Path) -> None:
    nested = tmp_path / "rules" / "my_skill"
    nested.mkdir(parents=True)
    (nested / "SKILL.md").write_text("A" * 400, encoding="utf-8")
    (tmp_path / "rules" / "core.md").write_text("B" * 40, encoding="utf-8")

    res: EvalResult = MetaHarness(tmp_path).eval()
    assert res.status == "PASS"
    assert res.rules_tokens_approx == 10


def test_hook_8000_char_ceiling_enforced(tmp_path: Path) -> None:
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / "ok.py").write_text("x" * 8000, encoding="utf-8")
    (hooks / "too_long.py").write_text("y" * 8001, encoding="utf-8")

    res = MetaHarness(tmp_path).eval()
    assert res.status == "DRIFT"
    assert res.oversized_hooks_count == 1
    assert res.oversized_hooks[0].path == "hooks/too_long.py"
    assert res.oversized_hooks[0].char_count == 8001


def test_missing_directory_returns_pass(tmp_path: Path) -> None:
    res = MetaHarness(tmp_path / "missing").eval()
    assert res.status == "PASS"
    assert res.rules_tokens_approx == 0
