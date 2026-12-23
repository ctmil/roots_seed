---
name: roots-memory-check
description: Check that the memory INDEX a harness loads every session still fits its load budget (where it gets cut, how many entries never arrive, the longest ones) and that no agent rewrote a memory the human pinned with `lock: human`. Invoke it when the index has grown, after a session that wrote many memories, before a curation pass, or when an agent seems to ignore a rule that IS written down. Read-only; it warns and never blocks. NOT for the forest's git state (that is `roots-report`) nor for seed copies (`roots-seed-audit`).
---

# roots-memory-check

> **A memory that does not fit is not delivered.** The index is cut at a whole line when it passes the
> harness's budget, and nothing fails: the tail is just never read. Measured once: 271 lines, 125
> loaded, **146 entries written and delivered to nobody**.

## Run it

```bash
scripts/roots-memory-check.py --claude                      # Claude Code auto-memory of this dir
scripts/roots-memory-check.py --index path/MEMORY.md --dir path/   # any harness
scripts/roots-memory-check.py --claude --max-chars 25000 --max-lines 200 --entry-chars 200
scripts/roots-memory-check.py --claude --json               # for another tool
scripts/roots-memory-check.py --hook                        # as a session hook (below)
scripts/roots-memory-check.py --stamp path/rule.md          # HUMAN: pin a file
```

## Make it run by itself

A check that waits to be remembered is not a guard. In `.claude/settings.json`:

```json
{"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command",
  "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/roots-memory-check.py\" --hook"}]}]}}
```

Silent while healthy; from 90 % of the budget it warns once per session. The fix is a **topic index**:
move the entries of one topic to `index-<topic>.md`, leave one pointer line, delete nothing.

## Reading the result

- **`CUT at line N`** — everything from line N on is never loaded. The fix is not a bigger budget: an
  index line is a **pointer** (≈ 200 chars); move the story into the memory's own file. Trimming and
  consolidating are human decisions — archive, never delete, and commit.
- **The budget is in CHARACTERS.** Bytes put the cut in the wrong place as soon as there are accents
  or emoji. Measure your harness once and pass its numbers.
- **`PROVENANCE human · asked · unasked · unset`** — how much of the memory nobody asked for.
- **`⚠️ LOCKED … body changed / uncommitted changes`** — a pinned memory was edited. Find who; if it
  was an agent, restore it. **`commit … (verify it was the human)`** is information, not an accusation.
- **`UNVERIFIABLE`** — locked, outside git, and never stamped: ask the human to `--stamp` it.

## Rules for agents

- **Never edit a file with `lock: human`.** Propose the change to the human instead.
- **Never `--stamp` your own notes.** The stamp is the human's act; an agent that locks what it wrote
  turns the lock into decoration.
- When you write a memory, set `origin:` honestly (`asked` if the human asked for it, `unasked` if it
  was your initiative).
