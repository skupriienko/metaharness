"""Quickstart example for l2_meta_harness."""

from __future__ import annotations

import tempfile
from pathlib import Path

from l2_meta_harness import MetaHarness


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "rules").mkdir()
        (root / "rules" / "core.md").write_text("# Core Invariants\nFollow TDD.\n", encoding="utf-8")
        res = MetaHarness(root).eval()
        print(f"Status: {res.status} | tokens~={res.rules_tokens_approx}")


if __name__ == "__main__":
    main()
