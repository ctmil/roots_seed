"""python3 scripts/tests/test_roots_seal.py   (needs age and age-keygen, 1.3 or later)"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "roots-seal.py")


@unittest.skipUnless(shutil.which("age") and shutil.which("age-keygen"), "age is not installed")
class Seal(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.clear, self.sealed = self.p("clear"), self.p("sealed")
        os.makedirs(self.p("clear", "0042-somebody", "deep"))
        os.makedirs(self.sealed)
        self.write("SECRET one", "clear", "0042-somebody", "a.txt")
        self.write("ñandú 🌱", "clear", "0042-somebody", "deep", "b.txt")
        self.write("SECRET two", "clear", "7.txt")
        self.ana, self.beto, self.other = (self.key(n) for n in ("ana", "beto", "other"))
        self.recipients(self.ana, self.beto)

    def tearDown(self):
        self.t.cleanup()

    def p(self, *a):
        return os.path.join(self.t.name, *a)

    def write(self, text, *a):
        with open(self.p(*a), "w", encoding="utf-8") as f:
            f.write(text)

    def key(self, name, *extra):
        path = self.p(name + ".key")
        subprocess.run(["age-keygen", *(extra or ["-pq"]), "-o", path], check=True, capture_output=True)
        return path

    def public(self, key):
        return subprocess.run(["age-keygen", "-y", key], check=True, capture_output=True, text=True).stdout.strip()

    def recipients(self, *keys):
        self.write("# who opens\n" + "\n".join(self.public(k) for k in keys) + "\n", "sealed", "recipients.txt")

    def run_it(self, *a, code=0):
        r = subprocess.run([sys.executable, TOOL, *a], capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def seal(self, *a, code=0):
        if not code and not os.path.exists(os.path.join(self.clear, ".roots-seal-state.json")):
            return self.seal_new_list(None, *a)          # the first time the list is always confirmed
        return self.run_it("seal", self.clear, self.sealed, *a, code=code)

    def seal_new_list(self, folder=None, *a):
        """The person confirmed the keys: the code comes from what the tool said when it stopped."""
        said = self.run_it("seal", folder or self.clear, self.sealed, *a, code=1)
        self.assertIn("Ask the owner of each one", said)
        return self.run_it("seal", folder or self.clear, self.sealed, *a, "--list", said.split("--list ")[1].split()[0])

    def content(self, *a):
        with open(self.p(*a), "rb") as f:
            return f.read()

    def tree(self, root):
        return {os.path.relpath(os.path.join(d, f), root): self.content(os.path.join(d, f))
                for d, _, fs in os.walk(root) for f in fs if not f.startswith(".roots-seal")}

    def test_round_trip_for_each_key(self):
        self.seal()
        self.assertEqual(sorted(os.listdir(self.sealed)), ["0042.tar.age", "7.tar.age", "recipients.txt"])
        for i, k in enumerate((self.ana, self.beto)):
            self.run_it("open", self.sealed, "--key", k, "--out", self.p("out%d" % i))
            self.assertEqual(self.tree(self.p("out%d" % i)), self.tree(self.clear))
        for f in os.listdir(self.sealed):
            self.assertNotIn(b"SECRET", self.content("sealed", f))
            self.assertNotIn(b"somebody", self.content("sealed", f))

    def test_only_what_changed_is_sealed_again(self):
        self.seal()
        same = self.content("sealed", "7.tar.age")
        self.assertIn("0 sealed now", self.seal())
        self.write("changed", "clear", "0042-somebody", "a.txt")
        self.assertIn("1 sealed now", self.seal())
        self.assertEqual(self.content("sealed", "7.tar.age"), same)

    def test_a_new_list_seals_everything_again(self):
        self.seal()
        self.recipients(self.ana, self.other)
        self.assertIn("2 sealed now", self.seal_new_list())
        self.run_it("open", self.sealed, "--key", self.other, "--out", self.p("o1"))
        self.run_it("open", self.sealed, "--key", self.beto, "--out", self.p("o2"), code=1)

    def test_the_first_time_every_key_is_confirmed(self):
        said = self.seal(code=1)
        for key in (self.ana, self.beto):
            self.assertIn("ends in " + self.public(key)[-16:], said)
        self.assertEqual(os.listdir(self.sealed), ["recipients.txt"])

    def test_a_key_slipped_into_the_list_reads_nothing(self):
        self.seal()
        self.recipients(self.ana, self.beto, self.other)
        self.write("what was written later", "clear", "7.txt")
        before = self.tree(self.sealed)
        said = self.seal(code=1)
        self.assertIn("ends in " + self.public(self.other)[-16:], said)
        self.assertNotIn(self.public(self.ana)[-16:], said)         # the ones already known are not asked again
        self.seal("--list", "0" * 12, code=1)
        self.seal("--list", "", code=1)
        self.assertEqual(self.tree(self.sealed), before)
        self.seal_new_list()
        self.assertIn("0 sealed now", self.seal())                  # confirmed once, not every time

    def test_a_removed_file_does_not_ask_about_the_list_forever(self):
        self.seal()
        os.remove(self.p("clear", "7.txt"))
        self.recipients(self.ana, self.other)
        self.seal_new_list()
        self.seal()

    def test_work_sealed_elsewhere_is_not_overwritten(self):
        self.seal()
        shutil.copytree(self.clear, self.p("clear2"), ignore=shutil.ignore_patterns(".roots-seal*"))
        self.write("newer", "clear2", "7.txt")
        self.seal_new_list(self.p("clear2"), "--replace")
        newer = self.content("sealed", "7.tar.age")
        self.write("older", "clear", "7.txt")
        self.assertIn("sealed somewhere else", self.seal(code=1))
        self.assertEqual(self.content("sealed", "7.tar.age"), newer)

    def test_check_sees_that_the_list_changed(self):
        self.seal()
        self.recipients(self.ana, self.beto, self.other)            # somebody was added and nothing was sealed again
        self.assertIn("sealed for 2 keys, the list has 3", self.run_it("check", self.sealed, code=1))
        self.recipients(self.ana, self.other)                       # one key for another: the number is the same
        self.assertIn("only the number", self.run_it("check", self.sealed))
        self.assertIn("another list", self.run_it("check", self.sealed, "--key", self.ana, code=1))
        self.assertIn("another list", self.run_it("check", self.sealed, "--clear", self.clear, code=1))
        self.seal_new_list()
        self.run_it("check", self.sealed, "--clear", self.clear, "--key", self.other)

    def test_what_was_opened_can_be_edited_and_sealed_back(self):
        self.seal()
        out = self.p("second machine")
        self.run_it("open", self.sealed, "--key", self.beto, "--out", out)
        self.assertIn("0 sealed now", self.run_it("seal", out, self.sealed))
        self.write("from the second machine", "second machine", "7.txt")
        self.assertIn("1 sealed now", self.run_it("seal", out, self.sealed))
        self.assertIn("sealed somewhere else", self.seal(code=1))

    def test_opened_after_a_key_was_replaced_is_sealed_for_the_new_list(self):
        self.seal()
        self.recipients(self.ana, self.other)
        out = self.p("second machine")
        self.run_it("open", self.sealed, "--key", self.ana, "--out", out)
        self.assertIn("2 sealed now", self.seal_new_list(out))
        self.run_it("open", self.sealed, "--key", self.other, "--out", self.p("o3"))

    def test_strange_key_and_altered_package(self):
        self.seal()
        self.run_it("open", self.sealed, "--key", self.other, "--out", self.p("o1"), code=1)
        self.assertEqual(self.tree(self.p("o1")), {})
        data = bytearray(self.content("sealed", "7.tar.age"))
        data[-5] ^= 1
        with open(self.p("sealed", "7.tar.age"), "wb") as f:
            f.write(data)
        self.assertIn("7.tar.age", self.run_it("open", self.sealed, "--key", self.ana, "--out", self.p("o2"), code=1))
        self.assertIn("does not open", self.run_it("check", self.sealed, "--key", self.ana, code=1))

    def test_keys_that_are_not_post_quantum_are_refused(self):
        self.recipients(self.ana, self.key("old", "-pq=false"))
        self.assertIn("not post-quantum", self.seal(code=1))
        self.assertEqual(os.listdir(self.sealed), ["recipients.txt"])

    def test_a_package_sealed_by_hand_for_an_old_key_is_found(self):
        self.seal()
        subprocess.run(["age", "-r", self.public(self.key("old", "-pq=false")), "-o", self.p("sealed", "9.tar.age"),
                        self.p("clear", "7.txt")], check=True)
        self.assertIn("not post-quantum: 9.tar.age", self.run_it("check", self.sealed, code=1))

    def test_a_name_that_says_who_is_not_published_unasked(self):
        self.write("x", "clear", "maria.txt")
        self.assertIn("readable by anybody", self.seal(code=1))
        self.assertEqual(os.listdir(self.sealed), ["recipients.txt"])
        self.seal("--names", "keep")
        self.assertIn("maria.txt.tar.age", os.listdir(self.sealed))

    def test_the_clear_copy_must_be_out_of_git(self):
        subprocess.run(["git", "init", "-q", self.t.name], check=True)
        self.assertIn("does not ignore", self.seal(code=1))
        self.write("clear/\nout/\n", ".gitignore")
        self.seal()
        self.run_it("check", self.sealed, "--clear", self.clear, "--key", self.ana)
        self.assertIn("does not ignore", self.run_it("open", self.sealed, "--key", self.ana, "--out", self.p("seen"), code=1))
        self.assertFalse(os.path.exists(self.p("seen")))
        self.run_it("open", self.sealed, "--key", self.ana, "--out", self.p("out"))
        subprocess.run(["git", "-C", self.t.name, "add", "-f", "clear/7.txt"], check=True)
        self.assertIn("already tracks", self.run_it("check", self.sealed, "--clear", self.clear, code=1))

    def test_opening_never_writes_over_something(self):
        self.seal()
        self.assertIn("already has something", self.run_it("open", self.sealed, "--key", self.ana, "--out", self.clear, code=1))

    def test_check_sees_clear_files_and_a_single_key(self):
        self.recipients(self.ana)
        self.seal()
        self.assertIn("only one key", self.run_it("check", self.sealed))
        self.write("oops", "sealed", "notes.txt")
        self.assertIn("not sealed: notes.txt", self.run_it("check", self.sealed, code=1))

    @unittest.skipIf(os.name == "nt", "symbolic links")
    def test_symbolic_links_are_refused(self):
        self.seal()
        os.symlink(self.ana, self.p("clear", "0042-somebody", "link"))
        self.assertIn("symbolic link", self.seal(code=1))


if __name__ == "__main__":
    unittest.main()
