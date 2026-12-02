"""Pure safe Rust core bridge with 1:1 pure-Python fallback."""

from l2_meta_harness.rust_core.fallback import evaluate_directory_py
from l2_meta_harness.rust_core.worker import (
    RustWorker,
    evaluate_directory,
    is_rust_available,
)

__all__ = [
    "RustWorker",
    "evaluate_directory",
    "evaluate_directory_py",
    "is_rust_available",
]
