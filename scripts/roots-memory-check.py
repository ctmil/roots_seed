#!/usr/bin/env python3
"""roots-memory-check — does the memory index still FIT, and did anyone rewrite a memory the human pinned?

WHY THIS EXISTS. The delivery layer (1.19) says a memory that is not delivered does not exist. There
is a second way to fail it that no hook catches: the memory INDEX — the one file a harness loads on
every session so the agent knows what memory exists — has a load budget, and when it outgrows it the
harness cuts it at a whole line and loads the head. Nothing fails. The tail is simply never read, and
it is the NEWEST tail if entries are appended (or the oldest, if prepended): either way a block of
memory stops arriving while everything still looks written down. Measured on one live forest: an
index of 271 lines / 65.6 KB of which the harness loaded 125 — 146 entries, written and committed,
delivered to nobody.

THE BUDGET IS IN CHARACTERS, NOT BYTES. In the measured harness the cut fell where the cumulative
CHARACTER count of the loaded lines (joined by newlines) would pass 25,000. Counting bytes puts the
cut in the wrong place as soon as the index has accents or emoji (the same 125 lines are 24,969
characters and 26,023 UTF-8 bytes). The defaults below are the ones measured there; another harness
has other numbers — pass them.

PROVENANCE AND THE HUMAN LOCK. A memory written by an agent on its own initiative and a rule the
human dictated look identical on disk, and an agent that "improves" its memory will happily rewrite
both. Two optional front-matter keys make the difference visible (they may sit at the top level or
inside a `metadata:` block — this tool reads them at any indent):

    origin: human | asked | unasked   # dictated by the human · written by an agent when asked ·
                                       # written by an agent on its own initiative
    lock: human                        # pinned: no agent rewrites it; changing it = ask the human
    lock_hash: sha256:<12 hex>         # written by --stamp; lets a NON-git memory dir detect edits

A locked file is checked three ways, best evidence first: its body against `lock_hash` (works
anywhere), uncommitted changes in git, and commits that touched it in the last --since days (listed
for a human to judge — the human may have made them).

IT WARNS, IT NEVER BLOCKS (delivery-layer invariant 1). Exit 0 whatever it finds; 2 only on a usage
error. It reads files and runs read-only git queries. The ONLY write is `--stamp`, which a human runs
on purpose to pin a file.

  roots-memory-check.py --index MEMORY.md [--dir MEMORY_DIR]... [--json]
  roots-memory-check.py --claude                 # the Claude Code auto-memory of the current dir
  roots-memory-check.py --hook                   # session hook: silent while healthy, one warning from --warn-pct on
  roots-memory-check.py --stamp FILE             # human: pin FILE (adds lock: human + lock_hash)
  options: --max-chars 25000 --max-lines 200 --entry-chars 200 --top 10 --since 30
"""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile

# Windows consoles are cp1252: without this the first emoji kills the report half way.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, OSError, ValueError):
        pass

DEF = {"max_chars": 25000, "max_lines": 200, "entry_chars": 200, "top": 10, "since": 30, "warn_pct": 90}
ORIGINS = ("human", "asked", "unasked")


# ---------------------------------------------------------------- index budget

def units(s):
    """Length as the harness counts it: UTF-16 code units, so most emoji are TWO. Counting Python
    characters said 25,720 where the harness said 25.2 KB (25,796): the check called healthy an index
    that was already losing its tail."""
    return len(s.encode("utf-16-le", "surrogatepass")) // 2

def index_budget(path, max_chars, max_lines, entry_chars, top):
    """Simulate the harness: load whole lines while lines <= max_lines and the cumulative characters
    of the loaded lines, joined by '\\n', stay <= max_chars. Returns the first line NOT loaded."""
    text = open(path, encoding="utf-8").read()
    lines = text.split("\n")
    if lines and lines[-1] == "":          # a trailing newline is not a line
        lines.pop()
    loaded, chars = 0, 0
    for i, ln in enumerate(lines):
        nxt = chars + units(ln) + (1 if i else 0)
        if loaded + 1 > max_lines or nxt > max_chars:
            break
        loaded, chars = loaded + 1, nxt
    entries = [(n + 1, units(ln), ln) for n, ln in enumerate(lines) if ln.lstrip().startswith(("-", "*"))]
    long_ = [e for e in entries if e[1] > entry_chars]
    lost = [e for e in entries if e[0] > loaded]
    return {
        "path": path, "lines": len(lines), "chars": units(text), "bytes": len(text.encode("utf-8")),
        "loaded_lines": loaded, "loaded_chars": chars, "cut_at_line": loaded + 1 if loaded < len(lines) else None,
        "budget": {"max_chars": max_chars, "max_lines": max_lines, "entry_chars": entry_chars},
        "entries": len(entries), "entries_not_delivered": len(lost), "entries_over_entry_chars": len(long_),
        "longest": [{"line": n, "chars": c, "text": t.strip()[:120]} for n, c, t in
                    sorted(entries, key=lambda e: -e[1])[:top]],
    }


