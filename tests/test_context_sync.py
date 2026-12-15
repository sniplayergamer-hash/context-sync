import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from context_sync import sync_repo  # noqa: E402


class TestContextSync(unittest.TestCase):
    def test_builds_all_targets_with_conditional_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "AGENTS.md").write_text(
                "# Repo Rules\nRun `pytest` before commit.\n\n"
                "<!-- target:claude -->Use concise tool calls.<!-- /target -->\n"
                "<!-- target:cursor -->Prefer inline diffs.<!-- /target -->\n",
                encoding="utf-8",
            )
            rep = sync_repo(root, max_tokens=500, check_only=False)
            self.assertTrue(rep.ok)
            self.assertIn("Use concise tool calls.", (root / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertNotIn("Prefer inline diffs.", (root / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertIn("Prefer inline diffs.", (root / ".cursorrules").read_text(encoding="utf-8"))
            self.assertTrue((root / ".github/copilot-instructions.md").exists())
            self.assertTrue((root / "GEMINI.md").exists())

            chk = sync_repo(root, max_tokens=500, check_only=True)
            self.assertTrue(chk.ok)

            (root / "CLAUDE.md").write_text("manual drift", encoding="utf-8")
            chk2 = sync_repo(root, max_tokens=500, check_only=True)
            self.assertFalse(chk2.ok)
            self.assertEqual(chk2.drifted, ["CLAUDE.md"])

    def test_enforces_token_budget_and_warns_on_tree_dump(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tree = "\n".join([f"├── file_{i}.py" for i in range(15)])
            (root / "AGENTS.md").write_text(f"# Rules\n{tree}\n" + ("rule " * 400), encoding="utf-8")
            rep = sync_repo(root, max_tokens=100, check_only=False)
            self.assertFalse(rep.ok)
            self.assertTrue(len(rep.over_budget) == 4)
            self.assertTrue(any("directory tree" in w for w in rep.warnings))


if __name__ == "__main__":
    unittest.main()
