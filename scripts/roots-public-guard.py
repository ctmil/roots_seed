#!/usr/bin/env python3
"""roots-public-guard.py -- roots may show above ground, but on purpose and with nothing private in them.

`.roots/` is inner process: plans, diagnoses, who asked for what. In an old tree some roots are visible,
and that is fine: they show how it grew. Two things are not fine: that they carry PRIVATE information, and
that they show without anybody having decided it. In a PUBLIC repository whatever is pushed is readable by
anyone and stays in forks and clones: deleting it later does not bring it back. So this runs BEFORE the push.

  roots-public-guard.py --install            install it as this repo's pre-push hook
  roots-public-guard.py --audit [REF]        what is already exposed at REF (default HEAD); read-only
  roots-public-guard.py --visibility         is this repo's remote public?

1. NOTHING PRIVATE, ever, wherever it is. Private names (clients, people, projects) and keys stop the push
   in any file, commit message or branch name; e-mails and IP addresses, in `.roots/` files. The names are
   read, one per line, from a file that must never be committed:
   `git config roots.privateNames /path/to/file` (if you have none, a file with the single line `none`).
   Better still, let that file be the table of `roots-pseudonyms.py`: names become codes that only your own
   forest can read back.
2. VISIBLE ON PURPOSE. These parts of `.roots/` face outward and may always go:
     _meta.json  roots_seed.md  context.md  docs/  folios/  skills/  agents/  hooks/  journal/changelog.md
   The rest (tasks/ design/ debug/ journal/ ...) goes when somebody chose to show it and wrote it down in
   `.roots/_meta.json`:  "visible_roots": ["design/", "tasks/"]   (or ["*"] for all of them).
   state/ and workbench/ have to be named one by one: `*` does not include them.

3. NOTHING SEALED, by default. A package made with `roots-seal.py` belongs in a private repo. A person may decide otherwise:
   `"sealed_in_public": true` in `_meta.json`. The clear copy of something sealed never goes.

STRICT, for whoever needs more: `git config roots.privacy strict` (this person, this machine) or
"privacy": "strict" in `_meta.json` (everybody who works in the repo). Either one is enough and neither can
lower the other. Then: every push is checked, private repos too; the list of names is required; `scrub-ok`
"visible_roots" and "sealed_in_public" are not accepted; e-mails and IP addresses stop the push in any file.

Before publishing, `roots-pseudonyms.py clean` shows what it would clean in the whole repo.

Public or not is asked to the server itself: if the repo can be read with no credentials, it is public.
`"visibility": "public"` in `_meta.json` forces the check. A mark `scrub-ok` on a line accepts an
e-mail or an address a person has read; it never accepts a private name or a key.

Only NEW commits are checked, so a repo with an old problem can still ship a fix; use --audit for the
old. It is a net, not a proof: it cannot recognise a client described without being named.
Standard library only. Windows, macOS, Linux.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

ALLOWED = ("_meta.json", "roots_seed.md", "context.md", "docs/", "folios/", "skills/", "agents/",
           "hooks/", "journal/changelog.md")
FOLDERS = ("docs", "folios", "skills", "agents", "hooks", "journal", "tasks", "state", "debug", "design",
           "collective", "workbench", "evidence")
NEVER_BY_STAR = ("state/", "workbench/")
ZERO = re.compile(r"^0+$")
KEY = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bsk-[A-Za-z0-9_\-]{20,}|\bgh[pousr]_[A-Za-z0-9]{20,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{20,}|\bAKIA[0-9A-Z]{16}\b|\bxox[abpr]-[A-Za-z0-9\-]{10,}"
    r"|\bAGE-SECRET-KEY-(?:PQ-)?1[0-9A-Z]{20,}"
    r"|\bAPP_USR-(?=[\w\-]*[a-f])\d{6,}-[\w\-]{20,}|\bTG-[0-9a-f]{20,}-\d+")
MAIL = re.compile(r"\b[\w.+-]+(?:@|%40)(?!example\.|users\.noreply)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b", re.I)
ADDR = re.compile(r"\b(?!127\.|0\.0\.0\.0|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.)(?:\d{1,3}\.){3}\d{1,3}\b")
# An Odoo module version has the same shape as an address: 16.0.26.103 (series . 0 . year . build). It is told
# apart by that shape; 10.0.0.5 still counts as an address.
VERSION = re.compile(r"^(?:[89]|1[0-9]|2[0-9])\.[01]\.2[0-9]\.")


def has_address(line):
    for m in ADDR.finditer(line):
        parts = m.group().split(".")
        if all(int(p) <= 255 for p in parts) and not VERSION.match(m.group()) \
                and not re.search(r"[0-9]\.$", line[:m.start()]) and not re.match(r"\.[0-9]", line[m.end():]):
            return True
    return False


SEAL_STATE = ".roots-seal-state.json"      # roots-seal.py leaves it beside the clear copy, never beside the sealed one
SEALED = b"age-encryption.org/v1\n"

NO_LIST = "no list of private names (git config roots.privateNames FILE): names are NOT being checked"


def git(*args, **kw):
    p = subprocess.run(["git"] + list(args), capture_output=True, **kw)
    if p.returncode:
        raise RuntimeError("git %s: %s" % (args[0], p.stderr.decode("utf-8", "replace").strip()[:200]))
    return p.stdout.decode("utf-8", "replace")


def config(name):
    p = subprocess.run(["git", "config", "--get", name], capture_output=True, text=True)
    return p.stdout.strip()


def https(url):
    m = re.match(r"^(?:ssh://)?(?:[^@/]+@)?([^:/]+)(?::\d+/|[:/])(.+)$", url)
    if url.startswith("https://") or url.startswith("http://"):
        return re.sub(r"^(https?://)[^@/]*@", r"\1", url)
    return "https://%s/%s" % (m.group(1), m.group(2)) if m and not os.path.exists(url) else None


def is_public(url):
    """True, False, or None when the server could not be asked."""
    web = https(url)
    if not web:
        return False                       # a path on this disk is not a publication
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ASKPASS="true", SSH_ASKPASS="true", GCM_INTERACTIVE="never")
    try:
        with tempfile.TemporaryDirectory() as d:   # outside the repo: its own config may carry a token
            env["HOME"] = env["XDG_CONFIG_HOME"] = d
            p = subprocess.run(["git", "-c", "credential.helper=", "ls-remote", web, "HEAD"], cwd=d, env=env,
                               capture_output=True, text=True, timeout=25, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    if p.returncode == 0:
        return True
    e = p.stderr.lower()
    denied = ("could not read", "authentication", "not found", "403", "401", "terminal prompts disabled")
    return False if any(x in e for x in denied) else None


def name_pattern(names):
    """Spaces, _ and - are the same; upper and lower case too, unless the name starts with `=`."""
    parts = []
    for n in sorted(names, key=len, reverse=True):
        exact, n = n.startswith("="), n.lstrip("=")
        p = r"[\s_-]*".join(re.escape(w) for w in re.split(r"[\s_-]+", n))
        parts.append(p if exact else "(?i:%s)" % p)
    return re.compile(r"(?<![A-Za-z0-9])(?:%s)(?![A-Za-z0-9])" % "|".join(parts))


def private_names():
    path = config("roots.privateNames")
    if not path:
        return None, NO_LIST
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            text = f.read()
        if text.lstrip().startswith("{"):          # the table of roots-pseudonyms.py: code -> [names]
            names = [n for have in json.loads(text).values() for n in have]
        else:
            names = [x.strip() for x in text.split("\n") if x.strip() and not x.startswith("#")]
    except (OSError, ValueError, AttributeError) as e:
        raise RuntimeError("cannot read the list of private names: %s" % e)
    if not names:
        return None, NO_LIST
    if [n.lower() for n in names] == ["none"]:
        return None, None
    return name_pattern(names), None


def below(path):
    """Path inside its .roots/, or None. A per-module folder (`.roots/<module>/tasks/`) is skipped."""
    parts = path.split("/")
    if ".roots" not in parts:
        return None
    rest = parts[parts.index(".roots") + 1:]
    if len(rest) > 1 and rest[0] not in FOLDERS:
        rest = rest[1:]
    return "/".join(rest)


def allowed(rel, extra):
    if "*" in extra and not rel.startswith(NEVER_BY_STAR):
        return True
    return any(rel == a or (a.endswith("/") and rel.startswith(a)) for a in ALLOWED + tuple(extra))


def visible(ref):
    v = meta(ref).get("visible_roots", [])
    return [str(x) for x in v] if isinstance(v, list) else []


def meta(ref):
    try:
        m = json.loads(git("show", "%s:.roots/_meta.json" % ref))
        return m if isinstance(m, dict) else {}
    except (RuntimeError, ValueError):
        return {}


def strict(ref):
    return config("roots.privacy") == "strict" or meta(ref).get("privacy") == "strict"


def look(text, inner, names, hard=False):
    """Reasons to stop. Never repeats the value found: the output may be shared."""
    out = []
    for i, line in enumerate(text.split("\n"), 1):
        if KEY.search(line):
            out.append((i, "a key"))
        if names and names.search(line):
            out.append((i, "a private name"))
        if hard or (inner and "scrub-ok" not in line):
            if MAIL.search(line):
                out.append((i, "an e-mail address"))
            if has_address(line):
                out.append((i, "an IP address"))
    return out


def about_sealed(path, data, accepted):
    """What roots-seal.py makes must not reach a public repo: neither what is sealed nor, much less, its clear copy."""
    if path.split("/")[-1] == SEAL_STATE:
        return "the clear copy of something sealed is in this folder"
    if data.startswith(SEALED) and not accepted:
        return "a sealed package: in public it is copied forever, waiting for a lost key"
    return None


def tell(where, hits):
    return ["%s:%d  %s" % (where, i, what) for i, what in hits[:5]] + (
        ["%s  ...and %d more" % (where, len(hits) - 5)] if len(hits) > 5 else [])


def check_commit(sha, names, extra, unlisted, hard=False, sealed_ok=False):
    bad = []
    who = sha[:9]
    bad += tell("commit %s, message" % who, look(git("show", "-s", "--format=%B", sha), False, names))
    raw = git("diff-tree", "-r", "-m", "--root", "--no-commit-id", "--no-renames", "--diff-filter=d", "-z", sha)
    parts = raw.split("\0")
    seen = set()
    for info, path in zip(parts[0::2], parts[1::2]):
        fields = info.lstrip(":").split()
        blob = fields[3]
        if (blob, path) in seen or fields[1] == "160000":
            continue
        seen.add((blob, path))
        rel = below(path)
        if rel is not None and not allowed(rel, ()) and allowed(rel, extra) and unlisted:
            bad.append("commit %s, %s  declared visible, but %s" % (who, path, NO_LIST))
        if rel is not None and not allowed(rel, extra):
            bad.append("commit %s, %s  inner process, and nobody declared it visible" % (who, path))
            continue
        if names and names.search(path):
            bad.append("commit %s, a file  its name carries a private name" % who)
        data = subprocess.run(["git", "cat-file", "blob", blob], capture_output=True).stdout
        why = about_sealed(path, data, sealed_ok)
        if why:
            bad.append("commit %s, %s  %s" % (who, "a file" if names and names.search(path) else path, why))
        if b"\0" in data[:8000]:
            continue
        text = data.decode("utf-8", "replace")
        if rel is None:      # code: only the lines this commit adds
            diff = git("show", "--format=", "-m", "--unified=0", "--no-renames", sha, "--", ":(literal)" + path)
            text = "\n".join(x[1:] for x in diff.split("\n") if x.startswith("+") and not x.startswith("+++"))
        shown = "a file" if names and names.search(path) else path
        bad += tell("commit %s, %s" % (who, shown), look(text, rel is not None, names, hard))
    return bad


def pre_push(remote, url, stream):
    updates = [x.split() for x in stream if x.strip()]
    updates = [u for u in updates if len(u) == 4 and not ZERO.match(u[1])]
    if not updates:
        return 0
    hard = any(strict(u[1]) for u in updates)
    declared = hard or any(meta(u[1]).get("visibility") == "public" for u in updates)
    public = True if declared else is_public(url)
    if public is False:
        return 0
    names, warning = private_names()
    bad, done = [], set()
    if hard and warning:
        bad.append("strict: " + warning)
    known = set(git("for-each-ref", "--format=%(objectname)", "refs/remotes/%s" % remote).split())
    for local, sha, target, old in updates:
        if names and names.search(target):
            bad.append("a branch  its name carries a private name")
        have = ["^" + k for k in known]
        if not ZERO.match(old):
            if subprocess.run(["git", "cat-file", "-e", old + "^{commit}"], capture_output=True).returncode == 0:
                have.append("^" + old)
        extra = [] if hard else visible(sha)
        sealed_ok = not hard and meta(sha).get("sealed_in_public") is True
        new = git("rev-list", "--stdin", input="\n".join([sha] + have).encode()).split()
        for c in new:
            if c not in done:
                done.add(c)
                bad += check_commit(c, names, extra, warning is not None, hard, sealed_ok)
    if warning:
        print("roots-public-guard: " + warning, file=sys.stderr)
    if not bad:
        return 0
    print("\nSTOPPED: %s, and this cannot be taken back once it is out.\n" % (
        "STRICT privacy" if hard else "this repo is PUBLIC" if public else "could not tell whether this repo is public (treated as public)"),
        file=sys.stderr)
    for x in bad[:40]:
        print("  " + x, file=sys.stderr)
    if len(bad) > 40:
        print("  ...and %d more" % (len(bad) - 40), file=sys.stderr)
    print("\nPrivate information: take it out, or turn names into codes (roots-pseudonyms.py hide FILE). Do it in the commits"
          "\nthemselves: a later commit that deletes it still publishes the earlier one."
          "\nInner process with nothing private in it: read it as a stranger would and, if you want it seen,"
          "\nadd its folder to \"visible_roots\" in .roots/_meta.json.", file=sys.stderr)
    return 1


def audit(ref):
    names, warning = private_names()
    hard = strict(ref)
    extra = [] if hard else visible(ref)
    bad = []
    for entry in git("ls-tree", "-r", "-z", ref).split("\0"):
        if not entry:
            continue
        info, path = entry.split("\t", 1)
        mode, kind, blob = info.split()
        if kind != "blob":
            continue
        rel = below(path)
        if rel is not None and not allowed(rel, extra):
            bad.append("%s  inner process, not declared visible" % path)
        data = subprocess.run(["git", "cat-file", "blob", blob], capture_output=True).stdout
        why = about_sealed(path, data, not hard and meta(ref).get("sealed_in_public") is True)
        if why:
            bad.append("%s  %s" % (path, why))
        if b"\0" not in data[:8000]:
            bad += tell(path, look(data.decode("utf-8", "replace"), rel is not None, names, hard))
    if warning:
        print(warning, file=sys.stderr)
    print("\n".join(bad) if bad else "nothing found at %s" % ref)
    return 1 if bad else 0


def install():
    hooks = git("rev-parse", "--git-path", "hooks").strip()
    os.makedirs(hooks, exist_ok=True)
    dst = os.path.join(hooks, "pre-push")
    if os.path.exists(dst):
        with open(dst, encoding="utf-8", errors="replace") as f:
            if "roots-public-guard" not in f.read():
                print("this repo already has a pre-push hook; add this script to it by hand:\n  %s" % dst)
                return 1
    # A copy, not a link: the hook has to keep working when the branch that brought it is gone.
    with open(os.path.abspath(__file__), encoding="utf-8") as f:
        code = f.read()
    with open(os.path.join(hooks, "roots-public-guard.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(code)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write('#!/bin/sh\n# roots-public-guard: roots show on purpose, and with nothing private in them\n'
                'd=$(dirname "$0")\nfor p in python3 python; do\n'
                '  command -v $p >/dev/null 2>&1 && exec $p "$d/roots-public-guard.py" --pre-push "$1" "$2"\ndone\n'
                'echo "roots-public-guard: python not found, push stopped" >&2\nexit 1\n')
    os.chmod(dst, 0o755)
    print("installed: %s" % dst)
    _, warning = private_names()
    if warning:
        print(warning)
    return 0


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--install", action="store_true")
    g.add_argument("--audit", nargs="?", const="HEAD", metavar="REF")
    g.add_argument("--visibility", nargs="?", const="origin", metavar="REMOTE")
    g.add_argument("--pre-push", nargs=2, metavar=("REMOTE", "URL"), help=argparse.SUPPRESS)
    a = ap.parse_args()
    try:
        if a.install:
            return install()
        if a.audit:
            return audit(a.audit)
        if a.visibility:
            v = is_public(git("remote", "get-url", "--push", a.visibility).strip())
            print({True: "public", False: "private", None: "unknown"}[v])
            return 0
        return pre_push(a.pre_push[0], a.pre_push[1], sys.stdin)
    except RuntimeError as e:              # when it cannot check, it does not let through
        print("roots-public-guard: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