# ---------------------------------------------------------------- front-matter

def split_front_matter(text):
    """Return (front_matter_lines, body). Only a block that OPENS the file counts."""
    t = text.replace("\r\n", "\n")
    if not t.startswith("---\n"):
        return [], t
    end = t.find("\n---", 4)
    if end < 0:
        return [], t
    fm = t[4:end].split("\n")
    body = t[end + 4:]
    return fm, body.lstrip("\n")

def fm_get(fm, key):
    rx = re.compile(r"^\s*" + re.escape(key) + r"\s*:\s*(.*?)\s*$")
    for ln in fm:
        m = rx.match(ln)
        if m:
            return m.group(1).strip().strip("'\"")
    return None

def body_hash(body):
    norm = "\n".join(l.rstrip() for l in body.replace("\r\n", "\n").split("\n")).strip("\n")
    return "sha256:" + hashlib.sha256(norm.encode("utf-8")).hexdigest()[:12]

def git(cwd, *a):
    r = subprocess.run(("git", "-C", cwd) + a, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None

def provenance(dirs, since):
    files, dist, locked = [], {o: 0 for o in ORIGINS}, []
    dist["unset"], dist["other"] = 0, 0
    for d in dirs:
        for root, subdirs, names in os.walk(d):
            subdirs[:] = [s for s in subdirs if not s.startswith(".") and s not in ("workbench", "leaves")]
            for n in sorted(names):
                if n.endswith(".md") and n != "MEMORY.md":
                    files.append(os.path.join(root, n))
    for f in files:
        try:
            fm, body = split_front_matter(open(f, encoding="utf-8").read())
        except (OSError, UnicodeDecodeError):
            continue
        o = (fm_get(fm, "origin") or "").lower()
        dist[o if o in ORIGINS else ("unset" if not o else "other")] += 1
        if (fm_get(fm, "lock") or "").lower() != "human":
            continue
        rec = {"file": f, "findings": []}
        want = fm_get(fm, "lock_hash")
        if want:
            got = body_hash(body)
            if got != want:
                rec["findings"].append(f"body changed since it was locked ({want} -> {got})")
        d = os.path.dirname(os.path.abspath(f))
        if git(d, "rev-parse", "--is-inside-work-tree") == "true":
            if git(d, "status", "--porcelain", "--", os.path.basename(f)):
                rec["findings"].append("uncommitted changes")
            log = git(d, "log", f"--since={since}.days", "--format=%h %an %ad %s", "--date=short",
                      "--", os.path.basename(f))
            if log:
                rec["commits"] = log.split("\n")
        elif not want:
            rec["findings"].append("UNVERIFIABLE: not in git and no lock_hash (run --stamp)")
        locked.append(rec)
    return {"files": len(files), "origin": dist, "locked": locked}


# ---------------------------------------------------------------- stamp (the one write, by a human)

def stamp(path):
    text = open(path, encoding="utf-8").read()
    fm, body = split_front_matter(text)
    h = body_hash(body)
    if not fm:
        new_fm = ["lock: human", f"lock_hash: {h}"]
    else:
        new_fm = [l for l in fm if not re.match(r"^\s*(lock|lock_hash)\s*:", l)]
        meta = next((i for i, l in enumerate(new_fm) if re.match(r"^metadata\s*:\s*$", l)), None)
        if meta is not None:   # keep harness schemas happy: nest beside `type:` when a metadata block exists
            j = meta + 1
            while j < len(new_fm) and new_fm[j].startswith((" ", "\t")):
                j += 1
            new_fm[j:j] = ["  lock: human", f"  lock_hash: {h}"]
        else:
            new_fm += ["lock: human", f"lock_hash: {h}"]
    out = "---\n" + "\n".join(new_fm) + "\n---\n\n" + body
    open(path, "w", encoding="utf-8").write(out)
    print(f"locked {path}  ({h})")


# ---------------------------------------------------------------- main

def claude_memory_dir(cwd):
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(cwd))
    return os.path.join(os.path.expanduser("~"), ".claude", "projects", slug, "memory")

