# scripts

> `roots_seed` toolkit scripts to mount and operate a **Forest workspace** (several repos as bare+worktrees) on which the persistent `.roots/` memory lives. They are **templates**: copied to the workspace root and run from there.

---

## Concept

The `.roots/` memory does not live in thin air: it lives in repos. These scripts build the physical substrate (repos as **bare + worktrees**, one `.bare` per repo and one worktree per version/branch) and provide tools to coordinate it. They complement `tools/forest-dashboard/` (the viewer).

## Scripts

| Script | What it does |
|--------|----------|
| `install-macos.sh` | **Bootstraps a whole workspace on macOS**: Command Line Tools, Homebrew, the terminal toolchain, Claude Code (optionally the Desktop app), the fleet scripts, a lazy `.roots/`, the `.gitignore` rules and the entry points. Idempotent; `--check` diagnoses without changing anything |
| `setup-module.sh` | Clones a repo as **bare** and adds worktrees per branch. `./setup-module.sh <name> <git_url> <branch...>` |
| `setupbranch.sh` | Adds a worktree for a specific branch in an already-mounted repo (auto-detects: checkout if it exists local/origin, creates it otherwise). `./setupbranch.sh <module>[/<folder>] -b <branch> [<base>]` |
| `sync-agents-skills.sh` | Moves agents/skills between **base → store → activation**, converting the skill layout (`<name>.md` ↔ `<name>/SKILL.md`). `check` reports drift and exits non-zero |
| `dashboard.sh` | Brings up `tools/forest-dashboard` pointing at the workspace and opens the browser. `./dashboard.sh` (see flags in the script header) |
| `sync-lock.sh` | **Sync semaphore** over a Tree's worktrees: `check`/`acquire`/`release`/`list`. One `.SYNCING` flag in the branch *container*, never per branch (per-branch is slow and leaves stale flags when a session dies) |
| `work-claim.sh` | **Work semaphore** between sessions (subjects, not files): `check`/`take`/`touch`/`release`/`list`. `check --self` verifies the liveness probe can see its own session — a probe that cannot must never report anyone as dead |
| `folio_design.py` | **Parametric design by layers** on a Folio board (reuses `htree.py` profiles): `works` · `work-new` · `spec design.json` · `templates` · `generate` · `results` · scenes (`scenes` · `scene-new` · `scene-layer`) · sketchbooks (`sketchbooks` · `sketchbook-new` · `page-new`) (writes dry-run unless `--yes`). Skill: `skills/folio-design.md` |
| `htree.py` | **Task boards** (OCAPI htree gateway), several at once: `credentials` (form; verifies before saving; keeps `.htree.env` out of git) · `check` · `whoami` · `projects` · `tasks [ID]` · `new`/`comment`/`set` · `attach` · `florum`/`vote`/`propose` · Studio `pieces`/`piece new` (writes dry-run unless `--yes`). Stdlib only. Skill: `skills/htree-tasks.md` |
| `leaf-fall.sh` | **Leaf fall**: `status` (litter on the Forest floor) · `sweep` (into `workbench/leaves/<date>-<front>/`) · `compost [days]`. Warns, never blocks |
| `autopoda.sh` | **Branch shedding** (leaf fall one level up): `status`/`prune`/`fall`/`unpublish <tree>`. Dry = fruited or pollinated · no light ≥ 14 d · clean · no claim · no process inside · not trunk ⇒ worktree pruned (reversible); ≥ 90 d ⇒ local ref falls, only if the remote has the same tip (a public Tree: a private `roots.memoryRemote`). A ring per branch in `.roots/journal/autopoda.log`. Dry-run unless `--apply`; daily cron |
| `roots-upstream.sh` | **Contribute upstream**: `check` (capability ladder) · `scrub` (public-hygiene pass) · `issue` · `url`. Refuses to publish without `--yes` |

## Bootstrap on macOS

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/ctmil/roots_seed/main/scripts/install-macos.sh)"
# or, from a checkout:
./install-macos.sh --workspace ~/forest --profile standard --desktop
./install-macos.sh --check          # what is installed / missing
```

It installs a GNU-ish toolchain on purpose (`coreutils`, `gnu-sed`, `gawk`, `bash` 5.x): stock macOS
ships **bash 3.2** and **BSD** sed/awk/date, which is where portable scripts silently break — on
macOS `sed -i` *requires* an argument. The script points this out and offers to put the `gnubin`
paths first in your shell.

> Linux/WSL need no installer: clone the seed and run `setup-module.sh` directly.

## Use

These templates assume being **at the workspace root** (the folder that contains the repos). For a new workspace:

```bash
cp roots_seed/main/scripts/*.sh .        # bring the tools to the root
./setup-module.sh your_module git@github.com:your-org/your_module.git 17.0 19.0
./setupbranch.sh meli_oerp/feat -b claude/my-feature
./dashboard.sh                            # Forest viewer
```

> `dashboard.sh` expects to find the viewer at `roots_seed/main/tools/forest-dashboard/serve.py` relative to the workspace root. Adjust the path if your layout differs.

## bare + worktrees pattern

```
<repo>/
├── .bare/      ← bare git repo (objects shared across worktrees)
├── .git        ← "gitdir: ./.bare"
├── 17.0/       ← worktree of branch 17.0
└── 19.0/       ← worktree of branch 19.0
```

Advantage: git objects are shared across versions of the same repo (history is not duplicated), optimizing local space.

- **`roots-report.py`** — the whole forest at once: every Tree x Branch, ranked by what can still be lost (uncommitted `.roots/` memory ranks first), plus the order to land it. Read-only git queries only.
- **`roots-seed-audit.py`** — before re-distributing a bumped seed: classifies every local copy as FIEL / BANNER / DIVERGE(n lines) / ORPHAN, by hashing it normalized against every historical canonical. Read-only.
- **`roots-skills-save.py`** — every skill and agent designed in a tool's folder is saved in `.roots/`; run it as a session hook (`--hook`). Never overwrites a change made in the store, never saves a key.
- **`roots-public-guard.py`** — pre-push hook (`--install`): in a public repo it stops private names, keys, e-mails, addresses and inner process not declared in `visible_roots`. `--audit` shows what is already out. `git config roots.privacy strict` for more.
- **`roots-pseudonyms.py`** — private names ↔ random codes; the table stays private. `add` · `hide` · `read` · `code` · `clean [--apply]`.
- **`roots-seal.py`** — private material in a private repo that says nothing if it leaks: `seal` · `open` · `check`. Uses `age` (1.3 or later), only with hybrid post-quantum keys: ML-KEM-768 + X25519.
- **`tests/`** — `python3 scripts/tests/test_<name>.py`, no dependencies.
- **`roots-memory-check.py`** — the memory INDEX against its load budget (where the harness cuts it, how many entries never arrive, the longest ones; budget in **characters**, 25,000 / 200 lines by default) + provenance (`origin:`) and the **human lock** (`lock: human` / `lock_hash`): locked files whose body changed, with uncommitted edits, or touched by recent commits. Warns, never blocks. Only write: `--stamp FILE`, a human pinning a file.
