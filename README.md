# metaharness

[![Version](https://img.shields.io/badge/version-1.1.1-blue.svg)](https://github.com/skupriienko/metaharness/releases)
[![CI](https://github.com/skupriienko/metaharness/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/metaharness/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Audit agent rules, `SKILL.md` bundles, and hook scripts in a single pass with a Pure Safe Rust UTF-8 counter before silent truncation breaks your harness.**

## The Problem

Agent rulebooks silently bloat past context budgets, skills exceed 24 KB, and hook scripts get silently truncated at 8,000 characters. `metaharness` audits rules, skills, and hooks in a single pass—with an optional pure-safe Rust streaming UTF-8 counter—and exits non-zero on drift.

---

## Installation

```bash
pip install -e .
```

Optional Rust acceleration (`metaharness-rs` binary):

```bash
cargo build --release --manifest-path rust/Cargo.toml
```

---

## Quickstart

```python
from metaharness import EvalResult, MetaHarness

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

## Competitive Comparison Matrix

| Tool / Ecosystem | Skill Byte Cap (`24 KB`) | Rule Token Budget | Hook Char Cap (`8,000`) | Rust Core | Runtime Deps |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`metaharness`** | Yes | Yes (`chars // 4`) | Yes | Yes (`forbid(unsafe_code)`) | 0 (stdlib) |
| **Shell `wc -c` Scripts** | Manual | No | Manual | No | Coreutils |
| **`tiktoken` alone** | No | Exact BPE only | No | No | Rust/Python |

See [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full details and verified citations.

## When NOT to Use

- **Exact model-specific BPE tokenization:** `metaharness` uses the deterministic `chars // 4` heuristic for fast budget gating; use `tiktoken` if exact token counts are required.
- **Semantic contradiction detection:** It enforces structural size and budget ceilings, not whether two rule files give conflicting instructions.

---

## Technical Architecture & Specialist Reference

- **Single-Pass Streaming Audit:** Walks `skills/`, `rules/`, and `hooks/` directories in bounded memory, computing exact UTF-8 byte/char counts and `chars // 4` token estimates.
- **Pure-Safe Rust Worker:** `rust/Cargo.toml` (`#![forbid(unsafe_code)]`) builds `metaharness-rs` (`--worker` stdio mode) for fast directory traversal and UTF-8 counting, with a pure-Python fallback when the binary is absent.
- **Specifications:** See [docs/spec.md](docs/spec.md) and [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md).

## Documentation & Examples

- [Architecture](docs/ARCHITECTURE.md)
- [Architecture & Rationale](docs/ARCHITECTURE_AND_RATIONALE.md)
- [Competitive Research](docs/COMPETITIVE_RESEARCH.md)
- [Usage & Examples](docs/USAGE_AND_EXAMPLES.md)
- [Runnable Examples](examples/README.md)

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
