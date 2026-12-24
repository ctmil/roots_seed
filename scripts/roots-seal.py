#!/usr/bin/env python3
"""roots-seal — keep private material in a private repo so that it says nothing if the repo leaks.

  roots-seal.py seal  CLEAR_DIR SEALED_DIR [--names number|keep] [--replace] [--list CODE]
  roots-seal.py open  SEALED_DIR --key FILE --out NEW_DIR
  roots-seal.py check SEALED_DIR [--clear CLEAR_DIR] [--key FILE]

Each file or folder directly inside CLEAR_DIR becomes one package, SEALED_DIR/<name>.tar.age, readable only by the keys
listed in SEALED_DIR/recipients.txt. The cryptography is age's (https://github.com/FiloSottile/age, 1.3 or later); nothing
here is home-made. Only hybrid post-quantum keys are accepted (age1pq1…): ML-KEM-768 (NIST FIPS 203)
together with X25519; the content goes in ChaCha20-Poly1305. What is copied today must still be closed in twenty years.

  age-keygen -pq -o my-key.txt     # each person, on their own machine; the file never leaves it, except for a second copy
  age-keygen -y my-key.txt         # the public half: this line goes in recipients.txt

Sealing needs no secret, so an agent can do it. Opening needs a private key, which an agent is not given by default.
A new or changed recipients.txt is not obeyed by itself: whoever slips a key in there reads all that is sealed from then on. seal
stops, shows the end of each new key, and goes on with --list CODE once the owner of that key has confirmed it.
Names are not sealed. With --names number (default) a package takes only the leading number of "0042-somebody".
Standard library only. Exit 0 fine, 1 something to fix, 2 usage."""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile

STATE = ".roots-seal-state.json"      # beside the clear copy: it has hashes of the clear content, so it never travels
LIST = "recipients.txt"
EXT = ".tar.age"
MARK = "sealed for "                  # inside each package: which list of keys it was sealed for


def stop(message, code=1):
    print("roots-seal: " + message, file=sys.stderr)
    sys.exit(code)


def age():
    return os.environ.get("AGE") or shutil.which("age") or stop("age 1.3 or later is missing (or set AGE)")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    with open(path, "rb") as f:
        return f.read()


def git(folder, *args):
    try:
        return subprocess.run(["git", "-C", folder] + list(args), capture_output=True, text=True)
    except OSError:
        return None


def exposed(folder):
    """Why git could pick up what is in this folder; empty when it cannot."""
    folder = os.path.abspath(folder)
    near = folder
    while not os.path.isdir(near):
        near = os.path.dirname(near)
    inside = git(near, "rev-parse", "--is-inside-work-tree")
    if inside is None or inside.stdout.strip() != "true":
        return ""
    if os.path.isdir(folder) and git(folder, "ls-files", "--", ".").stdout.strip():
        return "git already tracks files in it"
    if git(near, "check-ignore", "-q", os.path.join(folder, "x")).returncode != 0:
        return "git does not ignore it"
    return ""


def save_state(folder, entries, keys=()):
    path = os.path.join(folder, STATE)
    fd = os.open(path + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"packages": entries, "keys": list(keys)}, f)
    os.replace(path + ".tmp", path)


def load_state(folder, part="packages"):
    path = os.path.join(folder, STATE)
    return json.loads(read(path)).get(part) or {} if os.path.exists(path) else {}


def confirm_list(a, before, keys, who):
    """A list that is not the one used here before needs a person's yes: sealing for it cannot be taken back."""
    known = load_state(a.clear, "keys")
    same = sorted(known) == keys if known else bool(before) and all(e.get("who") == who for e in before.values())
    if same or (a.list and len(a.list) >= 12 and who.startswith(a.list)):
        return
    new = [k for k in keys if k not in known]
    stop("%s %s (%d keys). %s\n%s\nAsk the owner of each one, by voice or in person, how "
         "their public key ends; not through the place it came from.\nIf they match: --list %s"
         % (LIST, "changed since the last time here" if known or before else "is new for this folder", len(keys), "New:" if known else "All of them:",
            "\n".join("  ends in " + k[-16:] for k in new) or "  none (somebody was removed)", who[:12]))


