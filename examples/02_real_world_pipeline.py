"""Real-world drift audit catching oversized hooks and skills."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from l2_meta_harness import MetaHarness


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "hooks").mkdir()
        (root / "hooks" / "pre_tool.py").write_text("x" * 8050, encoding="utf-8")
        (root / "rules").mkdir()
        (root / "rules" / "nested").mkdir()
        (root / "rules" / "nested" / "SKILL.md").write_text("# Skill\n" * 5, encoding="utf-8")

        res = MetaHarness(root).evaluate()
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
