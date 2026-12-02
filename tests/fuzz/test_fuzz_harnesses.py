"""Fuzzing harnesses for l2_meta_harness (atheris-compatible + >=300 adversarial inputs)."""

from __future__ import annotations

import random
import tempfile
from pathlib import Path

from l2_meta_harness import MetaHarness

try:
    import atheris  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    atheris = None


def fuzz_one_input(data: bytes) -> None:
    if atheris is not None:
        fdp = atheris.FuzzedDataProvider(data)
        content = fdp.ConsumeUnicodeNoSurrogates(256)
    else:
        content = data.decode("utf-8", errors="ignore")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "rules").mkdir()
        (root / "hooks").mkdir()
        (root / "rules" / "fuzz.md").write_text(content, encoding="utf-8")
        (root / "hooks" / "fuzz.py").write_text(content, encoding="utf-8")
        res = MetaHarness(root).eval()
        assert res.status in {"PASS", "DRIFT"}


def test_adversarial_fuzz_corpus_320_inputs() -> None:
    rng = random.Random(42)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "rules").mkdir()
        (root / "hooks").mkdir()
        for _ in range(320):
            length = rng.randint(0, 128)
            payload = bytes(rng.randint(0, 255) for _ in range(length))
            text = payload.decode("utf-8", errors="ignore")
            (root / "rules" / "fuzz.md").write_text(text, encoding="utf-8")
            (root / "hooks" / "fuzz.py").write_text(text, encoding="utf-8")
            res = MetaHarness(root).eval()
            assert res.status in {"PASS", "DRIFT"}