def recipients(sealed):
    """The file, its keys, and a digest that names this exact list."""
    path = os.path.join(sealed, LIST)
    if not os.path.isfile(path):
        stop("missing %s: one public key per line (age1pq1…)" % path)
    with open(path, encoding="utf-8") as f:
        keys = [x.strip() for x in f if x.strip() and not x.lstrip().startswith("#")]
    if not keys:
        stop("%s has no keys" % path)
    if any(not k.startswith("age1pq1") for k in keys):
        stop("%s has a key that is not post-quantum (age1pq1…)" % path)
    keys = sorted(set(keys))
    return path, keys, digest("\n".join(keys).encode())


def pack(path, name, who):
    """The same content for the same list always gives the same tar: no dates, no owners."""
    if os.path.islink(path):
        stop("symbolic link, not sealed: %s" % path)
    files = [path]
    if os.path.isdir(path):
        files = []
        for d, dirs, names in os.walk(path):
            for n in dirs + names:
                if os.path.islink(os.path.join(d, n)):
                    stop("symbolic link, not sealed: %s" % os.path.join(d, n))
            files += [os.path.join(d, n) for n in names]
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.PAX_FORMAT, pax_headers={"comment": MARK + who}) as tar:
        for p in sorted(files):
            info = tarfile.TarInfo(name if p == path else name + "/" + os.path.relpath(p, path).replace(os.sep, "/"))
            data = read(p)
            info.size, info.mode = len(data), 0o600
            tar.addfile(info, io.BytesIO(data))
    return out.getvalue()


def unit_name(entry, how):
    if how == "keep":
        return entry
    m = re.match(r"\d+(?=\D|$)", entry)
    return m.group() if m else stop(
        "%r does not start with a number. The name of a package is readable by anybody: "
        "rename it to a number or a code, or accept it with --names keep" % entry)


def seal(a):
    if not os.path.isdir(a.clear):
        stop("no such folder: %s" % a.clear, 2)
    why = exposed(a.clear)
    if why:
        stop("the clear copy could end up in the repo (%s): %s" % (why, a.clear))
    path, keys, who = recipients(a.sealed)
    before = load_state(a.clear)
    units = {}
    for entry in sorted(os.listdir(a.clear)):
        if entry == STATE:
            continue
        name = unit_name(entry, a.names)
        if name in units:
            stop("two entries for package %s: %s and %s" % (name, units[name], entry))
        units[name] = entry
    confirm_list(a, before, keys, who)
    # A package that is not the one this machine left there is somebody else's work: sealing over it would lose it.
    foreign = [n for n in units if os.path.exists(os.path.join(a.sealed, n + EXT))
               and digest(read(os.path.join(a.sealed, n + EXT))) != before.get(n, {}).get("sealed")]
    if foreign and not a.replace:
        stop("sealed somewhere else since the last time here: %s. Open them and compare; --replace seals over them"
             % ", ".join(foreign))
    after, done = dict(before), 0
    try:
        for name, entry in units.items():
            target = os.path.join(a.sealed, name + EXT)
            data = pack(os.path.join(a.clear, entry), entry, who)
            old = before.get(name, {})
            if name not in foreign and os.path.exists(target) and old.get("clear") == digest(data):
                continue
            p = subprocess.run([age(), "-R", path, "-o", target + ".tmp"], input=data, stderr=subprocess.PIPE)
            if p.returncode:
                if os.path.exists(target + ".tmp"):
                    os.remove(target + ".tmp")
                stop("age could not seal %s: %s" % (name, p.stderr.decode(errors="replace").strip()))
            os.replace(target + ".tmp", target)
            after[name] = {"clear": digest(data), "sealed": digest(read(target)), "who": who}
            done += 1
    finally:
        save_state(a.clear, after, keys)
    extra = sorted(f[:-len(EXT)] for f in os.listdir(a.sealed) if f.endswith(EXT) and f[:-len(EXT)] not in units)
    print("%d packages, %d sealed now, %d keys" % (len(units), done, len(keys)))
    if extra:
        print("sealed without a clear copy here (kept): " + ", ".join(extra))


def sealed_for(tar_bytes):
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        mark = tar.pax_headers.get("comment", "")
    return mark[len(MARK):] if mark.startswith(MARK) else None


def unseal(package, key):
    return subprocess.run([age(), "-d", "-i", key, package], capture_output=True)


