# metaharness Technical Specification

## 1. Scope & Guarantees
`metaharness` (`meta-harness` CLI, optional `metaharness-rs` Rust worker) performs a single-pass structural audit of AI agent instruction directories (`.ai/` or similar) for budget and size drift.

## 2. Thresholds & Public Interfaces
- `MAX_SKILL_BYTES = 24_576` — maximum allowed `SKILL.md` byte size.
- `MAX_RULES_TOKENS = 20_000` — maximum approximate rule token budget (`chars // 4`).
- `MAX_RULE_FILE_BYTES` — per-rule file ceiling.
- `MAX_HOOK_CHARS = 8_000` — maximum hook file UTF-8 character count.
- `MetaHarness(root_dir)`
  - `.eval() -> EvalResult` — returns typed `EvalResult` with `status` (`"OK"` or `"DRIFT"`), token/byte counts, and violation lists (`OversizedSkill`, `OversizedHook`).
  - `.evaluate() -> dict[str, Any]` — JSON-serializable audit dictionary.
- **CLI (`meta-harness`):** `meta-harness [PATH] [--json]` (exits `0` on `OK`, `1` on `DRIFT`).

## 3. Non-Goals
- Uses deterministic `chars // 4` token approximation rather than model-specific BPE tokenization.
- Audits structural size and budget ceilings, not semantic contradictions between rules.
