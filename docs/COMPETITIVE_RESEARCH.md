# Competitive Research: `metaharness` vs Agent Eval Harnesses & Optimizers (2025–2026)

## Executive Summary

`metaharness` (`v1.1.1`) is a zero-dependency, read-only **static budget and drift auditor** for AI coding-agent harnesses (`.ai/` directories). It verifies three concrete operational invariants in a single pass—`MAX_RULES_TOKENS = 20_000`, `MAX_SKILL_BYTES = 24_576`, and `MAX_HOOK_CHARS = 8_000`—using pure Python with an optional Pure Safe Rust streaming UTF-8 counter (`metaharness-rs`), exiting `1` on `DRIFT` inside CI/CD pipelines.

In 2025–2026, the broader "agent harness" ecosystem split into two heavyweight categories: **behavioral evaluation harnesses** (**`Inspect AI`**, **`Promptfoo`**, **`DeepEval`**, **`SWE-bench`**, **`Terminal-Bench`**) that run live agents inside sandboxes or call LLM-as-a-judge graders, and **automated meta-harness optimizers** (**`Meta-Harness` `arXiv:2603.28052`**, **`AEvo` `arXiv:2605.13821`**, **`Self-HPO`**, **`VERSE`**) that spend millions of tokens evolving harness code. `metaharness` fills the fast, zero-cost **pre-flight static hygiene layer** directly underneath both.

## Key Research Findings (2025–2026)

