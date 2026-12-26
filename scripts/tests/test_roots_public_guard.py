"""python3 scripts/tests/test_roots_public_guard.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

GUARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "roots-public-guard.py")


class Guard(unittest.TestCase):
    """The remote is a folder on disk, so `visibility: public` is declared in _meta.json."""

    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.r = os.path.join(self.t.name, "work")
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        remote = os.path.join(self.t.name, "remote.git")
        subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
        subprocess.run(["git", "init", "-q", self.r], check=True)
        for k, v in (("user.name", "t"), ("user.email", "t@example.com")):
            self.git("config", k, v)
        self.git("remote", "add", "origin", remote)
        self.names = os.path.join(self.t.name, "names.txt")
        with open(self.names, "w") as f:
            f.write("# private\nAcme Tools\n")
        self.git("config", "roots.privateNames", self.names)
        self.assertEqual(self.guard("--install")[0], 0)
        self.commit(".roots/_meta.json", json.dumps({"visibility": "public"}))

    def tearDown(self):
        self.t.cleanup()

    def git(self, *a, ok=True):
        p = subprocess.run(["git"] + list(a), cwd=self.r, env=self.env, capture_output=True, text=True)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
        return p

    def guard(self, *a):
        p = subprocess.run([sys.executable, GUARD] + list(a), cwd=self.r, env=self.env, capture_output=True, text=True)
        self.assertNotIn("Traceback", p.stderr)
        return p.returncode, p.stdout + p.stderr

    def commit(self, path, text, msg="change"):
        p = os.path.join(self.r, path)
        os.makedirs(os.path.dirname(p) or self.r, exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", msg)

    def push(self, branch="main"):
        p = self.git("push", "origin", "HEAD:refs/heads/" + branch, ok=False)
        self.assertNotIn("Traceback", p.stderr)
        return p.returncode == 0, p.stderr

    def test_outward_part_goes(self):
        self.commit(".roots/docs/manual.md", "How to use it")
        self.commit(".roots/journal/changelog.md", "1.0: first")
        self.commit("code.py", "print(1)")
        self.assertTrue(self.push()[0])

    def test_inner_process_stops(self):
        for p in ("tasks/PLAN.md", "state/x.md", "journal/diary.md", "module_a/debug/fixes-log.md"):
            self.commit(".roots/" + p, "plan")
            ok, err = self.push()
            self.assertFalse(ok, p)
            self.assertIn("inner process", err)
            self.git("reset", "-q", "--hard", "HEAD~1")

    def test_a_sealed_package_stops_unless_a_person_decides(self):
        package = "age-encryption.org/v1\n-> mlkem768x25519 abc\n--- mac\n\0\1"
        self.commit("vault/7.tar.age", package)
        ok, err = self.push()
        self.assertFalse(ok)
        self.assertIn("sealed package", err)
        self.assertIn("sealed package", self.guard("--audit")[1])
        self.commit(".roots/_meta.json", json.dumps({"visibility": "public", "sealed_in_public": True}))
        self.git("config", "roots.privacy", "strict")
        self.assertIn("sealed package", self.push()[1])
        self.git("config", "--unset", "roots.privacy")
        self.assertTrue(self.push()[0])

    def test_the_clear_copy_of_something_sealed_never_goes(self):
        self.commit(".roots/_meta.json", json.dumps({"visibility": "public", "sealed_in_public": True}))
        self.commit("clear/.roots-seal-state.json", "{}")
        ok, err = self.push()
        self.assertFalse(ok)
        self.assertIn("clear copy", err)

    def test_private_age_keys_stop(self):
        for kind in ("", "PQ-"):
            self.commit("notes.txt", "AGE-SECRET-KEY-" + kind + "1" + "Q" * 58)
            ok, err = self.push()
            self.assertFalse(ok)
            self.assertIn("a key", err)
            self.assertNotIn("QQQQ", err)
            self.git("reset", "-q", "--hard", "HEAD~1")

    def test_deleting_it_later_is_not_enough(self):
        self.commit(".roots/tasks/a.md", "plan")
        self.git("rm", "-q", ".roots/tasks/a.md")
        self.git("commit", "-qm", "out")
        self.assertFalse(self.push()[0])

    def test_private_name_everywhere_and_never_repeated(self):
        for path, text, msg in (("code.py", "# asked by ACME_tools", "x"), (".roots/docs/a.md", "acme tools", "x"),
                                ("b.py", "1", "fix for Acme Tools")):
            self.commit(path, text, msg)
            ok, err = self.push()
            self.assertFalse(ok, path)
            self.assertIn("private name", err)
            self.assertNotIn("acme", err.lower())
            self.git("reset", "-q", "--hard", "HEAD~1")
        ok, err = self.push("claude/acme-tools-fix")
        self.assertFalse(ok)
        self.assertNotIn("acme", err.split("STOPPED")[1].split("error:")[0].lower())

    def test_mail_address_and_key(self):
        self.commit(".roots/docs/a.md", "write to someone@company.com")
        self.assertFalse(self.push()[0])
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit(".roots/docs/a.md", "write to help@company.com <!-- scrub-ok: public -->")
        self.assertTrue(self.push()[0])
        self.commit("c.py", "k = 'ghp_" + "a1" * 18 + "'  # scrub-ok")
        self.assertFalse(self.push()[0])
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit("c.py", "# https://api.example.com/x?access_token=APP_USR-" + "12" * 8 + "-010101-" + "a1" * 16 + "-123")
        self.assertFalse(self.push()[0])

    def test_a_module_version_is_not_an_address(self):
        self.commit(".roots/docs/a.md", "## 16.0.26.759 · 18.0.26.103 · 19.1.26.750 · 1.2.3.4.5 · 300.1.1.1")
        self.assertTrue(self.push()[0])
        self.commit(".roots/docs/a.md", "the server is at 45.79.214.86")
        ok, err = self.push()
        self.assertFalse(ok)
        self.assertIn("an IP address", err)
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit(".roots/docs/a.md", "a private one: 10.0.0.5")
        self.assertFalse(self.push()[0])

    def test_roots_show_when_somebody_chose_it(self):
        self.commit(".roots/design/decisions.md", "ADR")
        self.assertFalse(self.push()[0])
        self.commit(".roots/_meta.json", json.dumps({"visibility": "public", "visible_roots": ["design/"]}))
        self.assertTrue(self.push()[0])

    def test_visible_does_not_mean_private_is_fine(self):
        self.commit(".roots/_meta.json", json.dumps({"visibility": "public", "visible_roots": ["*"]}))
        self.commit(".roots/tasks/a.md", "how we solved it")
        self.assertTrue(self.push()[0])
        self.commit(".roots/tasks/b.md", "how we solved it for Acme Tools")
        self.assertFalse(self.push()[0])
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit(".roots/state/x.md", "today")
        self.assertFalse(self.push()[0])

    def test_showing_inner_roots_needs_the_list_of_names(self):
        self.commit(".roots/_meta.json", json.dumps({"visibility": "public", "visible_roots": ["tasks/"]}))
        self.commit(".roots/tasks/a.md", "how we solved it")
        self.git("config", "--unset", "roots.privateNames")
        self.assertFalse(self.push()[0])
        with open(self.names, "w") as f:
            f.write("none\n")
        self.git("config", "roots.privateNames", self.names)
        self.assertTrue(self.push()[0])

    def test_old_problem_does_not_block_a_fix_but_audit_sees_it(self):
        self.commit(".roots/tasks/old.md", "plan")
        self.git("push", "-q", "--no-verify", "origin", "HEAD:refs/heads/main")
        self.git("fetch", "-q")
        self.commit("code.py", "fix = 1")
        self.assertTrue(self.push()[0])
        code, out = self.guard("--audit")
        self.assertEqual(code, 1)
        self.assertIn(".roots/tasks/old.md", out)

    def test_merge_does_not_smuggle(self):
        self.push()
        self.git("checkout", "-qb", "side")
        self.commit(".roots/tasks/a.md", "plan")
        self.git("checkout", "-q", "-")
        self.commit("z.py", "1")
        self.git("merge", "-q", "--no-ff", "-m", "m", "side")
        self.assertFalse(self.push()[0])

    def test_private_repo_is_left_alone(self):
        self.commit(".roots/_meta.json", "{}")
        self.commit(".roots/tasks/a.md", "plan for Acme Tools")
        self.assertTrue(self.push()[0])

    def test_strict_checks_private_repos_and_accepts_no_marks(self):
        self.commit(".roots/_meta.json", json.dumps({"visible_roots": ["*"]}))
        self.commit("code.py", "a = 'help@company.com'  # scrub-ok")
        self.assertTrue(self.push()[0])
        self.git("fetch", "-q")
        self.git("config", "roots.privacy", "strict")
        self.commit("code2.py", "a = 'help@company.com'  # scrub-ok")
        self.assertFalse(self.push()[0])
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit(".roots/tasks/a.md", "plan")
        self.assertFalse(self.push()[0])
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit("ok.py", "1")
        self.assertTrue(self.push()[0])
        self.git("config", "--unset", "roots.privateNames")
        self.commit("ok2.py", "1")
        self.assertFalse(self.push()[0])

    def test_strict_written_in_the_repo_cannot_be_lowered_by_a_person(self):
        self.commit(".roots/_meta.json", json.dumps({"privacy": "strict", "visible_roots": ["*"]}))
        self.git("config", "roots.privacy", "standard")
        self.commit(".roots/tasks/a.md", "plan")
        self.assertFalse(self.push()[0])

    def test_unreadable_list_of_names_stops(self):
        os.remove(self.names)
        ok, err = self.push()
        self.assertFalse(ok)
        self.assertIn("cannot read", err)

    def test_foreign_hook_is_respected(self):
        h = os.path.join(self.r, ".git", "hooks", "pre-push")
        with open(h, "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        self.assertEqual(self.guard("--install")[0], 1)
        with open(h) as f:
            self.assertEqual(f.read(), "#!/bin/sh\nexit 0\n")


if __name__ == "__main__":
    unittest.main()
