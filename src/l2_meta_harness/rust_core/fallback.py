"""1:1 pure-Python fallback for l2_meta_harness.rust_core."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from l2_meta_harness.eval import MetaHarness


def evaluate_directory_py(root_dir: Path | str) -> dict[str, Any]:
    """Pure-Python single-pass directory evaluator matching l2-meta-harness-rs."""
    res = MetaHarness(root_dir).eval()
    return {
        "ok": True,
        "status": res.status,
        "rules_tokens_approx": res.rules_tokens_approx,
        "oversized_skills_count": res.oversized_skills_count,
        "oversized_hooks_count": res.oversized_hooks_count,
        "findings": res.findings,
    }
