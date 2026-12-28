# metaharness — Architecture

`metaharness` performs a single-pass streaming audit of agent `skills/`, `rules/`, and `hooks/` directories to enforce budget ceilings (`MAX_SKILL_BYTES = 24_576`, `MAX_RULES_TOKENS = 20_000`, `MAX_HOOK_CHARS = 8_000`) and exits non-zero on drift.

## System Topology

```text
.ai/ (skills/, rules/, hooks/)
  -> Single-Pass Streaming Walker:
       - Rust (metaharness-rs --worker): #![forbid(unsafe_code)],
         streaming UTF-8 byte/char counter over stdio
       - Python fallback: identical counting when binary absent
  -> Budget Evaluator (chars // 4 token approx)
  -> EvalResult / evaluate() JSON
  -> CLI (`meta-harness [PATH] [--json]`, exit 1 on DRIFT)
```

## Key Design Decisions

1. **Deterministic Heuristic Gating:** Uses `chars // 4` for fast, zero-dependency rule token budgeting without downloading external tokenizer vocabularies.
2. **Bounded-Memory Streaming:** Counts UTF-8 bytes and characters in a single pass across `skills/`, `rules/`, and `hooks/`.
3. **Pure-Safe Rust Worker:** `metaharness-rs` (`#![forbid(unsafe_code)]`) provides fast directory traversal with an automatic pure-Python fallback.

## Failure Modes & Mitigations (FMEA)

| Failure Mode | Impact | Mitigation |
| :--- | :--- | :--- |
| Silent rulebook bloat | Context window exhaustion | `MAX_RULES_TOKENS = 20_000` gate, exits 1 on `DRIFT` |
| Oversized `SKILL.md` | Agent loader truncation | `MAX_SKILL_BYTES = 24_576` check |
| Hook script > 8,000 chars | Silent platform stdout drop | `MAX_HOOK_CHARS = 8_000` check |
| Rust worker unavailable | Runtime error | Automatic pure-Python fallback |

See also: [spec.md](spec.md), [ARCHITECTURE_AND_RATIONALE.md](ARCHITECTURE_AND_RATIONALE.md), and [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md).

## System Topology & Dual-Plane Pipeline

```text
+-----------------------+     +----------------------------+     +-----------------------+
|  Input Payload / CLI  | --> |  Validation & Parsing      | --> |  Structured Receipt   |
|  Files / stdin / MCP  |     |  Deterministic Gate Rules  |     |  JSON / SARIF / Exit  |
+-----------------------+     +----------------------------+     +-----------------------+
                                           |
  -> Rust Worker (`rust/`, `#![forbid(unsafe_code)]`) / 1:1 Python Fallback
                                           v
                              +----------------------------+
                              |  Evidence & Audit Output   |
                              |  Zero Implicit Side-Effect |
                              +----------------------------+
```

## Module Layout

- `docs/` — Repository module directory.
- `examples/` — Repository module directory.
- `rust/` — Repository module directory.
- `scripts/` — Repository module directory.
- `src/` — Repository module directory.
- `tests/` — Repository module directory.

## Execution Flow & Invariants

1. **Deterministic Input Normalization:** Every input payload is normalized prior to evaluation so repeated runs produce identical digests and exit codes.
2. **Local-First Execution Boundary:** Core checks run offline in CI/CD without mandatory external cloud API calls or hidden network egress.
3. **Explicit Exit-Code Contract:** Exit `0` indicates conformance; non-zero exits signal actionable rule violations or malformed input.
4. **Read-Only Audit Default:** Inspection and validation commands never mutate source artifacts in place unless an explicit write flag is passed.
5. **Bounded Output Budget:** Machine-facing CLI/MCP payloads respect deterministic character ceilings suitable for agent hook consumption.
6. **Zero Implicit Secrets:** Reports redact or omit sensitive credential material from diagnostic output.
7. **Schema & Spec Alignment:** Behavioral rules mirror `docs/spec.md` (where present) and `README.md` CLI/API contracts.
8. **Fallback Parity:** Optional accelerated backends maintain exact behavioral parity with the pure-Python path.

## AIAG-VDA FMEA Failure Mode Matrix

| Failure Mode | Potential Effect | Severity | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Malformed input payload | Crash or ambiguous exit code | High | Medium | High | Strict schema/type validation before rule evaluation |
| Rule drift between docs and code | False pass or false fail in CI | High | Low | Medium | Automated test suite + `docs/spec.md` alignment |
| Silent truncation of diagnostic output | Hidden critical violation | High | Low | High | Deterministic bounded summaries with explicit counts |
| Non-deterministic ordering of findings | Flaky diffs in PR checks | Medium | Low | High | Stable sorted output keys and deterministic hashing |
| Missing optional accelerator binary | Broken local/CI invocation | Medium | Medium | High | Automatic pure-Python fallback path |
| Misuse outside domain scope | Over-trusting static checks | Medium | Medium | Medium | Explicit `When NOT to Use` section in `README.md` |
| Unbounded input size / DoS | Excessive CPU or RAM usage | High | Low | Medium | Streaming or bounded size guards on input files |
| Stale rule catalog / standard edition | Regulatory or policy mismatch | High | Medium | Medium | Versioned catalog metadata & `CHANGELOG.md` tracking |

## Performance & Operational Notes

- **Cold Start:** Designed for fast single-invocation CLI execution inside pre-commit hooks and CI runners.
- **Memory Profile:** Bounded memory footprint proportional to the active input artifact size.
- **Concurrency:** Stateless per-invocation checks can run safely in parallel across disjoint files or repositories.
- **Observability:** Structured JSON / SARIF outputs integrate cleanly with GitHub Code Scanning and automated release gates.

## Verification Gates

Run the repository's native test and static-check toolchain before releasing:

```bash
# Example verification sequence (adapt to repo extras)
pytest -q
ruff check .
```

- Confirm `README.md`, `docs/ARCHITECTURE.md`, and `docs/COMPETITIVE_RESEARCH.md` agree on CLI flags and scope.
- Confirm no secrets, private tokens, or unredacted customer payloads exist in fixtures or examples.
- Track `metaharness` (oss track) license compliance per `LICENSE` and any commercial companion terms.
