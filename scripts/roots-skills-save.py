#!/usr/bin/env python3
"""roots-skills-save.py -- every skill and agent somebody designs ends up in `.roots/`.

An assistant creates a skill where IT looks for it (`.claude/skills/<name>/SKILL.md`,
`.agents/skills/<name>/SKILL.md`, `.claude/agents/<name>.md`). That folder is only activation: if
nobody copies the file to `.roots/`, the skill belongs to one tool on one machine. This script does
that copy, and as a session hook it does it without being asked.

  roots-skills-save.py [--repo PATH]          save what is missing or changed, and report
  roots-skills-save.py --check                only report; exit 1 if something is not saved
  roots-skills-save.py --hook                 for a session hook: silent unless there is news, exit 0

It never loses text. For each file it compares the active copy, the stored copy, and what both were
the last time they matched (kept in `.roots/workbench/`, local):

  only active            -> saved
  only active changed    -> saved
  only stored changed    -> left alone (run `sync-agents-skills.sh activate <name>`)
  both changed           -> NOT touched, reported: a person merges
  short active copy that points to `.roots/skills/<name>.md` -> a BRIDGE: correct, left alone.
                            If the stored skill has no name/description, they are taken from the bridge.
  something that looks like a key -> NOT saved, reported: `.roots/` goes to git

Standard library only. Windows, macOS, Linux.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

MAX_EXTRA = 1024 * 1024
SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\bsk-[A-Za-z0-9_\-]{20,}|\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}"
    r"|\bAKIA[0-9A-Z]{16}\b|\bxox[abpr]-[A-Za-z0-9\-]{10,}"
    r"|(?i:password|passwd|secret|token|api[_-]?key)[\"']?\s*[:=]\s*[\"']?(?=[A-Za-z0-9_\-]*[0-9])(?=[A-Za-z0-9_\-]*[A-Za-z])[A-Za-z0-9_\-]{20,}")


def read(path):
    with open(path, encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = "%s.tmp%d" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(text)
    os.replace(tmp, path)


def norm(text):
    return text.replace("\r\n", "\n").strip()


def digest(text):
    return hashlib.sha256(norm(text).encode("utf-8", "surrogateescape")).hexdigest()


def split_fm(text):
    """(front-matter with its fences, body); front-matter is '' when there is none."""
    t = text.replace("\r\n", "\n")
    if t.startswith("---\n"):
        end = t.find("\n---\n", 3)
        if end > 0:
            return t[:end + 5], t[end + 5:]
    return "", t


def lines(text):
    return {x.strip() for x in norm(text).split("\n") if x.strip()}


class Forest:
    def __init__(self, repo, dry):
        self.repo, self.dry = repo, dry
        self.roots = os.path.join(repo, ".roots")
        self.state_path = os.path.join(self.roots, "workbench", "skills-save.json")
        self.saved, self.problems, self.newer = [], [], []
        try:
            self.state = json.loads(read(self.state_path))
        except (OSError, ValueError):
            self.state = {}
        self.base = self.state.setdefault("base", {})

    def active(self):
        """(kind, name, active file, folder with companions or None)"""
        d = os.path.join(self.repo, ".claude", "agents")
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith(".md") and f != "README.md":
                yield "agents", f[:-3], os.path.join(d, f), None
        for tool in (".claude", ".agents"):
            d = os.path.join(self.repo, tool, "skills")
            for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                p = os.path.join(d, n, "SKILL.md")
                if os.path.isfile(p):
                    yield "skills", n, p, os.path.join(d, n)

    def store(self, kind, name):
        return os.path.join(self.roots, kind, name + ".md")

    def save(self, kind, name, text, why):
        if SECRET.search(text):
            self.problems.append("%s/%s: looks like it contains a key; not saved" % (kind, name))
            return False
        if not self.dry:
            write(self.store(kind, name), text)
        self.saved.append("%s/%s (%s)" % (kind, name, why))
        return True

    def one(self, kind, name, path, folder):
        key = kind + "/" + name
        a = read(path)
        sp = self.store(kind, name)
        points = kind == "skills" and re.search(r"\.roots/skills/%s(\.md)?\b" % re.escape(name), a)
        if not os.path.exists(sp):
            if self.base.get(key) == digest(a):
                self.problems.append("%s: removed from .roots but still active; retire it in both" % key)
                return
            if self.save(kind, name, a, "new"):
                self.base[key] = digest(a)
                if points:
                    self.problems.append("%s: points to a .roots file that did not exist; check its content" % key)
        else:
            s = read(sp)
            fm_a, body_a = split_fm(a)
            fm_s, body_s = split_fm(s)
            if digest(a) == digest(s):
                self.base[key] = digest(a)
            elif points and len(norm(body_a)) < len(norm(body_s)):
                if fm_a and not fm_s:
                    self.save(kind, name, fm_a + "\n" + s.lstrip("\r\n"), "name and description")
            elif self.base.get(key) == digest(s) or lines(s) <= lines(a):
                if self.save(kind, name, a, "changed"):
                    self.base[key] = digest(a)
            elif self.base.get(key) == digest(a):
                self.newer.append(key)
            else:
                self.problems.append("%s: changed in both places; merge by hand, nothing was touched" % key)
        if folder:
            self.companions(name, folder)

    def companions(self, name, folder):
        for root, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
            for f in sorted(files):
                src = os.path.join(root, f)
                rel = os.path.relpath(src, folder)
                if rel == "SKILL.md" or f.startswith(".") or os.path.islink(src):
                    continue
                key = "skills/%s/%s" % (name, rel.replace(os.sep, "/"))
                dst = os.path.join(self.roots, "skills", name, rel)
                if os.path.getsize(src) > MAX_EXTRA:
                    self.problems.append("%s: over 1 MB; not saved" % key)
                    continue
                with open(src, "rb") as fh:
                    data = fh.read()
                h = hashlib.sha256(data).hexdigest()
                if os.path.exists(dst):
                    with open(dst, "rb") as fh:
                        hs = hashlib.sha256(fh.read()).hexdigest()
                    if hs == h:
                        self.base[key] = h
                        continue
                    if self.base.get(key) != hs:
                        if self.base.get(key) == h:
                            self.newer.append(key)
                        else:
                            self.problems.append("%s: changed in both places; nothing was touched" % key)
                        continue
                if SECRET.search(data.decode("utf-8", "replace")):
                    self.problems.append("%s: looks like it contains a key; not saved" % key)
                    continue
                if not self.dry:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    tmp = "%s.tmp%d" % (dst, os.getpid())
                    with open(tmp, "wb") as fh:
                        fh.write(data)
                    os.replace(tmp, dst)
                self.saved.append(key)
                self.base[key] = h

    def codex_agents(self):
        d = os.path.join(self.repo, ".codex", "agents")
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith(".toml") and not os.path.exists(self.store("agents", f[:-5])):
                self.problems.append("agents/%s: only in .codex; write it as .roots/agents/%s.md" % (f[:-5], f[:-5]))

    def uncommitted(self):
        try:
            out = subprocess.run(["git", "status", "--porcelain", "--", ".roots/skills", ".roots/agents"],
                                 cwd=self.repo, capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return []
        return [x[3:] for x in out.stdout.splitlines()] if out.returncode == 0 else []

    def run(self):
        for item in self.active():
            try:
                self.one(*item)
            except OSError as e:
                self.problems.append("%s/%s: %s" % (item[0], item[1], e))
        self.codex_agents()

    def keep(self):
        if self.dry:
            return
        text = json.dumps(self.state, indent=1, sort_keys=True)
        try:
            if read(self.state_path) == text:
                return
        except OSError:
            pass
        write(self.state_path, text)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--hook", action="store_true")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    if not os.path.isdir(os.path.join(a.repo, ".roots")):
        if a.hook:
            return 0
        print("no .roots/ in %s" % a.repo, file=sys.stderr)
        return 2
    f = Forest(a.repo, a.check)
    f.run()
    if not a.hook:
        f.keep()
        verb = "not saved yet" if a.check else "saved in .roots"
        for x in f.saved:
            print("%s: %s" % (verb, x))
        for x in f.problems:
            print("NEEDS A PERSON: %s" % x)
        for x in f.newer:
            print("newer in .roots: %s (activate it)" % x)
        if not (f.saved or f.problems):
            print("every active skill and agent is in .roots")
        return 1 if f.problems or (a.check and f.saved) else 0
    out = []
    if f.saved:
        out.append("saved in .roots: " + ", ".join(f.saved))
    pending = f.uncommitted()
    mark = hashlib.sha256("\n".join(f.problems + pending).encode("utf-8", "replace")).hexdigest()
    if mark != f.state.get("told"):
        f.state["told"] = mark
        out += ["needs a person: " + x for x in f.problems]
        if pending:
            out.append("in .roots but not committed yet: " + ", ".join(pending))
    f.keep()
    if out:
        print("[roots-skills-save] " + "\n  ".join(out))
    return 0


if __name__ == "__main__":
    if "--hook" in sys.argv:
        try:
            main()
        except Exception:  # a hook that breaks is worse than a hook that is missing
            pass
        sys.exit(0)
    sys.exit(main())
