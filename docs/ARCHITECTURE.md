# `metaharness` Architecture (`v1.1.1`)

`metaharness` is a single-pass static budget and drift auditor for AI coding-agent harnesses (`.ai/` directories containing rules, `SKILL.md` bundles, and hook scripts). It pairs a clean Python API (`MetaHarness`, `EvalResult`) and CLI (`meta-harness`) with an optional Pure Safe Rust streaming UTF-8 counter (`metaharness-rs`) to catch silent truncation and context bloat before they break live agent sessions.

## 1. Single-Pass Audit Pipeline

```text
  Target Harness Directory (e.g., ./.ai/)
        |
        v  1. Single-Pass Filesystem Walk
  +-------------------------------------------------------------------+
  |  rules/*.md        --> UTF-8 chars // 4  <= MAX_RULES_TOKENS      |
  |                        (20,000 approx tokens)                     |
  |  skills/*/SKILL.md --> byte size         <= MAX_SKILL_BYTES       |
  |                        (24,576 bytes / 24 KB)                     |
  |  hooks/*           --> UTF-8 char count  <= MAX_HOOK_CHARS        |
  |                        (8,000 characters)                         |
  +-------------------------------------------------------------------+
        |
        v  2. Counter Backend (Pure Python fallback OR metaharness-rs)
  EvalResult(status, rules_tokens_approx, oversized_hooks_count, ...)
        |
        v  3. Decision Gate (CLI exit 0 on OK | exit 1 on DRIFT)
  meta-harness ./.ai --json   |   MetaHarness("./.ai").eval()
```

## 2. Core Components & Real API Surface

| Surface | Symbol / Constant | Value / Signature | Purpose |
| :--- | :--- | :--- | :--- |
| **Auditor Class** | `metaharness.MetaHarness` | `MetaHarness(root_dir).eval() -> EvalResult` | Single-pass scan of rules, skills, and hooks |
| **Dict Export** | `MetaHarness.evaluate` | `() -> dict[str, Any]` | JSON-serializable audit dictionary |
| **Result Model** | `metaharness.EvalResult` | `status`, `rules_tokens_approx`, `oversized_hooks_count` | Structured audit verdict |
| **Skill Budget** | `MAX_SKILL_BYTES` | `24_576` (24 KB) | Hard upper bound on each `SKILL.md` file |
| **Rules Budget** | `MAX_RULES_TOKENS` | `20_000` (`chars // 4`) | Approximate token budget for active rules |
| **Hook Budget** | `MAX_HOOK_CHARS` | `8_000` UTF-8 chars | Hard ceiling preventing silent CLI truncation |
| **CLI Binary** | `meta-harness` | `meta-harness [PATH] [--json]` | CI drift gate (exits `1` on `DRIFT`) |
| **Rust Worker** | `metaharness-rs` | `rust/Cargo.toml` (`#![forbid(unsafe_code)]`) | Streaming UTF-8 character counter |

## 3. Why Three Separate Budgets Matter

1. **`MAX_RULES_TOKENS = 20_000`:** Active rulebooks are loaded on nearly every turn; unchecked growth quietly crowds out working code, test output, and tool schemas inside the context window.
2. **`MAX_SKILL_BYTES = 24_576`:** Oversized `SKILL.md` files degrade progressive-disclosure routing and dilute step-by-step instructions. Large reference material belongs in linked `references/` files.
3. **`MAX_HOOK_CHARS = 8_000`:** Many coding-agent CLI harnesses silently truncate hook stdout above ~8,000 characters, dropping trailing JSON decisions or security warnings without raising an error.

## 4. Dual-Backend UTF-8 Counting

UTF-8 character count differs from raw byte length whenever rules, comments, or multilingual docs contain non-ASCII characters (em-dashes, box-drawing characters, Cyrillic, CJK). `metaharness-rs` streams files safely in pure Rust (`#![forbid(unsafe_code)]`) to count exact Unicode scalar values without loading massive files into Python memory. When the binary is absent, Python computes the exact same character and byte counts with zero third-party dependencies.

## 5. AIAG-VDA FMEA Controls

| Failure Mode | Potential Effect | Severity | Detection / Control | Mitigation |
| :--- | :--- | :-: | :--- | :--- |
| Rulebook exceeds `20,000` approx tokens | Context starvation / lost instructions | High | `MAX_RULES_TOKENS` check (`chars // 4`) | Return `DRIFT` & exit `1` |
| `SKILL.md` exceeds `24,576` bytes | Diluted instructions / slow loading | Medium | `MAX_SKILL_BYTES` check | Move detail into `references/` |
| Hook script/output exceeds `8,000` chars | Silent truncation by agent harness | Critical | `MAX_HOOK_CHARS` UTF-8 char check | Flag `oversized_hooks_count > 0` |
| Non-ASCII byte vs char confusion | False negative/positive on hook size | Medium | Streaming UTF-8 scalar count | Parity between Python & `metaharness-rs` |
| Missing Rust binary in CI | Aborted audit | Low | Automatic Python stdlib fallback | Zero-dependency execution |
| Invalid UTF-8 bytes in rule/hook | Crash during scan | Medium | Explicit error handling / strict decode | Report offending path clearly |
| Non-deterministic CI gating | Flaky PR checks | Medium | Pure local filesystem audit | Zero network or LLM calls |
| Silent pass on drift | Broken production harness | High | Non-zero exit code (`1`) on `DRIFT` | Enforce `meta-harness` in CI |

