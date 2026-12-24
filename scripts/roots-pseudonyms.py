#!/usr/bin/env python3
"""roots-pseudonyms.py -- a public root says what happened; only its own forest knows to whom.

PSEUDONYMISATION: every private name is replaced by a code (`client-k7qdm`) and the table that translates
it stays in a private place. Whoever reads the public repo follows the reasoning; whoever has the table
reads it with the real names. It is neither anonymising (nobody could go back) nor encrypting the text
(nobody outside could read any of it).

  roots-pseudonyms.py add client "Acme Tools" acme.com     a new code (or more aliases for a known name)
  roots-pseudonyms.py hide FILE...                          real names -> codes, in the file
  roots-pseudonyms.py read FILE                             codes -> real names, on screen only
  roots-pseudonyms.py code "Acme Tools"                     which code it has
  roots-pseudonyms.py clean [--apply]                       the whole repo, before publishing it

`clean` goes over every file git follows: names become codes, and in `.roots/` e-mails and IP addresses
become `<e-mail>` and `<address>`. Without --apply it only says what it would change. It does NOT touch keys
(a key that was written down has to be revoked, not hidden), file names, or commits already made: it lists
the first two, and history is a separate decision.

The table is the file named by `git config roots.privateNames` (or --table): JSON, code -> [name, aliases].
`roots-public-guard.py` reads the same file, so a name in the table can no longer be pushed to a public repo.
An alias starting with `=` must match upper and lower case (for names that are also ordinary words).

Codes are random on purpose: a hash of the name can be undone by trying names. And a code hides WHO, not
the rest: an account number, a date plus an amount, or a very particular story may still identify somebody.
Leave out what the reader does not need. Standard library only.
"""
import argparse
import importlib.util
import json
import os
import re
import secrets
import sys

LETTERS = "bcdfghjkmnpqrstvwxz23456789"
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("guard", os.path.join(HERE, "roots-public-guard.py"))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        table = json.load(f)
    if not isinstance(table, dict):
        raise RuntimeError("%s is not a table of codes" % path)
    return table


def store(path, table):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(table, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def add(table, kind, names):
    if not re.match(r"^[a-z]+$", kind):
        raise RuntimeError("the kind is one lower-case word: client, person, project...")
    known = {c for c, have in table.items() for h in have for n in names if h.lower() == n.lower()}
    if len(known) > 1:
        raise RuntimeError("those names already belong to different codes: %s" % ", ".join(sorted(known)))
    code = known.pop() if known else None
    while code is None:
        new = kind + "-" + "".join(secrets.choice(LETTERS) for _ in range(5))
        code = new if new not in table else None
    have = table.setdefault(code, [])
    have += [n for n in names if n.lower() not in {h.lower() for h in have}]
    return code


def hide(text, table):
    pairs = [(n, c) for c, names in table.items() for n in names]
    for name, code in sorted(pairs, key=lambda x: -len(x[0])):
        text = guard.name_pattern([name]).sub(code, text)
    return text


def clean(table, apply):
    top = guard.git("rev-parse", "--show-toplevel").strip()
    changed, person = [], []
    pattern = guard.name_pattern([n for names in table.values() for n in names]) if table else None
    for path in guard.git("-C", top, "ls-files", "-z").split("\0"):
        full = os.path.join(top, path)
        if not path or os.path.islink(full) or not os.path.isfile(full):
            continue
        if pattern and pattern.search(path):
            person.append("%s: the file NAME carries a private name" % path)
        with open(full, "rb") as f:
            data = f.read()
        try:
            before = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if "\0" in before:
            continue
        if guard.KEY.search(before):
            person.append("%s: a key; revoke it, then take it out" % path)
        after = hide(before, table) if pattern and pattern.search(before) else before
        if guard.below(path) is not None:
            hard = guard.config("roots.privacy") == "strict"
            after = "\n".join(x if "scrub-ok" in x and not hard else
                              guard.ADDR.sub("<address>", guard.MAIL.sub("<e-mail>", x)) for x in after.split("\n"))
        if after != before:
            changed.append(path)
            if apply:
                with open(full, "w", encoding="utf-8", newline="") as f:
                    f.write(after)
    for x in changed:
        print("%s: %s" % ("cleaned" if apply else "would clean", x))
    for x in person:
        print("NEEDS A PERSON: %s" % x)
    if changed:
        print("Read the result whole before publishing it, and run the tests: a name may also be part of the code."
              if apply else "Nothing was changed. Run it again with --apply.")
    if not changed and not person:
        print("nothing to clean")
    return 1 if person or (changed and not apply) else 0


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--table", default=guard.config("roots.privateNames"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("kind")
    p.add_argument("names", nargs="+")
    p = sub.add_parser("hide")
    p.add_argument("files", nargs="+")
    p = sub.add_parser("read")
    p.add_argument("file")
    p = sub.add_parser("code")
    p.add_argument("name")
    p = sub.add_parser("clean")
    p.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if not a.table:
        print("say where the private table is: git config roots.privateNames FILE", file=sys.stderr)
        return 2
    path = os.path.expanduser(a.table)
    try:
        table = load(path)
        if a.cmd == "add":
            print(add(table, a.kind, a.names))
            store(path, table)
        elif a.cmd == "clean":
            return clean(table, a.apply)
        elif a.cmd == "code":
            found = [c for c, names in table.items() if a.name.lower() in {n.lstrip("=").lower() for n in names}]
            print(found[0] if found else "no code yet")
            return 0 if found else 1
        elif a.cmd == "read":
            with open(a.file, encoding="utf-8") as f:
                text = f.read()
            for code, names in table.items():
                text = re.sub(r"\b%s\b" % re.escape(code), lambda m, n=names[0].lstrip("="): n, text)
            sys.stdout.write(text)
        else:
            for name in a.files:
                with open(name, encoding="utf-8", newline="") as f:
                    before = f.read()
                after = hide(before, table)
                if after != before:
                    with open(name, "w", encoding="utf-8", newline="") as f:
                        f.write(after)
                print("%s: %s" % (name, "changed; read it whole before publishing" if after != before else "no known names"))
    except (OSError, ValueError, RuntimeError) as e:
        print("roots-pseudonyms: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
