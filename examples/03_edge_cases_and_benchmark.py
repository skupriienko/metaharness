"""Edge cases and Rust/Python benchmark for l2_meta_harness."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path

from l2_meta_harness.rust_core import (
    evaluate_directory,
    evaluate_directory_py,
    is_rust_available,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "rules").mkdir()
        for i in range(100):
            (root / "rules" / f"r_{i}.md").write_text(f"# Rule {i}\n" * 20, encoding="utf-8")

        t0 = time.perf_counter()
        py_res = evaluate_directory_py(root)
        t_py = time.perf_counter() - t0

        t1 = time.perf_counter()
        rs_res = evaluate_directory(root, use_rust=is_rust_available())
        t_rs = time.perf_counter() - t1

        print(
            f"Rust available: {is_rust_available()} | "
            f"py_status={py_res['status']} ({t_py*1000:.2f}ms) | "
            f"rs_status={rs_res['status']} ({t_rs*1000:.2f}ms)"
        )


if __name__ == "__main__":
    main()