1. **Meta-harness optimization proves harness structure rivals model weights:** *Meta-Harness: End-to-End Optimization of Model Harnesses* (Lee et al., `arXiv:2603.28052`) searches directly over raw harness code using uncompressed execution traces, outperforming hand-tuned entries on `Terminal-Bench`—while costing tens of millions of tokens per optimization round — [arXiv:2603.28052](https://arxiv.org/abs/2603.28052).
2. **Evolutionary harness tuning requires regression guards:** *Harnessing Agentic Evolution (AEvo)* (`arXiv:2605.13821`) and *VERSE* highlight that long-horizon harness evolution causes silent drift and regressions unless edits are verified before promotion — [arXiv:2605.13821](https://arxiv.org/abs/2605.13821).
3. **`Inspect AI` anchors sandboxed agent experiments:** Built by the UK AI Security Institute, `Inspect AI` runs each evaluation sample in isolated Docker/Kubernetes/Modal containers, structurally closest to custom `SWE-bench` harnesses — [Inspect AI](https://inspect.aisi.org.uk/).
4. **`Promptfoo` leads YAML-driven CI regression and red-teaming:** Language-agnostic config-driven matrix testing with extensive adversarial red-teaming plugins for prompt injection and tool-safety checks — [Promptfoo](https://www.promptfoo.dev/).
5. **`DeepEval` brings LLM-as-a-judge metrics into `pytest`:** Built by Confident AI, `DeepEval` embeds multi-turn, tool-correctness, and task-completion assertions directly inside Python unit tests — [DeepEval](https://github.com/confident-ai/deepeval).
6. **Benchmarks like `SWE-bench` and `Terminal-Bench` measure end-to-end loops:** Unlike single-function checks, these benchmarks evaluate full edit-test-shell loops where context exhaustion or silently truncated hook outputs degrade pass rates severely — [SWE-bench](https://www.swebench.com/).

## Named Competitor Profiles

### `Inspect AI` (UK AI Security Institute)
A rigorous Python evaluation framework designed for running untrusted or autonomous coding agents inside isolated container/VM sandboxes (Docker, Kubernetes, Modal, Daytona). Strictly superior for behavioral benchmark experiments, but far too heavy to act as a millisecond static byte/token budget linter in pre-commit hooks.

### `Promptfoo` (`promptfoo/promptfoo`)
A YAML-first, language-agnostic LLM evaluation and red-teaming CLI. Excels at side-by-side prompt matrices, tool-call trace assertions, and automated security probing (injections, jailbreaks). Requires live model endpoints or test configs, whereas `metaharness` inspects `.ai/` files completely offline with zero API calls.

### `DeepEval` (`confident-ai/deepeval`)
A `pytest`-native LLM testing framework offering pre-built LLM-as-a-judge metrics for hallucination, tool correctness, and multi-turn task completion. Complements `metaharness`: run `metaharness` statically on harness artifacts, and run `DeepEval` on live agent responses.

### `Meta-Harness` (`arXiv:2603.28052`) & `AEvo` (`arXiv:2605.13821`)
Academic outer-loop systems that use frontier LLMs to read raw execution traces and rewrite harness source code iteratively. Operate at massive compute/token budgets rather than enforcing fast deterministic `MAX_RULES_TOKENS` / `MAX_SKILL_BYTES` / `MAX_HOOK_CHARS` guardrails.

### `SWE-bench` & `Terminal-Bench`
Standardized end-to-end coding and terminal benchmarks that score final patch/state correctness. They measure *outcomes* of an entire agent + model + harness stack, not static hygiene of rulebooks, `SKILL.md` files, and hook scripts.

## 10-Dimension Competitive Comparison Matrix

| Dimension | `metaharness` (`v1.1.1`) | `Inspect AI` | `Promptfoo` | `DeepEval` | `Meta-Harness` (arXiv) | `SWE-bench` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Primary Role** | Static `.ai/` budget & drift auditor | Sandboxed eval harness | Config eval & red-team | `pytest` LLM-as-a-judge | Outer-loop code optimizer | End-to-end benchmark |
| **2. Requires Live LLM API?** | **No (100% offline)** | Yes | Yes | Yes | Yes (high token cost) | Yes |
| **3. Rules Token Budget (`20k`)** | **Yes** (`MAX_RULES_TOKENS`) | No | No | No | No | No |
| **4. `SKILL.md` Byte Cap (`24 KB`)** | **Yes** (`MAX_SKILL_BYTES`) | No | No | No | No | No |
| **5. Hook UTF-8 Char Cap (`8k`)** | **Yes** (`MAX_HOOK_CHARS`) | No | No | No | No | No |
| **6. Optional Safe Rust Counter** | **Yes** (`metaharness-rs`) | No | No | No | No | No |
| **7. Behavioral Scoring / Judges** | No | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** |
| **8. Container / VM Sandboxing** | No | **Yes** (Docker/K8s) | Partial | No | Yes | **Yes** |
| **9. Automated Red-Teaming** | No | Custom evals | **Yes** (built-in) | Partial | No | No |
| **10. Typical Runtime Latency** | **Milliseconds** | Minutes–hours | Seconds–minutes | Seconds–minutes | Hours (multi-round) | Hours |

## When Competitors Are Strictly Superior

Choose a specialized evaluation tool instead of `metaharness` when you need live behavioral measurement:

- **Running autonomous coding agents inside isolated Docker/Kubernetes sandboxes:** Choose **`Inspect AI`**.
- **YAML-driven prompt matrix comparisons and automated red-teaming:** Choose **`Promptfoo`**.
- **Embedding LLM-as-a-judge tool-correctness assertions inside `pytest`:** Choose **`DeepEval`**.
- **Measuring end-to-end GitHub issue resolution or live terminal efficiency:** Run **`SWE-bench`** or **`Terminal-Bench`**.
- **Iteratively evolving harness source code from raw execution traces:** Study **`Meta-Harness`** (`arXiv:2603.28052`) and **`VERSE`**.

## Verified Primary Sources

1. *Meta-Harness: End-to-End Optimization of Model Harnesses* — `https://arxiv.org/abs/2603.28052`
2. *Harnessing Agentic Evolution (AEvo)* — `https://arxiv.org/abs/2605.13821`
3. `Inspect AI` (UK AI Security Institute) — `https://inspect.aisi.org.uk/`
4. `Promptfoo` — `https://www.promptfoo.dev/`
5. `DeepEval` (Confident AI) — `https://github.com/confident-ai/deepeval`
6. `SWE-bench` — `https://www.swebench.com/`

## Detailed Evaluation Rubric

| Axis | `metaharness` | `Inspect AI` | `Promptfoo` | `DeepEval` | `SWE-bench` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pre-Commit Hook Viability** | **Ideal (ms, $0)** | Too heavy | Moderate | Moderate | Infeasible |
| **Zero-Egress / Air-Gapped** | **Yes** | Depends on model | Depends on model | Depends on model | Depends on model |
| **UTF-8 Truncation Prevention** | **Native** | None | None | None | None |
| **CI JSON Gate Output** | `--json` + exit `1` | Log viewer + API | JSON/YAML/HTML | JUnit/`pytest` | Pass rate JSON |
| **Maintenance Burden** | **Minimal** | Medium | Low–Medium | Low–Medium | High |
| **Vendor Neutrality** | **100%** | High | High | High | High |

## Layered Verification Strategy

- **Layer 1 — Static Hygiene (`metaharness`):** Sub-second offline gate checking `rules/*.md`, `skills/*/SKILL.md`, and `hooks/*` budgets before commit.
- **Layer 2 — CI Matrix & Red-Teaming (`Promptfoo`):** Tests prompt variants and adversarial inputs on pull requests.
- **Layer 3 — Unit-Style Behavioral Tests (`DeepEval`):** Verifies tool correctness and task completion inside `pytest`.
- **Layer 4 — Sandboxed Benchmarks (`Inspect AI` / `SWE-bench`):** Runs full autonomous agent loops inside isolated containers prior to major releases.

## Migration & Adoption Notes

- Drop `meta-harness ./.ai --json` into any existing `.github/workflows/ci.yml` with zero secrets or API keys required.
- Build `metaharness-rs` optionally if auditing very large multi-repo skill libraries with heavy multi-byte UTF-8 documentation.
- Pair `DRIFT` failures directly with refactoring guidelines: split oversized `SKILL.md` files into `references/` and shorten hook stdout payloads.
- Track `rules_tokens_approx` over time in PR checks to catch gradual rule creep before it degrades model reasoning.

## Risk & Limitation Summary

- **Heuristic token count:** `chars // 4` is approximate; exact BPE token counts vary slightly across model families.
- **Static-only coverage:** `metaharness` cannot detect factually wrong instructions, insecure shell logic, or semantic tool misuse inside a small file.
- **Directory convention dependence:** Best results require standard `rules/`, `skills/*/SKILL.md`, and `hooks/` organization.

## Sign-Off Criteria

- Confirm `meta-harness ./.ai --json` exits `0` on compliant harnesses and `1` on `DRIFT`.
- Confirm zero API keys or network calls are required.
- Confirm exact UTF-8 character parity between Python and `metaharness-rs`.
- Confirm all cited URLs and arXiv papers remain valid on each release cycle.
- Re-run `pytest -q --repos metaharness` after any doc edit.
- Maintain strict read-only behavior with zero file mutations inside audited targets.

## Frequently Asked Questions

- **Does `metaharness` replace `Promptfoo` or `DeepEval`?** No. `metaharness` performs sub-second static budget and truncation audits on `.ai/` files without calling any LLM. `Promptfoo` and `DeepEval` evaluate live model outputs.
- **Why `8,000` characters for hooks?** Many coding-agent CLI harnesses silently truncate hook stdout above ~8,000 characters, which can drop trailing JSON decisions or security warnings.
- **Why `24,576` bytes for `SKILL.md`?** Large skill files dilute progressive disclosure; keeping `SKILL.md` under 24 KB pushes bulk reference material into lazy-loaded subdirectories.
- **Is `metaharness-rs` mandatory?** No. Pure Python provides identical UTF-8 character and byte counts when `metaharness-rs` is not built.

## Key Engineering Takeaways

- Static budget gates catch rule creep on every commit at zero API cost.
- Exact UTF-8 scalar counting prevents silent byte-vs-character truncation bugs.
- Separating static hygiene from sandboxed behavioral evaluation keeps CI fast and predictable.
- Read-only auditing guarantees `meta-harness` never corrupts target directories.
- Clear JSON schemas simplify integration with dashboards and pre-commit workflows.
- Explicit exit codes (`0` OK, `1` DRIFT) make CI enforcement unambiguous.
- Optional Rust acceleration scales cleanly to large multi-repo skill libraries.
- Keeping budgets as importable constants (`MAX_SKILL_BYTES`, `MAX_RULES_TOKENS`, `MAX_HOOK_CHARS`) eliminates duplicated magic numbers across tools.
- Documenting non-goals prevents scope drift toward heavyweight sandbox runners.
- Re-auditing budgets whenever adding new agent hosts protects against silent truncation regressions.
- Pairing `metaharness` with `Inspect AI` and `SWE-bench` covers both static hygiene and end-to-end execution quality.
- Preserving zero-dependency installs ensures frictionless adoption in constrained CI containers.
- Tracking `rules_tokens_approx` over time surfaces context-window inflation early.
- Maintaining parity tests between Python and `metaharness-rs` guarantees consistent verdicts across platforms.
