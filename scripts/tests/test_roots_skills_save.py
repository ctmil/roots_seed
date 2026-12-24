"""python3 scripts/tests/test_roots_skills_save.py"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "roots-skills-save.py")
FULL = "---\nname: x\ndescription: does x\n---\n" + "step\n" + "\n".join("line %d" % i for i in range(30)) + "\n"
BRIDGE = "---\nname: x\ndescription: does x\n---\nRead `.roots/skills/x.md` and follow it.\n"


class Save(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.r = self.t.name
        os.makedirs(os.path.join(self.r, ".roots"))

    def tearDown(self):
        self.t.cleanup()

    def put(self, rel, text):
        p = os.path.join(self.r, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def get(self, rel):
        with open(os.path.join(self.r, rel), encoding="utf-8", newline="") as f:
            return f.read()

    def run_it(self, *a):
        p = subprocess.run([sys.executable, SCRIPT, "--repo", self.r] + list(a), capture_output=True, text=True)
        self.assertNotIn("Traceback", p.stderr)
        return p.returncode, p.stdout

    A, S = ".claude/skills/x/SKILL.md", ".roots/skills/x.md"

    def test_new_is_saved_with_its_files(self):
        self.put(self.A, FULL)
        self.put(".claude/skills/x/tools/a.py", "print(1)\n")
        self.put(".claude/agents/b.md", FULL)
        self.put(".agents/skills/c/SKILL.md", FULL)
        self.assertEqual(self.run_it("--check")[0], 1)
        self.assertFalse(os.path.exists(os.path.join(self.r, self.S)))
        self.assertEqual(self.run_it()[0], 0)
        self.assertEqual(self.get(self.S), FULL)
        self.assertEqual(self.get(".roots/skills/x/tools/a.py"), "print(1)\n")
        self.assertEqual(self.get(".roots/agents/b.md"), FULL)
        self.assertEqual(self.get(".roots/skills/c.md"), FULL)
        self.assertEqual(self.run_it("--check")[0], 0)

    def test_edit_even_when_it_removes_lines(self):
        self.put(self.A, FULL)
        self.run_it()
        self.put(self.A, FULL.replace("line 3\n", ""))
        self.run_it()
        self.assertNotIn("line 3\n", self.get(self.S))

    def test_store_newer_is_left_alone(self):
        self.put(self.A, FULL)
        self.run_it()
        self.put(self.S, FULL + "learned\n")
        code, out = self.run_it()
        self.assertEqual(code, 0)
        self.assertIn("newer in .roots", out)
        self.assertIn("learned", self.get(self.S))

    def test_both_changed_is_not_touched(self):
        self.put(self.A, FULL)
        self.run_it()
        self.put(self.A, FULL + "from claude\n")
        self.put(self.S, FULL + "from roots\n")
        code, out = self.run_it()
        self.assertEqual(code, 1)
        self.assertIn("both places", out)
        self.assertEqual(self.get(self.S), FULL + "from roots\n")

    def test_bridge_never_replaces_the_full_skill(self):
        self.put(self.A, FULL)
        self.run_it()                      # they matched once...
        self.put(self.A, BRIDGE)           # ...and then the active one became a bridge
        self.assertEqual(self.run_it()[0], 0)
        self.assertEqual(self.get(self.S), FULL)

    def test_bridge_gives_name_and_description(self):
        body = FULL.split("---\n", 2)[2]
        self.put(self.S, body)
        self.put(self.A, BRIDGE)
        self.run_it()
        self.assertTrue(self.get(self.S).startswith("---\nname: x\n"))
        self.assertTrue(self.get(self.S).endswith(body))

    def test_key_is_not_saved(self):
        self.put(self.A, FULL + "ghp_" + "a1" * 18 + "\n")
        code, out = self.run_it()
        self.assertEqual(code, 1)
        self.assertNotIn("ghp_", out)
        self.assertFalse(os.path.exists(os.path.join(self.r, self.S)))

    def test_retired_does_not_come_back(self):
        self.put(self.A, FULL)
        self.run_it()
        os.remove(os.path.join(self.r, self.S))
        self.assertIn("retire", self.run_it()[1])
        self.assertFalse(os.path.exists(os.path.join(self.r, self.S)))

    def test_hook_speaks_once_and_never_fails(self):
        subprocess.run(["git", "init", "-q", self.r], check=True)
        self.put(self.A, FULL)
        code, out = self.run_it("--hook")
        self.assertEqual(code, 0)
        self.assertIn("skills/x (new)", out)
        self.assertIn("not committed", out)
        self.assertEqual(self.run_it("--hook"), (0, ""))
        self.put(".roots/workbench/skills-save.json", "{broken")
        self.assertEqual(self.run_it("--hook")[0], 0)

    def test_sync_script_respects_bridges(self):
        sh = os.path.join(HERE, "..", "sync-agents-skills.sh")
        self.put(self.S, FULL)
        self.put(self.A, BRIDGE)
        for cmd in ("harvest", "activate"):
            subprocess.run(["bash", sh, cmd, "--repo", self.r, "--for", "claude"], check=True, capture_output=True)
            self.assertEqual(self.get(self.S), FULL)
            self.assertEqual(self.get(self.A), BRIDGE)
        c = subprocess.run(["bash", sh, "check", "--repo", self.r, "--for", "claude"], capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stdout)


if __name__ == "__main__":
    unittest.main()
