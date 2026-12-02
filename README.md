# l2-meta-harness

[![CI](https://github.com/skupriienko/l2-meta-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/l2-meta-harness/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Agent rulebooks silently bloat past context budgets, skills exceed 24 KB, and hook scripts get silently truncated at 8,000 characters. `l2-meta-harness` audits rules, skills, and hooks in a single pass—with an optional pure-safe Rust streaming UTF-8 counter—and exits non-zero on drift.

---

## Installation

```bash
pip install -e .
```

Optional Rust acceleration (`l2-meta-harness-rs` binary):

```bash
cargo build --release --manifest-path rust/Cargo.toml
```

---

## Quickstart

```python
from l2_meta_harness import EvalResult, MetaHarness

result: EvalResult = MetaHarness("./.ai").eval()
print(result.status, result.rules_tokens_approx, result.oversized_hooks_count)
```

CLI:

```bash
meta-harness ./.ai --json
```

---

## CLI & API Reference

| Interface | Signature / Command | Purpose |
| :--- | :--- | :--- |
| `MetaHarness(root_dir)` | `.eval() -> EvalResult` | Single-pass audit of skills, rules, and hooks |
| `MetaHarness.evaluate` | `() -> dict[str, Any]` | JSON-serializable audit dictionary |
| `MAX_SKILL_BYTES` | `24_576` | Maximum `SKILL.md` byte size |
| `MAX_RULES_TOKENS` | `20_000` | Maximum approximate rule token budget (`chars // 4`) |
| `MAX_HOOK_CHARS` | `8_000` | Maximum hook file UTF-8 character count |
| `meta-harness` | `[PATH] [--json]` | CLI drift gate (exits 1 on `DRIFT`) |

---

## When NOT to Use

- **Exact model-specific BPE tokenization:** `l2-meta-harness` uses the deterministic `chars // 4` heuristic for fast budget gating; use `tiktoken` if exact token counts are required.
- **Semantic contradiction detection:** It enforces structural size and budget ceilings, not whether two rule files give conflicting instructions.

---

## Documentation & Examples

- [Architecture & Rationale](docs/ARCHITECTURE_AND_RATIONALE.md)
- [Usage & Examples](docs/USAGE_AND_EXAMPLES.md)
- [Runnable Examples](examples/README.md)

## License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