## 6. Design Trade-Offs

- **Why `chars // 4` instead of loading a BPE tokenizer?** Tokenizers add tens of megabytes of dependencies and model-specific drift (OpenAI vs Anthropic vs Gemini). `chars // 4` provides a fast, zero-dependency, vendor-neutral budget heuristic.
- **Why single-pass static auditing?** Running `meta-harness` in CI takes milliseconds and requires no API keys, Docker containers, or LLM calls—complementing heavyweight eval suites like `Inspect AI` and `DeepEval`.
- **Why optional Rust?** Streaming UTF-8 counting in `metaharness-rs` keeps large multi-hundred-skill repositories fast while keeping Python-only installs frictionless.

## 7. Operational & CI Integration Checklist

- Run `meta-harness ./.ai --json` in pre-commit hooks and GitHub Actions pull-request gates.
- Fail the build whenever `result.status == "DRIFT"` (exit code `1`).
- Keep `rules/*.md` focused on invariant constraints; move prose manuals to `docs/`.
- Keep `SKILL.md` under `24,576` bytes using progressive-disclosure subdirectories.
- Ensure hook scripts emit compact JSON well under `8,000` UTF-8 characters.
- Verify `metaharness-rs` builds cleanly with `cargo build --release --manifest-path rust/Cargo.toml` when using Rust acceleration.
- Keep `evaluate()` JSON schema stable for downstream dashboard and observability tools.
- Never embed credentials or machine-specific paths inside audited harness directories.

## 8. Packaging & Layout

- `pyproject.toml`: Python `>= 3.10` package configuration and `meta-harness` CLI entrypoint.
- `rust/Cargo.toml`: Optional `#![forbid(unsafe_code)]` Rust crate building `metaharness-rs`.
- `src/metaharness/`: `MetaHarness`, `EvalResult`, budget constants, and CLI runner.
- `tests/`: Automated unit and integration tests covering budget boundaries and UTF-8 edge cases.

## 9. Related Documentation

- [README.md](../README.md) — Quickstart, budget constants, and CLI/API reference.
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Comparison vs `Inspect AI`, `Promptfoo`, `DeepEval`, `SWE-bench`, and *Meta-Harness* (`arXiv:2603.28052`).

## 10. Extension Boundaries

- Do **not** expand `metaharness` into a live LLM-as-a-judge or container sandbox evaluator; use `Inspect AI`, `Promptfoo`, or `DeepEval` for behavioral scoring.
- Keep budget constants explicit and exported (`MAX_SKILL_BYTES`, `MAX_RULES_TOKENS`, `MAX_HOOK_CHARS`) so downstream tools can import them directly.
- Preserve strict zero-network, zero-telemetry offline execution across all subcommands.
- Maintain exact parity between the pure-Python counter and `metaharness-rs` on multi-byte UTF-8 fixtures.
- Add regression fixtures under `tests/` whenever introducing new file-type checks or exit-code semantics.
- Document any future budget threshold changes clearly in release notes before bumping major versions.
- Ensure `--json` output remains strictly valid UTF-8 JSON with no ANSI escape sequences.
- Support auditing arbitrary relative or absolute target directories via `[PATH]`.
- Keep startup time minimal so `meta-harness` remains viable inside synchronous git hooks.
- Re-verify all CLI flags against `README.md` before every release tag.
- Treat `DRIFT` verdicts as fail-closed CI blockers rather than ignorable warnings.
- Never mutate files inside the audited directory; `metaharness` is strictly read-only.

## Additional Audit Invariants

- Single-pass walk skips binary artifacts outside audited rule, skill, and hook folders.
- Streaming UTF-8 counting avoids peak RAM spikes on large documentation trees.
- Exit code `0` signals clean compliance; exit code `1` signals budget drift.
- JSON output includes exact measured counts so CI comments can display precise deltas.
- Zero external runtime dependencies in `pyproject.toml`.
- Compatible with Python `3.10+` across Linux, WSL2, and macOS.
- Deterministic results regardless of locale or filesystem ordering.
- Clean separation between static budget checks (`metaharness`) and live evals (`Inspect AI`).
