"""Deterministic token estimation and context-bloat diagnostics."""
from __future__ import annotations

import re


def estimate_tokens(text: str) -> int:
    cleaned = text.strip()
    if not cleaned:
        return 0
    words = len(cleaned.split())
    chars = (len(cleaned) + 3) // 4
    return max(1, round((words * 1.3 + chars) / 2))


def detect_bloat_warnings(text: str) -> list[str]:
    warnings: list[str] = []
    tree_lines = len(re.findall(r"^[\s│├└─|`]+", text, flags=re.MULTILINE))
    if tree_lines >= 12:
        warnings.append(
            f"Detected large directory tree dump ({tree_lines} lines); coding agents can already run `ls`."
        )
    if len(re.findall(r"\bIMPORTANT\b|\bCRITICAL\b|\bALWAYS\b|\bNEVER\b", text)) > 15:
        warnings.append("Overuse of emphatic keywords (IMPORTANT/CRITICAL/ALWAYS/NEVER) dilutes instruction priority.")
    return warnings
