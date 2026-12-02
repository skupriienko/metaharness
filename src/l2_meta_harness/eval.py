"""l2_meta_harness — Level-2 Recursive Meta-Harness Evaluator."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MAX_SKILL_BYTES = 24_576  # 24KB agent skills cap
MAX_RULES_TOKENS = 20_000
MAX_RULE_FILE_BYTES = 500_000  # 500KB cap to prevent OOM / resource exhaustion
MAX_HOOK_CHARS = 8_000  # 8,000-character hook silent-truncation ceiling


@dataclass(frozen=True)
class OversizedSkill:
    """Records an agent skill exceeding the 24KB cap."""

    path: str
    size_bytes: int
    limit_bytes: int = MAX_SKILL_BYTES

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "size_bytes": self.size_bytes,
            "limit_bytes": self.limit_bytes,
        }


@dataclass(frozen=True)
class OversizedHook:
    """Records an agent hook file exceeding the 8,000-character ceiling."""

    path: str
    char_count: int
    limit_chars: int = MAX_HOOK_CHARS

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "char_count": self.char_count,
            "limit_chars": self.limit_chars,
        }


@dataclass(frozen=True)
class EvalResult:
    """Structured result of Level-2 meta-harness audit."""

    status: str
    rules_tokens_approx: int
    rules_budget_max: int
    oversized_skills_count: int
    oversized_skills: list[OversizedSkill] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    oversized_hooks_count: int = 0
    oversized_hooks: list[OversizedHook] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "rules_tokens_approx": self.rules_tokens_approx,
            "rules_budget_max": self.rules_budget_max,
            "oversized_skills_count": self.oversized_skills_count,
            "oversized_skills": [s.to_dict() for s in self.oversized_skills],
            "oversized_hooks_count": self.oversized_hooks_count,
            "oversized_hooks": [h.to_dict() for h in self.oversized_hooks],
            "findings": self.findings,
        }


class MetaHarness:
    """Evaluates agent instructions, skills, hooks, and rule budgets for drift."""

    def __init__(self, root_dir: Path | str = ".") -> None:
        self.root_dir = Path(root_dir).resolve()

    def eval(self) -> EvalResult:
        """Single-pass evaluation of skills, rule budgets, and hook character ceilings."""
        if not self.root_dir.is_dir():
            return EvalResult(
                status="PASS",
                rules_tokens_approx=0,
                rules_budget_max=MAX_RULES_TOKENS,
                oversized_skills_count=0,
                oversized_skills=[],
                findings=["Directory does not exist; empty evaluation."],
            )

        oversized_skills: list[OversizedSkill] = []
        oversized_hooks: list[OversizedHook] = []
        rules_tokens = 0
        findings: list[str] = []

        for dirpath, dirnames, filenames in os.walk(self.root_dir):
            dirnames.sort()
            filenames.sort()
            cur_dir = Path(dirpath)
            rel_parts = cur_dir.relative_to(self.root_dir).parts
            in_rules = "rules" in rel_parts
            in_hooks = "hooks" in rel_parts

            for fname in filenames:
                fpath = cur_dir / fname
                rel_path = str(fpath.relative_to(self.root_dir))

                if fname == "SKILL.md":
                    try:
                        size = fpath.stat().st_size
                        if size > MAX_SKILL_BYTES:
                            oversized_skills.append(OversizedSkill(path=rel_path, size_bytes=size))
                            findings.append(
                                f"Oversized skill: {fname} ({size} > {MAX_SKILL_BYTES})"
                            )
                    except OSError:
                        continue
                    continue

                if in_hooks:
                    try:
                        size = fpath.stat().st_size
                        if size > MAX_RULE_FILE_BYTES:
                            oversized_hooks.append(
                                OversizedHook(path=rel_path, char_count=size)
                            )
                            findings.append(
                                f"Oversized hook: {rel_path} ({size} > {MAX_HOOK_CHARS})"
                            )
                            continue
                        text = fpath.read_text(encoding="utf-8", errors="ignore")
                        char_count = len(text)
                        if char_count > MAX_HOOK_CHARS:
                            oversized_hooks.append(
                                OversizedHook(path=rel_path, char_count=char_count)
                            )
                            findings.append(
                                f"Oversized hook: {rel_path} ({char_count} > {MAX_HOOK_CHARS})"
                            )
                    except OSError:
                        continue
                    continue

                if fname.endswith(".md") and (in_rules or fname in ("AGENTS.md", "GEMINI.md")):
                    try:
                        size = fpath.stat().st_size
                        if size > MAX_RULE_FILE_BYTES:
                            findings.append(
                                f"Rule file {fname} exceeds safe memory limit ({size} bytes)"
                            )
                            continue
                        text = fpath.read_text(encoding="utf-8", errors="ignore")
                        rules_tokens += len(text) // 4
                    except OSError:
                        continue

        if rules_tokens > MAX_RULES_TOKENS:
            findings.append(
                f"Rules tokens (~{rules_tokens}) exceeded budget ceiling of {MAX_RULES_TOKENS}"
            )

        status = "DRIFT" if findings else "PASS"

        return EvalResult(
            status=status,
            rules_tokens_approx=rules_tokens,
            rules_budget_max=MAX_RULES_TOKENS,
            oversized_skills_count=len(oversized_skills),
            oversized_skills=oversized_skills,
            findings=findings,
            oversized_hooks_count=len(oversized_hooks),
            oversized_hooks=oversized_hooks,
        )

    def evaluate(self) -> dict[str, Any]:
        """Backward-compatible dictionary evaluate method."""
        return self.eval().to_dict()
