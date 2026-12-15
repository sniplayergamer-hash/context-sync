from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .compiler import sync_repo
from .parser import TARGET_MAP


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="context-sync",
        description="Compile one AGENTS.md into CLAUDE.md, .cursorrules, Copilot, and GEMINI.md with token budgets.",
    )
    parser.add_argument("command", choices=["build", "check"], help="build files or check CI drift")
    parser.add_argument("--root", default=".", help="Repository root directory (default: .)")
    parser.add_argument("--source", default="AGENTS.md", help="Canonical source file (default: AGENTS.md)")
    parser.add_argument(
        "--targets",
        default=",".join(TARGET_MAP.keys()),
        help="Comma-separated targets (claude,cursor,copilot,gemini)",
    )
    parser.add_argument("--max-tokens", type=int, default=1500, help="Hard token budget per target file")
    args = parser.parse_args(argv)

    targets = [t.strip().lower() for t in args.targets.split(",") if t.strip()]
    report = sync_repo(
        Path(args.root).resolve(),
        source_name=args.source,
        targets=targets,
        max_tokens=args.max_tokens,
        check_only=(args.command == "check"),
    )

    for rel, toks in report.outputs.items():
        status = "OK" if toks <= args.max_tokens else "OVER BUDGET"
        print(f"  {rel}: ~{toks}/{args.max_tokens} tokens [{status}]")

    for w in report.warnings:
        print(f"WARN: {w}", file=sys.stderr)
    for d in report.drifted:
        print(f"DRIFT: {d} is out of sync with {args.source}", file=sys.stderr)
    for ob in report.over_budget:
        print(f"BUDGET: {ob}", file=sys.stderr)

    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