def packages(sealed):
    if not os.path.isdir(sealed):
        stop("no such folder: %s" % sealed, 2)
    return sorted(f for f in os.listdir(sealed) if f.endswith(EXT))


def open_all(a):
    found = packages(a.sealed)
    if os.path.exists(a.out) and (not os.path.isdir(a.out) or os.listdir(a.out)):
        stop("%s already has something: open into a new folder and compare" % a.out)
    why = exposed(a.out)
    if why:
        stop("what is opened could end up in the repo (%s): %s" % (why, a.out))
    os.makedirs(a.out, mode=0o700, exist_ok=True)
    failed, state = [], {}
    for f in found:
        p = unseal(os.path.join(a.sealed, f), a.key)
        if p.returncode:
            failed.append(f)
            continue
        with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tar:
            tar.extractall(a.out, filter="data")
        state[f[:-len(EXT)]] = {"clear": digest(p.stdout), "sealed": digest(read(os.path.join(a.sealed, f))),
                                "who": sealed_for(p.stdout)}
    save_state(a.out, state)          # so this folder can be edited and sealed back from here
    print("%d of %d packages opened" % (len(found) - len(failed), len(found)))
    if failed:
        stop("not opened (another key, or altered): " + ", ".join(failed))


def check(a):
    found, bad, warn = packages(a.sealed), [], []
    _path, keys, who = recipients(a.sealed)
    state = load_state(a.clear) if a.clear and os.path.isdir(a.clear) else {}
    other_list = "sealed for another list of keys, seal again: "
    if len(keys) < 2:
        warn.append("only one key: if it is lost, nothing opens")
    for f in sorted(os.listdir(a.sealed)):
        path = os.path.join(a.sealed, f)
        if f in (LIST, "README.md", ".gitattributes"):
            continue
        if not f.endswith(EXT) or os.path.isdir(path):
            bad.append("not sealed: " + f)
            continue
        head = read(path)[:65536].split(b"\n---")[0].split(b"\n")
        stanzas = [x for x in head if x.startswith(b"-> ")]
        if head[0] != b"age-encryption.org/v1" or not stanzas:
            bad.append("not an age file: " + f)
        elif any(not x.startswith(b"-> mlkem768x25519 ") for x in stanzas if not re.match(rb"-> \S*-grease", x)):
            bad.append("sealed for a key that is not post-quantum: " + f)
        elif sum(x.startswith(b"-> mlkem768x25519 ") for x in stanzas) != len(keys):
            bad.append("sealed for %d keys, the list has %d, seal again: %s"
                       % (sum(x.startswith(b"-> mlkem768x25519 ") for x in stanzas), len(keys), f))
        elif a.key:
            p = unseal(path, a.key)
            if p.returncode:
                bad.append("does not open with this key: " + f)
            elif sealed_for(p.stdout) != who:
                bad.append(other_list + f)
        elif state.get(f[:-len(EXT)], {}).get("sealed") == digest(read(path)) and state[f[:-len(EXT)]].get("who") != who:
            bad.append(other_list + f)
    if a.clear:
        why = exposed(a.clear)
        if why:
            bad.append("the clear copy could end up in the repo (%s): %s" % (why, a.clear))
    for w in warn:
        print("warning: " + w)
    for b in bad:
        print("problem: " + b)
    print("%d packages, %d keys, %d problems%s" % (len(found), len(keys), len(bad), "" if a.key else " (no --key: opening not tried, and only the number of keys compared where --clear has no record)"))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    s = sub.add_parser("seal")
    s.add_argument("clear")
    s.add_argument("sealed")
    s.add_argument("--names", choices=["number", "keep"], default="number")
    s.add_argument("--replace", action="store_true")
    s.add_argument("--list", metavar="CODE", help="the list of keys was confirmed with its people")
    o = sub.add_parser("open")
    o.add_argument("sealed")
    o.add_argument("--key", required=True)
    o.add_argument("--out", required=True)
    c = sub.add_parser("check")
    c.add_argument("sealed")
    c.add_argument("--clear")
    c.add_argument("--key")
    a = ap.parse_args()
    return {"seal": seal, "open": open_all, "check": check}[a.do](a) or 0


if __name__ == "__main__":
    sys.exit(main())
