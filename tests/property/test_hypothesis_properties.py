"""Property-based tests and Rust<->Python parity for metaharness."""

from __future__ import annotations

import tempfile
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule

from metaharness import MetaHarness
from metaharness.rust_core import (
    evaluate_directory,
    evaluate_directory_py,
    is_rust_available,
)


@given(
    rule_chars=st.integers(min_value=0, max_value=2000),
    hook_chars=st.integers(min_value=0, max_value=9000),
)
@settings(max_examples=10, deadline=None)
def test_rust_python_parity_eval(rule_chars: int, hook_chars: int) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "rules").mkdir()
        (root / "hooks").mkdir()
        (root / "rules" / "r.md").write_text("a" * rule_chars, encoding="utf-8")
        (root / "hooks" / "h.py").write_text("b" * hook_chars, encoding="utf-8")

        py_res = evaluate_directory_py(root)
        rs_res = evaluate_directory(root, use_rust=is_rust_available())
        assert py_res["status"] == rs_res["status"]
        assert py_res["rules_tokens_approx"] == rs_res["rules_tokens_approx"]
        assert py_res["oversized_hooks_count"] == rs_res["oversized_hooks_count"]


class HarnessStateMachine(RuleBasedStateMachine):
    """Stateful model verifying monotonic token growth as rule files are added."""

    def __init__(self) -> None:
        super().__init__()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "rules").mkdir()
        self.last_tokens = 0
        self._idx = 0

    @rule(size=st.integers(min_value=4, max_value=400))
    def add_rule(self, size: int) -> None:
        self._idx += 1
        (self.root / "rules" / f"r_{self._idx}.md").write_text("x" * size, encoding="utf-8")
        res = MetaHarness(self.root).eval()
        assert res.rules_tokens_approx >= self.last_tokens
        self.last_tokens = res.rules_tokens_approx

    def teardown(self) -> None:
        self._tmp.cleanup()


HarnessStateMachine.TestCase.settings = settings(
    max_examples=5, stateful_step_count=5, deadline=None
)
TestHarnessStateful = HarnessStateMachine.TestCase
