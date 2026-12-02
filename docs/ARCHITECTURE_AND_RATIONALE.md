# Architecture & Rationale

## 1. Single-Pass Dispatch (Zero Double-Counting)

Previous versions ran separate `rglob("SKILL.md")` and `rglob("*.md")` passes, which double-counted any `SKILL.md` placed inside a `rules/` directory as both a skill and a rule file. `MetaHarness.eval()` now walks the tree in a single `os.walk` pass and dispatches each file to exactly one category:
1. `SKILL.md` -> checked against `MAX_SKILL_BYTES` (24,576 bytes).
2. Files under `hooks/` -> checked against `MAX_HOOK_CHARS` (8,000 UTF-8 characters).
3. `.md` files under `rules/` or named `AGENTS.md` / `GEMINI.md` -> bounded by `MAX_RULE_FILE_BYTES` (500 KB) and summed into `rules_tokens_approx`.

## 2. Pure Safe Rust Core (`l2-meta-harness-rs`)

`rust/src/lib.rs` enforces `#![forbid(unsafe_code)]` with zero external crates. It performs a single-pass `std::fs::read_dir` walk and streams UTF-8 codepoint counts over 8 KB buffers, communicating via `--worker` length-prefixed UTF-8 frames.
