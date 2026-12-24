"""python3 scripts/tests/test_roots_pseudonyms.py"""
import os
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "roots-pseudonyms.py")


class Pseudonyms(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.table = os.path.join(self.t.name, "table.json")
        self.doc = os.path.join(self.t.name, "a.md")

    def tearDown(self):
        self.t.cleanup()

    def run_it(self, *a, code=0):
        p = subprocess.run([sys.executable, TOOL, "--table", self.table] + list(a), capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stderr)
        return p.stdout.strip()

    def write(self, text):
        with open(self.doc, "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def text(self):
        with open(self.doc, encoding="utf-8", newline="") as f:
            return f.read()

    def test_there_and_back(self):
        c = self.run_it("add", "client", "Acme Tools", "acme.com")
        self.assertRegex(c, r"^client-[a-z0-9]{5}$")
        self.write("ACME_tools asked on acme.com;\r\nacmeology is another word")
        self.run_it("hide", self.doc)
        self.assertEqual(self.text(), "%s asked on %s;\r\nacmeology is another word" % (c, c))
        self.assertIn("Acme Tools asked", self.run_it("read", self.doc))
        self.assertNotIn("Acme", self.text())

    def test_one_code_per_name(self):
        c = self.run_it("add", "client", "Acme Tools")
        self.assertEqual(self.run_it("add", "client", "acme tools", "ACT"), c)
        self.assertEqual(self.run_it("code", "ACT"), c)
        d = self.run_it("add", "person", "Ana Paz")
        self.assertNotEqual(c, d)
        self.run_it("add", "client", "Acme Tools", "Ana Paz", code=1)

    def test_ordinary_word_needs_exact_case(self):
        c = self.run_it("add", "client", "=Score")
        self.write("Score has a high score")
        self.run_it("hide", self.doc)
        self.assertEqual(self.text(), c + " has a high score")

    def test_longest_name_first(self):
        a = self.run_it("add", "client", "Acme")
        b = self.run_it("add", "client", "Acme North")
        self.write("Acme North and Acme")
        self.run_it("hide", self.doc)
        self.assertEqual(self.text(), "%s and %s" % (b, a))

    def test_guard_reads_the_same_table(self):
        c = self.run_it("add", "client", "Acme Tools")
        r = os.path.join(self.t.name, "r")
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        g = ["git", "-C", r, "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(["git", "init", "-q", r], check=True, env=env)
        subprocess.run(g + ["config", "roots.privateNames", self.table], check=True, env=env)
        guard = os.path.join(os.path.dirname(TOOL), "roots-public-guard.py")
        for text, want in (("for acme tools", 1), ("for " + c, 0)):
            with open(os.path.join(r, "a.py"), "w") as f:
                f.write(text)
            subprocess.run(g + ["add", "-A"], check=True, env=env)
            subprocess.run(g + ["commit", "-qm", "x"], check=True, env=env)
            p = subprocess.run([sys.executable, guard, "--audit"], cwd=r, env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, want, p.stdout + p.stderr)

    def test_clean_shows_first_and_leaves_keys_to_a_person(self):
        c = self.run_it("add", "client", "Acme Tools")
        r = os.path.join(self.t.name, "r")
        os.makedirs(os.path.join(r, ".roots"))
        files = {".roots/a.md": "Acme Tools, bob@company.com, 45.1.2.3\n", "a.py": "x = 'bob@company.com'\n",
                 "k.py": "k = 'ghp_" + "a1" * 18 + "'\n"}
        for name, text in files.items():
            with open(os.path.join(r, name), "w") as f:
                f.write(text)
        subprocess.run(["git", "init", "-q", r], check=True)
        subprocess.run(["git", "-C", r, "add", "-A"], check=True)

        def clean(*a):
            return subprocess.run([sys.executable, TOOL, "--table", self.table, "clean"] + list(a), cwd=r,
                                  capture_output=True, text=True)

        def now(name):
            with open(os.path.join(r, name)) as f:
                return f.read()
        self.assertEqual(clean().returncode, 1)
        self.assertEqual(now(".roots/a.md"), files[".roots/a.md"])
        p = clean("--apply")
        self.assertIn("revoke", p.stdout)
        self.assertEqual(now(".roots/a.md"), "%s, <e-mail>, <address>\n" % c)
        self.assertEqual(now("a.py"), files["a.py"])
        self.assertEqual(now("k.py"), files["k.py"])


if __name__ == "__main__":
    unittest.main()
