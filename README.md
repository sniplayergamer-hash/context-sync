# context-sync

**Compile one canonical `AGENTS.md` into `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`, and `GEMINI.md` — with strict token budgets and CI drift checks.**

Maintaining 4 separate rule files by hand leads to silent contradictions and bloated context files that increase inference cost by 20%+. Write your non-inferable repo rules once in `AGENTS.md` and compile everywhere deterministically.

## Quickstart

```bash
pip install git+https://github.com/sniplayergamer-hash/context-sync.git
context-sync build --max-tokens 1500
```

In CI (fail PR if any generated file drifted or exceeded budget):

```bash
context-sync check --max-tokens 1500
```

## Target-Specific Blocks

Keep shared commands/constraints global, and scope tool-specific hints inline:

```markdown
# Project Rules
- Run `pytest -q` before finishing.
- Never edit files inside `generated/`.

<!-- target:claude -->
Use compact tool calls and avoid re-reading unchanged files.
<!-- /target -->

<!-- target:cursor,copilot -->
Prefer minimal inline diffs over full file rewrites.
<!-- /target -->
```

## Why `context-sync`?

| Feature | `context-sync` | Manual Files | Linters (`AgentLint`) |
|---|---|---|---|
| Single Source of Truth (`AGENTS.md`) | **Yes** | No (drift) | Audits only |
| Generates 4 Tool Formats Automatically | **Yes** | Manual | No |
| Hard `--max-tokens` CI Gate | **Yes** | No | Soft score |
| External Dependencies | **0** (Python stdlib) | — | Node/Rust |

## When to Use (and When NOT to Use)

- **Use `context-sync`** when your team mixes Claude Code, Cursor, GitHub Copilot, and Gemini CLI in the same repository and wants zero drift + lean token budgets.
- **Do NOT use `context-sync`** if your repo only ever uses one tool and a single 20-line instruction file.

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```


## Honest Comparison (vs. ulesync & Native AGENTS.md)

- **Native AGENTS.md support:** Modern versions of Cursor, Copilot, Gemini CLI, and Codex already read AGENTS.md directly. If your entire team only uses tools with native AGENTS.md support and you don't need token-budget enforcement, you may not need a sync tool at all.
- **vs. ulesync / i-rules-sync:** Those are great Node/npm-based sync tools with broader target presets. context-sync is built specifically for **zero-dependency Python** repos that want deterministic compilation to CLAUDE.md / .cursorrules / Copilot / GEMINI.md **plus** a built-in context-diet linter (hard --max-tokens CI gate and directory-tree bloat detection).
## License

MIT
