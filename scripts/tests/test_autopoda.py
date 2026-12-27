"""autopoda.sh fall: where the memory of a branch goes, and what happens without network.  python3 -m unittest"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = "2020-01-01T00:00:00Z"


class TestFall(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d)
        self.env = dict(os.environ, HOME=self.d, FOREST=self.d, NET_SLEEP="0", GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
                        GIT_AUTHOR_DATE=OLD, GIT_COMMITTER_DATE=OLD)
        self.env.pop("CLAUDE_PROJECT_DIR", None)
        os.makedirs(self.d + "/.roots/journal")
        os.makedirs(self.d + "/tree")
        os.makedirs(self.d + "/tools")
        shutil.copy(HERE + "/autopoda.sh", self.d + "/tools")
        for name in ("origin", "memory"):
            self.git("init", "-q", "--bare", "-b", "main", self.d + "/" + name)
        self.git("init", "-q", "-b", "main", self.d + "/w")
        self.git("-C", self.d + "/w", "commit", "-q", "--allow-empty", "-m", "a")
        self.git("-C", self.d + "/w", "push", "-q", self.d + "/origin", "main")
        self.bare = self.d + "/tree/.bare"
        self.git("clone", "-q", "--bare", self.d + "/origin", self.bare)
        self.git("--git-dir", self.bare, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
        self.git("--git-dir", self.bare, "config", "core.logAllRefUpdates", "false")
        self.git("--git-dir", self.bare, "remote", "add", "memory", self.d + "/memory")
        self.git("--git-dir", self.bare, "branch", "claude/task", "main")

    def git(self, *a):
        return subprocess.run(("git",) + a, env=self.env, check=True, capture_output=True, text=True).stdout

    def visibility(self, **remotes):
        with open(self.d + "/tools/roots-public-guard.py", "w") as f:
            f.write("import sys\nprint(%r.get(sys.argv[2], 'unknown'))\n" % (remotes,))

    def fall(self, **env):
        p = subprocess.run(["bash", self.d + "/tools/autopoda.sh", "fall", "tree", "--apply"], capture_output=True,
                           text=True, env=dict(self.env, **env))
        return p.stdout + p.stderr

    def on(self, where):
        return "claude/task" in self.git("--git-dir", where, "branch")

    def test_private_origin_keeps_it_and_it_falls(self):
        self.visibility(origin="private")
        out = self.fall()
        self.assertTrue(self.on(self.d + "/origin"), out)
        self.assertFalse(self.on(self.bare), out)

    def test_public_or_unknown_origin_gets_nothing(self):
        for v in ("public", "unknown"):
            self.visibility(origin=v)
            out = self.fall()
            self.assertFalse(self.on(self.d + "/origin"), out)
            self.assertTrue(self.on(self.bare), out)

    def test_public_origin_with_private_memory(self):
        self.visibility(origin="public", memory="private")
        self.git("--git-dir", self.bare, "config", "roots.memoryRemote", "memory")
        out = self.fall()
        self.assertFalse(self.on(self.d + "/origin"), out)
        self.assertTrue(self.on(self.d + "/memory"), out)
        self.assertFalse(self.on(self.bare), out)

    def test_retries_only_when_the_network_failed(self):
        self.visibility(origin="private")
        os.makedirs(self.d + "/bin")
        with open(self.d + "/bin/git", "w") as f:
            f.write('#!/bin/bash\ncase " $* " in *" fetch "*) echo x >> "$CNT"; [ $(wc -l < "$CNT") -gt $BAD ] || '
                    '{ echo "$MSG" >&2; exit 128; };; esac\nexec %s "$@"\n' % shutil.which("git"))
        os.chmod(self.d + "/bin/git", 0o755)
        path = self.d + "/bin:" + os.environ["PATH"]
        cnt = self.d + "/cnt"
        out = self.fall(PATH=path, CNT=cnt, BAD="99", MSG="ERROR: Repository not found.")
        with open(cnt) as f:
            self.assertEqual(f.read().count("x"), 1, out)
        self.assertTrue(self.on(self.bare), out)
        os.remove(cnt)
        out = self.fall(PATH=path, CNT=cnt, BAD="2", MSG="ssh: Could not resolve hostname github.com")
        self.assertFalse(self.on(self.bare), out)


if __name__ == "__main__":
    unittest.main()