def hook(max_chars, max_lines, entry_chars, warn_pct):
    """Session hook. Reads the harness JSON on stdin; prints only when the index is near its budget or
    over it, once per session and level. Any failure is silent: a memory check must never stop a turn."""
    try:
        ev = json.load(sys.stdin)
        tp = ev.get("transcript_path") or ""
        d = os.path.join(os.path.dirname(tp), "memory") if tp else ""
        if not os.path.isdir(d):
            d = claude_memory_dir(ev.get("cwd") or os.getcwd())
        idx = os.path.join(d, "MEMORY.md")
        if not os.path.isfile(idx):
            return
        r = index_budget(idx, max_chars, max_lines, entry_chars, 0)
        pct = max(100 * r["chars"] // max_chars, 100 * r["lines"] // max_lines)
        level = "cut" if r["cut_at_line"] else ("near" if pct >= warn_pct else None)
        sid = re.sub(r"[^A-Za-z0-9-]", "", ev.get("session_id") or "nosession")
        mark = os.path.join(tempfile.gettempdir(), f"roots-memory-check-{sid}")
        seen = open(mark).read() if os.path.isfile(mark) else ""
        if (level or "") != seen:          # re-arms when the index is healthy again
            open(mark, "w").write(level or "")
        if not level or level == seen:
            return
        head = (f"CUT at line {r['cut_at_line']}: {r['entries_not_delivered']} entries are NEVER loaded"
                if level == "cut" else f"at {pct}% of what the harness loads")
        print(f"⚠️ MEMORY INDEX {head} ({r['chars']:,} of {max_chars:,}, {r['lines']} of {max_lines} lines). "
              f"Before adding a line: move the entries of ONE topic to an `index-<topic>.md` beside it, leave one "
              f"pointer line, delete nothing. File: {idx}")
    except Exception:
        return

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--index", action="append", default=[], help="memory index file (repeatable)")
    ap.add_argument("--dir", action="append", default=[], help="memory/skills dir for provenance (repeatable)")
    ap.add_argument("--claude", action="store_true", help="the Claude Code auto-memory of the current dir")
    ap.add_argument("--hook", action="store_true", help="session hook: JSON on stdin, silent while healthy")
    ap.add_argument("--stamp", metavar="FILE", help="HUMAN action: pin FILE (lock: human + lock_hash)")
    for k, v in DEF.items():
        ap.add_argument("--" + k.replace("_", "-"), type=int, default=v)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.hook:
        hook(a.max_chars, a.max_lines, a.entry_chars, a.warn_pct); return 0

    if a.stamp:
        stamp(a.stamp); return 0
    if a.claude:
        d = claude_memory_dir(os.getcwd())
        a.index.append(os.path.join(d, "MEMORY.md")); a.dir.append(d)
    if not a.index and not a.dir:
        ap.print_usage(sys.stderr); print("nothing to check: give --index, --dir or --claude", file=sys.stderr)
        return 2

    rep = {"indexes": [], "provenance": None}
    for p in a.index:
        if not os.path.isfile(p):
            rep["indexes"].append({"path": p, "error": "not found"}); continue
        rep["indexes"].append(index_budget(p, a.max_chars, a.max_lines, a.entry_chars, a.top))
    dirs = [d for d in a.dir if os.path.isdir(d)]
    if dirs:
        rep["provenance"] = provenance(dirs, a.since)

    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1)); return 0

    for r in rep["indexes"]:
        if "error" in r:
            print(f"⚠️  index {r['path']}: {r['error']}"); continue
        b = r["budget"]
        print(f"INDEX {r['path']}")
        print(f"  {r['lines']} lines · {r['chars']:,} chars · {r['bytes']:,} bytes · {r['entries']} entries"
              f"   budget: {b['max_chars']:,} chars / {b['max_lines']} lines")
        if r["cut_at_line"]:
            print(f"  ⚠️  CUT at line {r['cut_at_line']}: the harness loads {r['loaded_lines']} lines "
                  f"({r['loaded_chars']:,} chars) — {r['entries_not_delivered']} entries are written and NEVER delivered.")
        else:
            print(f"  ✓ fits: {r['loaded_chars']:,} of {b['max_chars']:,} chars")
        if r["entries_over_entry_chars"]:
            print(f"  {r['entries_over_entry_chars']} entries over {b['entry_chars']} chars "
                  f"(an index line is a POINTER, the fact goes in its file). Longest:")
            for e in r["longest"]:
                print(f"    L{e['line']:<4} {e['chars']:>4}  {e['text']}")
    p = rep["provenance"]
    if p:
        o = p["origin"]
        print(f"PROVENANCE {p['files']} files · human {o['human']} · asked {o['asked']} · "
              f"unasked {o['unasked']} · unset {o['unset']}" + (f" · other {o['other']}" if o["other"] else ""))
        if not p["locked"]:
            print("  no file carries `lock: human`")
        for rec in p["locked"]:
            flag = "⚠️ " if rec["findings"] else "✓ "
            print(f"  {flag}LOCKED {rec['file']}" + ("" if rec["findings"] else "  (unchanged)"))
            for f in rec["findings"]:
                print(f"      - {f}")
            for c in rec.get("commits", []):
                print(f"      · commit {c}   (verify it was the human)")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
