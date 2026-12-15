"""Compile and drift-check agent instruction files."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .diet import detect_bloat_warnings, estimate_tokens
from .parser import TARGET_MAP, render_for_target


@dataclass
class CompileReport:
    ok: bool
    outputs: dict[str, int]
    drifted: list[str]
    over_budget: list[str]
    warnings: list[str]


def sync_repo(
    repo_root: Path,
    source_name: str = "AGENTS.md",
    targets: list[str] | None = None,
    max_tokens: int = 1500,
    check_only: bool = False,
) -> CompileReport:
    source_path = repo_root / source_name
    if not source_path.exists():
        raise FileNotFoundError(f"Canonical source not found: {source_path}")

    source_md = source_path.read_text(encoding="utf-8")
    selected = targets or list(TARGET_MAP.keys())
    warnings = detect_bloat_warnings(source_md)

    outputs: dict[str, int] = {}
    drifted: list[str] = []
    over_budget: list[str] = []

    for target in selected:
        if target not in TARGET_MAP:
            raise ValueError(f"Unknown target '{target}'. Choose from: {', '.join(TARGET_MAP)}")
        rel_out = TARGET_MAP[target]
        out_path = repo_root / rel_out
        content = render_for_target(source_md, target)
        tokens = estimate_tokens(content)
        outputs[rel_out] = tokens

        if max_tokens > 0 and tokens > max_tokens:
            over_budget.append(f"{rel_out} ({tokens} > {max_tokens} tokens)")

        if check_only:
            if not out_path.exists() or out_path.read_text(encoding="utf-8") != content:
                drifted.append(rel_out)
        else:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(content, encoding="utf-8")

    ok = (len(drifted) == 0) and (len(over_budget) == 0)
    return CompileReport(ok=ok, outputs=outputs, drifted=drifted, over_budget=over_budget, warnings=warnings)
