"""metaharness: Level-2 Recursive Meta-Harness & Drift Evaluator."""

from metaharness.eval import (
    MAX_HOOK_CHARS,
    MAX_RULE_FILE_BYTES,
    MAX_RULES_TOKENS,
    MAX_SKILL_BYTES,
    EvalResult,
    MetaHarness,
    OversizedHook,
    OversizedSkill,
)

__version__ = "1.1.2"

__all__ = [
    "MAX_HOOK_CHARS",
    "MAX_RULES_TOKENS",
    "MAX_RULE_FILE_BYTES",
    "MAX_SKILL_BYTES",
    "EvalResult",
    "MetaHarness",
    "OversizedHook",
    "OversizedSkill",
    "__version__",
]
