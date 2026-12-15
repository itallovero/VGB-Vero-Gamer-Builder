"""Validates the example asset plans in examples/*/roles.json (no library needed)."""
import json
import unittest
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
ALLOWED = {"role", "query", "need", "category", "rigged", "animated", "max_tris", "format"}
ENGINES = {"godot", "threejs", "babylonjs", "unity", "unreal", "roblox"}


class ExampleTests(unittest.TestCase):
    def test_examples_present(self):
        dirs = sorted(d.name for d in EXAMPLES.iterdir() if d.is_dir())
        self.assertEqual(len(dirs), 8, dirs)
        for d in dirs:
            self.assertTrue((EXAMPLES / d / "README.md").is_file(), d)
            self.assertIn(f"[", (EXAMPLES / "README.md").read_text(encoding="utf-8"))
            self.assertIn(f"({d}/)", (EXAMPLES / "README.md").read_text(encoding="utf-8"))

    def test_roles_are_valid_plans(self):
        for plan in sorted(EXAMPLES.glob("*/roles.json")):
            roles = json.loads(plan.read_text(encoding="utf-8"))
            self.assertIsInstance(roles, list, plan)
            self.assertGreaterEqual(len(roles), 3, plan)
            names = [r["role"] for r in roles]
            self.assertEqual(len(names), len(set(names)), plan)
            for r in roles:
                self.assertTrue(set(r) <= ALLOWED, (plan, set(r) - ALLOWED))
                self.assertTrue(r.get("query"), plan)
                if "max_tris" in r:
                    self.assertIsInstance(r["max_tris"], int)

    def test_readme_commands_use_known_engine(self):
        for readme in sorted(EXAMPLES.glob("*/README.md")):
            text = readme.read_text(encoding="utf-8")
            self.assertIn("--redistributable", text, readme)
            engines = {line.split("--engine ")[1].split()[0] for line in text.splitlines() if "--engine " in line}
            self.assertTrue(engines and engines <= ENGINES, (readme, engines))


if __name__ == "__main__":
    unittest.main()
