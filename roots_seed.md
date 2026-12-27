# Roots Seed - Agentic Memory Structure

> Master template for creating a development documentation and memory structure. This file defines the formatting standards, style, and population protocols.

> ⚠️ **Before using or processing this seed, ALWAYS check the latest changes of the upstream source
> [`github.com/ctmil/roots_seed`](https://github.com/ctmil/roots_seed).** This file may be a
> **distributed copy** and out of date with respect to the canonical (compare the `Version` field /
> changelog). The seed evolves — do not assume this copy is the latest. See § "Sync with the canonical upstream".

**Version:** 1.42

**Changelog:**

- **1.42** (24 December 2026) — **Sealed: kept in the system, unreadable if it leaks.** `roots-seal.py` keeps private material in a
  private repo with `age` and hybrid post-quantum encryption, **ML-KEM-768 + X25519** (X-Wing), one key per person; an agent can seal without being able to open (§ *Privacy*).
  And `autopoda.sh` never pushes task branches to a public repo: they go to a private `roots.memoryRemote`, `unpublish` takes
  back the ones already there, and a nightly run without network retries instead of giving up (§ *Autopoda*).
- **1.41** (24 December 2026) — **Where each thing lives, and the same shape at every scale.** Three rings (this machine · private ·
  public) say where what is written may go: the kitchen of the work never reaches a public repo, and its backup is a **private**
  git. And the **fractal** rule: a person's forest, a client and a project have the same structure, each with its own `.roots/`
  and its own git, so any of them can be shared, moved or closed without dragging the others. § *Privacy* → *Three rings*,
  § *Forest Model* → *The same shape at every scale*.
- **1.40** (24 December 2026) — **Responsibility: what a forest shows, and what it keeps.** The seed said "roots are private,
  folios are exposed" and "scrub before publishing", and nothing made it happen: private names were found in the `.roots/` of a
  public repository, and in this seed's own, inside the plan that dealt with not leaking them. Now: **(1)** the idea is in
  § *Concept*: roots live below ground, some may show in an old tree, always **on purpose** and with **nothing private** in them.
  **(2)** `roots-public-guard.py`, a pre-push hook that asks the server whether the repo is public and **stops** private names,
  keys, e-mails, addresses and inner process nobody declared visible (`visible_roots`). This one blocks, because a push to a
  public repo cannot be taken back. **(3)** `roots-pseudonyms.py`: **pseudonymisation**, names become codes that only the
  original forest can read back, and `clean` goes over the whole repo before publishing. **(4)** a **strict** level anybody can
  force and nobody can lower. **(5)** `roots-skills-save.py`: every skill and agent a person designs is saved in `.roots/` by
  itself, as a session hook; `harvest` no longer overwrites a full skill with its bridge. **(6)** A document is written for whoever will hold it, not for the
  conversation it came from; and the tool's own memory is not the memory. § *Privacy*, § *Agents and skills*,
  § *Who is going to read it*, § *The tool's own memory is not the memory*.
- **1.39** (23 December 2026) — **A check nobody runs is not a guard: the memory index now warns by itself.** 1.36 gave the
  index a budget and a script, but the script waited to be remembered. Eleven days later the same forest was over budget
  again and its last 5 lines reached no session. **(1)** `roots-memory-check.py --hook`: a session hook, silent while
  healthy, one warning per session from 90 % on. It never blocks. **(2) Topic indexes:** what belongs to ONE topic lives in
  `index-<topic>.md`, and the main index keeps one pointer line ("before touching X, open this"). First case: 25,796 →
  16,546 units, 292 links before and after. **(3)** The budget is counted in UTF-16 units, as the harness does (most emoji
  count as two). Does not change the `.roots/` format. § *The index budget*.
- **1.38** (23 December 2026) — **`htree.py florum` lists only what needs a vote.** The session-start notice and the list counted
  release notes ("Update …") as proposals, and with a cap of 200 topics they could hide the real ones. Copy `scripts/htree.py` again.
- **1.37** (13 December 2026) — **`htree.py propose`: a forest proposes in the Florum — and that is how a pinned rule changes.**
  The Florum had votes from a forest (1.30) and a nudge to use them (1.34), but the first step of the cycle —
  *proposing* — still meant opening the forum page. `propose --forum N "title" [-f text.md]` publishes a topic through the
  board's `florum_api_propose` (Florum ≥ 26.326): signed by the account's user, who then follows it and hears when it is
  accepted or delivered; acceptance stays with the project's owner. Dry-run unless `--yes`; without `--forum` it lists the
  Florums that take proposals; after publishing it **re-reads** the topic before saying ✅. The board's own limits apply
  (title 120 characters, text 10,000, a few proposals a day per person). This closes the loop 1.36 opened: **an agent that
  wants to change a `lock: human` rule does not edit it — it proposes the change in its project's Florum**, and the human
  decides (and re-stamps). First real case: one test topic on a personal project Florum, read back and marked as a test.
  Does not change the `.roots/` format.
- **1.36** (12 December 2026) — **A memory that does not fit is not delivered — and a rule the human pinned is not the agent's to rewrite.**
  Two gaps in 1.19's delivery layer, both found by comparing the seed with a self-curating agent memory (Hermes Agent):
  **(1) The index has a load budget.** The one file a harness loads every session so the agent knows what memory exists
  is cut at a whole line when it outgrows its budget — nothing fails, the tail is simply never read. Measured on one live
  forest: **271 lines, of which 125 were loaded; 146 entries written, committed and delivered to nobody.** The budget was
  **25,000 CHARACTERS** (the same 125 lines are 24,969 characters and 26,023 UTF-8 bytes — counting bytes puts the cut in
  the wrong place). **(2) Provenance + human lock.** A rule the human dictated and a note an agent wrote on its own
  initiative look identical on disk, and an agent that "improves" its memory rewrites both. Two optional front-matter
  keys: `origin: human | asked | unasked` and `lock: human` (+ `lock_hash`, written by the human with `--stamp`, so a
  memory directory **outside git** can still detect an edit). New read-only `scripts/roots-memory-check.py` (+ skill):
  says **at which line the index is cut**, how many entries never arrive and which are longest; and lists every locked
  file whose body changed, has uncommitted edits, or was touched by recent commits. **It warns, it never blocks**
  (invariant 1). Its first run was a control that could fail — it had to report the cut at line 126, as measured by
  hand. Does not change the `.roots/` format (the keys are optional). § *The delivery layer* → *The index budget* and
  *Provenance and the human lock*.
- **1.35** (1 December 2026) — **Autopoda: the Tree sheds its old branches by itself — and the vocabulary gains the TRUNK.**
  `leaf-fall` one level up. A forest workspace that mounts every task as a worktree grows without bound (measured: one
  Tree, 148 worktrees, 104 G, the disk full). New `scripts/autopoda.sh status|prune|fall <tree>` (dry-run unless `--apply`,
  meant for a daily cron): a branch is **dry** when it fruited or pollinated (its work is in the trunk) · has no light
  (≥ 14 days without a commit or reflog entry) · is clean · has no owner (claim) · is free (no process inside) · is not
  trunk — then its worktree is **pruned** (reversible); after ≥ 90 days the local ref **falls**, only if the remote holds
  the same tip (pushed first otherwise). Every prune/fall leaves a **ring** in `.roots/journal/autopoda.log` with the GB
  recovered. New terms: **Trunk** (deploy branches — never dry), *autopoda*, *fruited / pollinated*, *no light*, *ring*.
  First case (one Tree, 3 runs): 63 worktrees pruned (43.7 G) and 35 refs fallen, all verified on the remote. Adds `journal/autopoda.log`;
  otherwise does not change the `.roots/` format. § *Autopoda — the branch level that falls*.
- **1.34** (19 November 2026) — **Florum nudge at session start: `htree.py florum --pending`.** Votes were not in
  anyone's path: a Florum had topics and zero votes. Now the `session-start` hook (step 13) runs `florum --pending` once:
  ONE line if open proposals wait for your vote, nothing otherwise, and silent on any error (no credentials, no network,
  a board without Florum) so it can never block a session. It only reads (`search_read`); voting stays a human decision
  (`vote <ID> --yes`). Pairs with the board side (Florum 26.371: the author's proposal is born with their vote). Does not
  change the `.roots/` format.
- **1.33** (16 November 2026) — **`htree.py agents push`: mirror the agents and skills versioned in your forest into your Studio.**
  Reads `.claude/agents`, `.claude/skills/*/SKILL.md` and `.roots/agents` — only git-tracked files — checks them locally for
  secrets before anything leaves, and pushes all or nothing to the Studio of the Lab account (private by default), through the
  Lab API (`studio_api_miciel_push`, studio ≥ 26.348). Dry-run unless `--yes`; prints the links of what it created or updated.
  (Entry added 19-nov: this version shipped with the README note only.) Does not change the `.roots/` format.
- **1.32** (15 November 2026) — **`docs/moldeolab-api.md`: the Moldeo Lab API, offline, ordered by the stages of the cycle.**
  The board's htree gateway now documents itself from ONE declarative registry: `GET /ocapi/tree/v1/docs` (JSON for
  agents; `?format=md` markdown; `?audience=lab` only what a Studio credential can do), the Studio's «API» page, and
  this file all say the same because they are generated from it. It is organised by stage — connect · idea → Florum
  (propose, vote, comment) · accepted → task (status, and the project owner accepts) · work → agents (soon) · piece →
  Folio (my pieces, full definition, templates, new piece from a template, images) · publish · repo · feedback — with
  an end-to-end example that starts from the token, the permission each call needs, and what is not there yet with
  its reason. The file is in Spanish (the board's language) and is a snapshot: re-fetch it with
  `curl -s '<board>/ocapi/tree/v1/docs?format=md&audience=lab'`. Does not change `htree.py` nor the `.roots/` format.
- **1.31** (15 November 2026) — **`htree.py pieces` / `piece new`: a forest works its own Studio pieces.**
  A Studio (a person's own channel of Folio pieces on the board) gives each tool its own credential, with
  permissions ticked one by one (read · edit · create · publish · assets). With that credential loaded as a
  separate profile — next to, never instead of, the task-board profile — `pieces` lists the person's pieces (id,
  title, publication state, channel) and `piece new "title" [--year --technique --desc|-f]` creates one: born as a
  **draft, unpublished, in the person's channel**, dry-run unless `--yes`, and verified by re-reading it from the
  person's own channels (an `ok` from the create does not prove where it landed). Listing is keyed on publications,
  not works: a Folio author can also read everyone else's *published* works, so a works list is not "mine".
  Publishing stays a human step in the Studio. Also: every request now says `charset=utf-8` and a description file
  is read tolerating BOM/UTF-16 (Notepad) — a client that sent its console codepage (cp1252) had every accent
  replaced on the server. `folio_design.py works` is the design-board view and stays as is. Does not change the
  `.roots/` format.
- **1.30** (14 November 2026) — **`htree.py florum` / `vote`: vote on the features you asked for, from your forest.**
  A community member's Florum (the board's feature forum) had topics and no votes: voting meant logging in to the portal,
  and people who build with AI work from their own agent. Now `florum` lists the topics you can vote on (votes, ✓ =
  yours) and `vote <ID>` adds or removes your vote — dry-run unless `--yes`, and the answer is the board's new count, not
  an echo. Needs a board whose htree gateway exposes `forum.post` (read + the single method `florum_toggle_vote`); against
  an older board it says so instead of failing with a gateway error. Does not change the `.roots/` format.
- **1.29** (7 November 2026) — **`htree.py attach` / `attachments`.** A collaborator's forest can now send files
  (documents, scoped credentials) to a task on the board and list what a task carries. Each file goes as a comment
  carrying it — the only path a portal account has — and the upload is verified by re-reading. Documented in the
  `htree-tasks` skill. Does not change the `.roots/` format.
- **1.28** (5 November 2026) — **`folio_design.py`: scenes (moldeo js) and sketchbooks.** New subcommands `scenes` · `scene-new` · `scene-layer` · `sketchbooks` · `sketchbook-new` · `page-new`, documented in the `folio-design` skill. A collaborator attaches a scene and a sketchbook (pages with image/video/audio/document/notes) to their own works, unpublished. Raw code (js/css/html/embed) stays closed to collaborator accounts for now. Does not change the `.roots/` format.
- **1.27** (5 November 2026) — **`scripts/folio_design.py` + skill `folio-design`: parametric design by layers from a forest.** A collaborator betatests MoldeoLab's generative design: create their works (saved unpublished), turn a layered JSON design plus local images into a template, compose every variant on the board and download PNG + params. Reuses `htree.py` profiles (no second credential file). Rules it carries: **the AI runs in the forest, the board composes** — server-side `ai_image` is closed to collaborators, so an image made locally enters as a `static` layer; **publishing stays with the organisation**; writes dry-run unless `--yes`; **one design that works before a series**. Does not change the `.roots/` format.
- **1.26** (4 November 2026) — **`htree.py new`: a collaborator creates tasks.** Dry-run unless `--yes`, project by id or by name (ambiguous name ⇒ asks for the id), re-reads what was created. Measured on a real portal account: Odoo 17 does not let a portal user write `project_id` on a task (the portal web form passes it as `default_project_id` in the context), so the tool sends `project_id` in `vals` and relies on a gateway that moves it to the context; against a gateway that does not, it says so and points to the requests task instead of failing with an ORM message.
- **1.25** (4 November 2026) — **Recipe: the forest of an invited collaborator** (`recipes/collaborator-forest.md`). The first person outside the organisation to run a forest against its board (v1.24) needed the *how*, not only the tool: the task as the only channel both sides see; plan-before-acting unchanged; outward writes dry-run plus an explicit yes; a **requests task** per collaborator with a fixed template (portal accounts cannot create tasks, so a request is a comment — one per comment); a proposal template for new projects; editing someone else's voice is proposing, not rewriting; with third parties only counted numbers and aggregated personal data. Does not change the `.roots/` format.
- **1.24** (4 November 2026) — **A forest can work an organisation's task board, and the person never sees a credential prompt they cannot read.** The first non-developer user of the seed was invited to two organisations' boards (Odoo backends exposing the OCAPI htree gateway) and the seed had nothing to talk to them: the tooling lived in per-team forests, bound to one backend each, with the credential block copied four times. Now **`scripts/htree.py`** (stdlib, Windows-console safe) holds **many boards in one `.htree.env`** as *profiles* (any prefix with `_BASE`/`_CLIENT_ID`/`_SECRET_KEY`), and **`skills/htree-tasks.md`** tells the agent when to use it. Rules it carries, each paid for once: **(1) credentials are verified against the real board before they are saved** — a wrong key never lands on disk, and Enter keeps the current value so editing one field does not retype the rest; **(2) a failure says where it failed** — *could not reach* (network/URL: do not rotate anything) is a different sentence from *rejected* (the keys); **(3) writes are dry-run unless `--yes`**, and a `set` reports the **re-read** value, because a gateway can answer ok and write nothing; **(4) a portal account cannot search on related fields** (`project_id.name`, `stage_id.fold`), so the tool resolves those client-side instead of failing — the permission is the design, not a bug to route around. Does not change the `.roots/` format.
- **1.23** (24 October 2026) — **Codex as a first-class activation target, next to Claude Code.** A workspace is now used by people who combine Claude Code and OpenAI Codex on the same laptop, and the seed only knew how to activate for one of them: the compatibility table said Codex reads `codex.md` (it reads **`AGENTS.md`**), and `sync-agents-skills.sh` wrote only to `.claude/`, so a Codex session opened a forest with **no instructions, no skills and no agents** and nothing said so. Now: **(1) `AGENTS.md` is the canonical bridge** and `CLAUDE.md` imports it (`@AGENTS.md`) adding only what is Claude-specific — one set of rules, two tools, no drift; the installer writes both and never touches existing ones. **(2) `sync-agents-skills.sh --for claude|codex|both`** (default `both`): skills are copied to `.agents/skills/<name>/SKILL.md` (same file, same front-matter — both tools read `name` + `description`), and agents are **converted** to Codex's TOML subagents in `.codex/agents/<name>.toml` (front-matter → `name`/`description`, body → `developer_instructions`; the Claude-only `tools`/`model` are dropped, because a Codex subagent inherits the parent's sandbox). The TOML is **generated, never edited and never harvested**: the `.md` in the store stays the single source, and `check` regenerates and compares, so a hand edit shows up as drift. Verified on mawk, BWK awk and busybox with a hostile body (quotes, backslashes, `"""`) parsed back byte-identical. **(3) Installer:** `--codex` installs the Codex CLI, `--check` reports `codex` and a missing `AGENTS.md`, and the `.gitignore` gets the two generated directories under **their own guard** (the 1.19 lesson: a block gated on an older marker never reaches an install that already has it). Does not change the `.roots/` format. <!-- scrub-ok: @AGENTS.md is Claude Code's import syntax, not an address -->
- **1.22** (6 October 2026) — **Two weeks of a live forest, distilled: what lies plausibly, and the third lock.** Nothing here is domain-specific; every item was paid for once and is written where it would have prevented the cost. **(1) A third semaphore, for the shared ENVIRONMENT** — the sync semaphore protects worktrees, the work semaphore protects the subject, and neither protects a **shared test environment** (one checkout + one database + one service that every front deploys to). Measured: a front's verification was **erased, code and data**, by another front that re-cloned the database two days later; nothing failed, nothing warned, and the memory kept saying *verified* with the exact commit. New § *Environment semaphore*, with the property that matters: **it coordinates, it does not authenticate** — when every session reaches the server as the same user, the authoritative record is the **seal** each move leaves, not the declared owner. **(2) New § *Instruments that lie plausibly***, extending 1.21's pattern with five cases that each returned a believable answer: a failed query whose empty output is reported as **the cause wired into the `else`**; an acknowledgement that confirms **the write, not the payload** (a ✓ for a message whose body never travelled; an API answering `ok:true` that wrote nothing); a check that cannot stop the action because it runs **in the same command**; a claim about a repository read from a **worktree parked on another branch** — read the ref (`git show <ref>:<path>`), never the folder; and **the memory index an agent carries in context can be older than the one on disk** — before an expensive diagnosis, search the disk, not your recollection of the index. **(3) Deploy discipline grows two rules:** **post-deploy monitoring measures DAMAGE, not the expected signal** (a watcher that only asked *"does the fix act?"* reported PROVEN while the system had stopped processing most of its work — compare damage indicators against the same window of previous days; *zero cases without traffic proves nothing*), **no deploy without the watch loop armed first**, and **a hotfix deployed from a branch lands on the deploy branch in the same act** (otherwise the next deploy silently reinstalls the bug). **(4) Declared loops can die silently:** session-scheduled recurring jobs may auto-expire (7 days in one common runtime) — write the expiry date in the plan and renew before it; *absence of rounds is not absence of news*. **(5) Two rules for working for a human:** a front's state is rebuilt from **the last INSTRUCTION, not the last SEND** (an instruction with an *"and"* has two parts — find the trace of each), and **before a question that blocks on the human, leave a heartbeat and a line on the bus** (a blocked session stops beating, and the front gets taken over while you wait). Does not change the `.roots/` format.
- **1.21** (20 September 2026) — **The forest becomes measurable, and both instruments were wrong first.** Two read-only commands ship with the seed because a forest is N Trees x M Branches and `git status` answers for exactly one of them: **`roots-report.py`** (+ skill) gives every Tree x Branch ranked by *what can still be lost* — and the ranking separates **three** buckets, not two, because `.roots/workbench/` is the local bench the spec keeps out of git and is **not** memory; **`roots-seed-audit.py`** (+ skill) classifies each distributed copy as FIEL / BANNER / DIVERGE(n lines) / ORPHAN before any re-distribution, so `on-seed-update` stops reading like `cp`. Measured on one live forest: 72 Trees, 626 branches, **6407** copies — 5876 byte-identical, 417 differing only by the distribution banner, **114 carrying their own content**. What is worth carrying upstream is not the commands but **the seven ways they lied first**, each fixed and documented at the line that caused it: a walk capped at depth 4 counted 617 copies of 6407 *and the small number made the job look hand-sized*; a binary fork verdict flagged 185 healthy files that differed by a 5-line banner and **buried the eight blocks that mattered**; an `--exclude` matched as a substring silently dropped 4674 copies of a Tree whose name merely *contained* the word; `rev-parse --git-dir` succeeded from any subdirectory so seven plain folders reported their **parent's** status at the top of the ranking; splitting `refs/heads/feature/x` on the last `/` left a ref that resolves to nothing, so ahead/behind came back empty and **every prefixed branch was reported up to date while holding unlanded work**; counting `workbench/` as memory put a row at **score 507 for "42 uncommitted memory files" when 43 of 45 were bench and the real exposure was two**; and "unpushed" falling back to *ahead of deploy* reported **1498 for a branch with zero commits outside the remotes**. The pattern under all seven: **every one returned a plausible answer**, which is why a tool of this kind needs a control that fails, not a run that looks right — and why overstating urgency costs a report its reader exactly as fast as understating it. Also fixed in `roots-upstream.sh`: the scrub's TLDs were unanchored (`com` matched inside `re.compile`, `ar` inside `argparse.ArgumentParser`), so with 1.20's gate on the publishing path **every code contribution had become unpublishable in silence** — a hygiene check that cries wolf on healthy input gets overridden by reflex, which is the hole the gate was built to close.  And **shipped is not installed, which is not activated**: the installer copied five of eleven workspace-level scripts to the workspace root, so the semaphores, the leaf sweep, the whole contribution path and both new commands were *reachable and unnamed* — present in the cloned seed, absent from anywhere a human would type them, which is the same failure as shipping a skill with no front-matter. The list now covers all eleven, **a name missing from the seed warns instead of being skipped in silence**, and the activation hint names the seed's own command family (`roots-report` · `roots-seed-audit` · the four community ones) instead of two domain agents — still not preloaded, since *import on demand* is the rule, but no longer unmentioned. Does not change the `.roots/` format.
- **1.20** (14 September 2026) — **The hygiene gate moves to where the body actually leaves.** Fix to the 1.19 contribution path: `roots-upstream.sh` only blocked a flagged body inside the branch that can publish (`gh` or `$GITHUB_TOKEN`), so on rung 3 — **the default state of anyone who clones the seed** — a flagged body was still rendered into the prefilled issue URL and printed as the last line of the output. Measured with a positive control: client name, production host, IP, an employee's email and the credential file, all inside the query string. **A prefilled URL is not a pointer to the body, it *is* the body.** The gate is now single, runs before the ladder branches, covers `url` as well as `issue`, and refuses with `5` on all three rungs (`--scrubbed` remains the explicit override). Verified with positive and negative controls, and the control that closes is **that no URL is printed**, not the exit code. Companion: two new **automatic triggers** — finding that the seed's own text is wrong ⇒ offer `roots-issue`; real use teaching what the spec does not say ⇒ offer `roots-suggest`. The 1.19 commands existed and nothing fired them, which is the same failure mode 1.19 was written to fix, one level up. And the spec was describing a block the code did not perform: **a doc that overstates a guard is worse than no doc — it gets trusted.** Does not change the `.roots/` format.
- **1.19** (13 September 2026) — **The delivery layer: a memory that is not delivered does not exist.**
  Every version so far solved how memory is **stored** and assumed the reader would go and get it.
  Measured on a live Forest, that assumption is false, and it failed three times the same way: the
  inter-session bus was written and never read (a reader command existed and **nothing obliged
  anyone to run it**); a session violated five dated, restated reasoning rules **with the documents
  open**; and § *Contributing to the upstream* sat as prose for **fifteen versions**, invoked by
  nothing. The cause is not negligence: **documents are selected by TOPIC, and normative documents
  do not compete in that selection** — they talk about the form of the work, not its subject, so the
  document that would have prevented the error is exactly the one that stays closed. ⇒ **a rule in a
  file nobody loads does not happen**; the memory must not be searched, it must **arrive**. New
  section *The delivery layer* with the **three invariants of a hook that runs** (inject, don't
  block — a blocking hook gets bypassed · everything inside try/except, because a hook that breaks
  is worse than a hook that is missing · the registry is data, not code) and the four deliveries:
  **inbox** (claims + open bus messages, routed *by claimed scope* so a session can be reached
  without knowing which tab holds it), **manifest** (the active project's normative document),
  **minutes** before context compaction (*not a summary, a RECORD*: the compaction summary is
  written by the agent, which makes it precisely what the human cannot audit — **if the minutes and
  the agent's account disagree, the minutes win**), and a **context guard** that warns before the
  context fills instead of after. Second semaphore: **`work-claim.sh`** protects the **work** (two
  sessions on the same subject) as `sync-lock.sh` protects worktrees, with `session=` making
  liveness a **verifiable fact** and `loop=` declaring whether a front is revisited by itself —
  which changes what stale means: **STALE+DEAD** is free to take, **STALE+ALIVE** is someone working
  without checking in, and **a gap is judged against the front's own cadence, never a global
  threshold**. § *Workbench* **corrected**: it described the opposite of real use (the agent does
  write there, and the whole folder is **out of git** — a partial ignore is how a repo silently fills
  up), and **`leaves/`** joins the vocabulary as the **sixth term**, the one that names what must
  *go* (measured: 1929 loose files invisible to `git status`), with `leaf-fall.sh` and the
  **Leaf vs Folio** table. And the community relationship gets its **invocable surface**:
  `roots-{suggest,issue,pr,triage}` over `scripts/roots-upstream.sh`, with a declared capability
  ladder (`gh` → token → **prefilled URL, no credentials**) and the rule that **only a real publish
  counts as published**.
  **Second half of the version — what verifying it turned up, and it is a finding in itself: almost
  nothing was missing. It was the fix made in one place and the old contract still alive in
  another.** The `workbench` correction had to be repeated in the **glossary** (the same obsolete
  definition, in all three languages — and a contradiction there travels further than one in the
  prose, because the glossary is what someone reads to learn the model), in **`manual.md`** (the
  navigable front door, which was also missing `on-task-start` from 1.17), in two **skills** (one
  told you to reference images *from* the work surface — a broken link in every other clone), and
  above all in **`init_roots.sh`**, which kept creating `workbench/` **without its ignore rule**: a
  fix in the prose that leaves the script doing the opposite is not a fix. Running that bootstrap
  end-to-end **for the first time** also showed it `touch`ing three **empty files** that its own
  generated index listed as if they existed — against the **lazy** rule the spec has had since 1.15
  (measured: a full scaffold left ~75% of folders empty; *an empty file committed on day one is
  indistinguishable from a document nobody wrote, and it is what makes a memory look full while it
  is empty*). Sweeping references instead of recalling them found two more: `sync-lock.sh` was
  **named by the spec and absent from the repo**, and one `§` cross-reference pointed at a section
  that does not exist. The same discipline applied to the new commands: `roots-upstream.sh` stated
  the rule in its sentence and **not in its exit code** (a caller could not tell *"handed you a URL"*
  from *"published"*), and its scrub matched `/home` and `/Users` but **not the root the workspace
  that wrote it lived under** — *a scrub with a hole exactly where you work is worse than none: it
  answers clean and you believe it*. Glossary 56 → 66 terms; `domain-keeper.template.md` now takes
  its claim as step 0 (it described a *declared owner* that never touched the semaphore); and the
  seed's own `_meta.json` was wrong in nearly every field. Does not change the `.roots/` format.
- **1.18** (3 August 2026) — **No precision on one case, no scaling.** New hard rule in the AI workflow and the automatic triggers: *if the instrument does not yet get it right on **one** case, do not run it over many* — no batches, no sweeps, no plans that start with "regenerate everything". Born from a real incident: after a full session in which a perception system still failed to identify the main object of **a single image**, the plan proposed regenerating all 17 items and running every instrument over a 25,000-piece corpus. Scaling something that fails **multiplies the error and hides the diagnosis**: seventeen mediocre results are harder to debug than one looked at closely. **A large corpus is for REFUTING what already works small, never for finding out whether it works.** When a batch is warranted, it carries a **declared spend ceiling** and a **stop criterion**. Companion rule, from the same incident: **a silent fallback to a plausible middle value is the worst possible default** — a failed parse must return a value that cannot be mistaken for data (`None`), never the midpoint of the scale. Does not change the `.roots/` format.
- **1.17** (3 August 2026) — **`on-task-start`: the plan is written before EACH action.** New hook, the twin *before* `on-task-done`: the task is written in `tasks/` **before being executed** (what, why, on which module·version·branch·server, done criterion; a `tasks/PLAN-<date>-<slug>.md` if it is a front with several steps), and progress is marked as it happens, not at the end. Born from a real incident: a corrupted `.git` took a session's commits with it and the work **not written beforehand** had to be reconstructed from memory. Rule: **whatever is not written before being done is not recoverable** — writing first turns a loss of work into a resumption. Confirmed again in practice: after a machine crash mid-work, everything planned was resumed intact and **the only unrecoverable thing was the one script that had never been written down**. The trigger is **each action, not the start of the session**: if the priority changes mid-session, a new plan goes before the first action of the new front; **read-only diagnosis may come first** (it is what allows writing a plan with facts instead of assumptions) and the plan goes before the first **write or run**; and if the diagnosis changes the plan, the plan is rewritten before continuing. ⚠️ **Numbering note:** this hook was first written on 27 July 2026 in a *distributed copy* as "v1.10", colliding with the canonical `1.10` (per-domain recipes, 2 June 2026) — it never reached the canonical, which advanced 1.11 → 1.16 without the rule. Any `.roots/` created from the canonical up to 1.16 is **missing this hook**. Does not change the `.roots/` format.
- **1.16** (23 July 2026) — **The leaf.** *Folio* is *folium*: the model had roots (memory, inward) and branches (git, the structure that carries) and **no leaf** — nothing that faces outward. New section **Folios — the leaf**, and `folios/` added to the base structure as a **primitive**, not a domain pack: what separates it from `roots/` is **direction**, not material — the same document with an inner and an outer face, so publishing is not a pipeline bolted onto the memory. Three consequences fall out of the metaphor rather than being added to it: **a leaf hangs from a branch** (you publish a *branch* — a version/variant — so a preview and a canonical page are two leaves, not a page and its draft), **a folio is a view and never a second original** (the substance stays in the `.roots/` document named by `of:`; the same dual-truth failure, and the same rule, as store↔activation), and **photosynthesis closes the cycle**: a leaf in the light returns energy, so each folio carries a **`reception.md`** — reception is the only thing that enters a project from outside, and what it teaches is promoted inward (a recurring question → documentation, a recurring misreading → an ADR, a demand → a task). Full cycle: *material in → memory down → structure up → leaf out → reception back down.* Front-matter contract (`of`, `branch`, `state`, `channels`, `layout`, `seo`), `channels.yaml`, state as a **gate** (`draft → preview → published`), lazy creation, and a public-hygiene note (publishing a folio publishes its media and its reception too).
- **1.15** (23 July 2026) — **The agent library stops being a promise and becomes a shelf**, plus the two rules that a live Forest proved were missing. `roots_seed/agents/` now **exists** and ships a base catalog (`bug-hunter`, `grove-keeper`, `designer`, `odoo-architect`, `odoo-migrator`) plus **`domain-keeper.template.md`**; `roots_seed/skills/` gains `roots-refresh` and `allowlist-sync`. § *Agents and skills* rewritten around what the pattern actually converged to: the **domain triad** (`<domain>-keeper` agent = owner · `/<domain>` skill = session framing, deliberately does not act · `/<playbook>` skills = operations), **negative routing** in every `description` (past ~5 agents the failure mode is ambiguity, not absence), and the **store↔activation contract** — activation is a *copy, never a rewrite*, the store carries the same front-matter, skills convert flat `<name>.md` ↔ `<name>/SKILL.md`, and `scripts/sync-agents-skills.sh {activate,harvest,import,check,list}` makes the conversion mechanical and the drift detectable (including skills that live **only** in `.claude/` and are therefore unversioned). New section **Deploy discipline (git-first)**: a server is always *a commit* with a clean `git status` — branch per task → commit → deploy = `fetch`+`checkout`; **never** write files into a versioned checkout (`scp`/in-place edit/`git apply` leave an invisible drift); the exception is admin/data work that touches no versioned file; and the **two pushes** are different — the work branch is automatic, the merge/deploy is always confirmed. **`state/` promoted to the base structure** (context-card per topic — the present, rewritten in place, vs `journal/` = the past; dated one-shots; gitignored secrets, with the re-exclusion that must come *after* `!.roots/**`). **Lazy folders**: the base tree is a reference, not a scaffold (on a live Forest ~75% of scaffolded folders stayed empty). New § *Public hygiene* for contributions upstream. Does not change the `.roots/` format.
- **1.14** (12 June 2026) — **English becomes the canonical language of the seed** + a multilingual **glossary system** + a **language-lock**. The spec (`roots_seed.md`, `manual.md`) is now maintained in English (single evolving source). New section **Language & glossary (i18n)**: each `.roots/` deployment carries its own working language in `_meta.json.lang` (`"en"` default, `"es"`, `"fr"`, …) — **independent** of the seed's language; code/technical identifiers stay English regardless. **No-noise rule:** updating/re-distributing the seed NEVER translates or rewrites existing memory; `on-seed-process` gains step **0b** that **auto-detects** the language of an already-deployed `.roots/` and persists it (a Spanish project stays Spanish), and `on-seed-update` only refreshes the canonical `roots_seed.md` copy. New **`glossary/`** subsystem: `glossary.json` (canonical, English key + `es`/`fr` term+def + `category`/`see_also`) → `gen.py` generates `GLOSSARY.{en,es,fr}.md` tables (English primary; missing translations fall back to English, flagged). The per-module `docs/glossary.md` (domain terms, in the deployment's `lang`) is distinct from this Forest-vocabulary glossary. The `**Language**` style rows are now `lang`-driven. Does not change the `.roots/` format.
- **1.13** (08 June 2026) — New folder **`collective/`**: **permanent** memory of third-party influences/references that nourish the project (people, ideas, sites, works, organizations, books). It is the permanent counterpart of `workbench/` (ephemeral) — the difference is **permanence**; whatever in the workbench deserves to stay is **promoted** to collective. It branches inward into emergent subfolders (`code/inspiration` is not forced): for code it works as a **contrib**, for creative projects as attributed **inspiration sources**. First-class **`library/`** subfolder (annotated bibliography as a corpus + graduation to a per-book entry). Each entry carries **attribution/copyright**, **Contact** (email/phone/WhatsApp/IG) and **Media** (images/videos, local or remote) with a privacy rule. The `.roots/` as a **new writing format**: the entry is living text with a follow-up log. The **`forest-dashboard`** surfaces the collective (new **Collective** tab: families → per-project entries, with inline opening of the `.md` + **contact preview** —email/IG— **and image** per entry). Reinforcement of the directive to always check the upstream `ctmil/roots_seed`.
- **1.12** (04 June 2026) — New section **Agents and skills — importable library (on-demand)**. Two layers + base: **store** in `<repo>/.roots/{agents,skills}/` (**tracked** → versioned, evolves, copyable), **activation** in `<repo>/.claude/{agents,skills}/` (local, **not tracked** → you copy there what you want to use generally), and a cross-client **base** in `roots_seed/{agents,skills}/`. Rule: **do not preload everything** — the seed reports what exists; you import on demand. Cycle: design in the workspace's `.roots/agents/` → activate in `.claude/` and test → promote to `roots_seed/` → reference here. Forest-aware subagents by *concern* (e.g. `odoo-architect`, `bug-hunter`, `odoo-migrator`, `designer`).
- **1.11** (03 June 2026) — **`forest-dashboard`** (re-framing of the viewer with the Forest nomenclature; formerly `fleet-dashboard`). The collector reads the new axes of `forest.json` (`groves[]`/`vendors[]`/`relations[]` + `grove`/`vendor`/`kind`/`org` per Tree) and emits them in `state.json`. The view adds a **Forest map** tab (Groves → Trees → Branches with `vendor`/`kind` badges) and an **SVG graph of `relations`** (arc-diagram, edges colored by type). Rebrand: *fleet→Forest · repo→Tree · worktree→Branch*. `fleet.json` remains a symlink→`forest.json` (compat). The `state.json` contract keeps `repos[]` (Odoo port intact).
- **1.10** (02 June 2026) — **Per-domain recipes** + **full manual** + **token economy**. New folder `recipes/` with 4 applied recipes of the `.roots`/Forest model: (1) suite of Odoo extension modules (Grove=suite, Tree=module, relations=depends), (2) design forest (1 vendor-artist > N trees > designs; bridge `ai_context_md`↔`.roots`), (3) narrative/game as a **domain pack** (`working_mode: narrative`: worldbible, entries, arcs=branches, character skills ≡ AI skills), (4) token economy. Cross-cutting thesis: **3 primitives (vendor · `relations[]` · branch) are reused across N domains**. New `manual.md` (navigable front door). New section **Token economy & model benchmarking**: layer ladder L0–L3, readable **CER** formula (useful/loaded) + **FS** (if_I_read_everything/loaded) + budget tiers, internal benchmark (`journal/benchmarks.md`) and a repo of per-AI-model techniques (`skills/model-techniques.md`). Does not change the `.roots/` format.
- **1.9** (02 June 2026) — New section **Forest Model** that formalizes and promotes to canonical the `workspace` working_mode (a coordination layer above N repos, formerly a local extension). Defines the vocabulary **Roots → Forest → Grove → Tree → Branch** and a multi-axis schema: each Tree (repo) carries `grove` (primary product/suite), `also_groves` (tags of genuine co-membership), `vendor` (author/maker — **ownership** with an optional profile in `.roots/vendors/<slug>.md`), `kind` (`producto-suite`/`plataforma`/`agregador`/`external-upstream`/`seed`) and `org` (hosting). **Dependencies are modeled as edges** of a directed graph (`relations[]`: `depends-on`/`extends`/`integrates`/`relates`), NEVER as nesting or tags — golden rule: *grove = what it is · edge = what it uses · tag = also belongs to*. `forest.json` is the structured registry (rename of `fleet.json`, which remains as a symlink for compat with the `forest-dashboard`; keeps the `repos[]` array). Does not change the per-repo `.roots/` format.
- **1.8** (02 June 2026) — New section **Complementary toolkit (`scripts/` + `skills/` + `tools/`)**: systematizes that the `.roots/` memory lives on a substrate of repos and that the seed is distributed alongside tools that mount, improve and visualize it. `scripts/` (mounting/operating the fleet: `setup-module.sh`, `setupbranch.sh`, `dashboard.sh` — bare+worktrees pattern), `skills/` (a **shared** library of well-designed strategies: Odoo module merging, md→PDF reporting — distinct from the local `skills/` of each `.roots`) and `tools/` (apps; first: `forest-dashboard`, a navigable viewer that reads the `.roots` and maps to an Odoo backend). Code is **referenced**, not inlined: each element is self-contained with its README. Does not change the `.roots/` format.
- **1.7** (30 May 2026) — New **Flat mode** (simplified): `.roots/` directly at the root, no namespace, for single-source projects with few/no embedded remote sources — the common case. **Decoupling of two axes** that v1.6 conflated: the *directory layout* (`flat` vs `namespaced`) is now independent of the *context metadata* (`context_format`/`context_parsed`) — a flat repo can declare its context (e.g. Odoo 17.0, dev) in `_meta.json` without encoding it in the path (register without namespacing). New layout **decision rule**: it is defined by "do I need concurrent multi-context memory?" (embed N sources / parallel multi-version-client / migration), NOT "is it Odoo?". New **Migration mode**: a flat repo can *temporarily fork* to namespaced during a migration (e.g. `.roots/17.0/` + `.roots/19.0/` side by side) and *collapse back to flat* on the new version. `_meta.json` extended with `layout`. **Flat is the bootstrap default** — the mode question is only triggered by signals of multi-source/multi-client. Initialization script bumped to v1.7.
- **1.6** (10 May 2026) — Working modes reframed as a hybrid multi-source model. New **Context Format Registry** with per-domain structured context (Odoo as the first format: `{major}.{minor}.{infra}.{project}`). New **embedded sources** system: the client copies the `.roots/` of each source into `sources/`, with `_sources.json` as the linking manifest. **Precedence cascade** formalized: root client > embedded source > original source. **Conflict namespace** with the `source.skill_name` pattern and client overrides. **Semi-automatic promotion** of client discoveries to the original source. New section **Tool Compatibility** with a tool-agnostic philosophy, 5 main tools as a reference and merging strategies. `_meta.json` extended with `context_format`, `context_parsed`, `sources`. Initialization script updated to v1.6.
- **1.5** (30 April 2026) — New "Working modes" section with two modes: **client branch** (`.roots/{version}.{client}/`) and **source** (`.roots/{module}/`). The mode is asked of the user when processing the seed for the first time and persisted in `_meta.json.working_mode`. Updated "Base structure" with both layouts. `on-seed-process` extended with step 0 of mode detection. New merge protocol between namespaces of different clients/branches. `_meta.json` extended with the `working_mode`, `odoo_version`, `repo` fields.
- **1.4** (24 April 2026) — New `workbench/` folder for user reference materials. New section "Sync with the canonical upstream (ctmil/roots_seed)" with a version-comparison protocol and contribution rules. New section "Integration with CLAUDE.md and Claude Code (.claude/)" with a context hierarchy, no-duplication rules, a CLAUDE.md template, and a future-compatibility table. New hook `on-seed-process.md` that consolidates full bootstrap: upstream sync, distribution, CLAUDE.md verification, and workbench creation. `session-start` extended to list `workbench/` at startup.
- **1.3** (18 April 2026) — Seed distribution rule inside each `.roots/`. Each module/project carries a **local copy** of the seed that generated it, so it is self-contained and reprocessable even if extracted to another repo. New hook `on-seed-update` to re-distribute when the canonical bumps version. `session-start` now compares the local copy vs the canonical and warns if they are out of sync.
- **1.2** (18 April 2026) — Added three protocols to the seed, tool-agnostic (applicable to any AI assistant or human developer):
  - Hook `on-topic-shift`: when shifting focus mid-session to a file/system not covered by the bootstrap, re-scan `.roots/docs/` before asking for clarification or deciding.
  - Hook `on-task-done`: when completing each individual task and before reporting it, update at minimum `tasks/todo.md` + `tasks/tasks.md` + `docs/commits.md`. Conditionally `errors-log.md`, `fixes-log.md`, `decisions.md`, `notes.md`, `glossary.md`, `migrations.md`. *(Since v1.17 it has a twin before it: `on-task-start` — the task is written **before** being done.)*
  - `session-start` extended: check the seed version against the agent's memory, check git state (`git branch --show-current`, `git log`, `git status`) vs `_meta.json.active_branch`, warn the human if out of sync, read `notes.md` and design docs of the current feature.
- **1.1** — Base version.

---

## Concept

The `.roots/` folder works as the project's **persistent memory**, organized to:
- Document decisions and progress
- Keep logs of errors and fixes
- Record ideas and reflections
- Track pending tasks
- Define reusable skills and workflows per module

This structure is designed to be used by **AI agents** and **human developers** alike.

### Below ground, and in the light

The names are not decoration: each one says how to treat what it holds.

- **Roots live below ground.** They feed the tree: doubts, attempts, diagnoses, who asked for what and why. It is process, and
  nobody owes their process to the public. By default it is not shown.
- **A folio is a leaf: it lives in the light.** It is there to be seen, taken, and above all **commented on**. That is how a
  project meets its community while it is being made, not only when it is finished. What people answer goes back down and
  feeds the roots (§ *Folios*).
- **Some roots show.** In an old tree they come out of the earth, and it is good to see them: they show that there are roots,
  and how the tree grew. A public project may show how it thinks. Two conditions: **somebody decided it**, and there is
  **nothing private** in it. A root uncovered by erosion, because nobody looked, is not transparency: it is a leak.

So before writing anything down there are two questions, and an agent asks them every time, not only at the end: **who will be
able to read this?** and **does the reader need to know who it is about?** § *Privacy* turns them into a mechanism.

---

## Working modes

**Rule:** when processing the seed for the first time in a repo, the agent determines the mode. The **default is Flat** (the simplest — `.roots/` directly). The agent only **asks** if it detects signals of a multi-source / multi-client setup (see "When flat vs namespaced?"). The mode determines whether `.roots/` carries an internal namespace and how merges behave. It is persisted in `_meta.json` (`layout` + `working_mode`) and is not asked again.

### The modes

| Mode | Layout | Namespace | When to use | Example |
|------|--------|-----------|-------------|---------|
| **Flat** (default) | `flat` | none — `.roots/` directly | Single project, few/no embedded remote sources. The common case. | `.roots/context.md`, `.roots/tasks/` |
| **Source** | `namespaced` | `.roots/{module}/` | Multi-module source repo (source of truth of several modules) | `.roots/meli_oerp/` |
| **Client branch** | `namespaced` | `.roots/{context}.{project}/` | Client branch that consumes/embeds one or more sources | `.roots/17.0.sh.acme/` |
| **Workspace** | `flat` root + `geoecon/` etc. | coordinates N repos | The `.roots/` lives in the folder that **contains** several repos and indexes/relates them (it does not document a project). | `.roots/forest.json`, `.roots/<grove>/` |

> The **Source** and **Client branch** modes are both `namespaced` and share the multi-source machinery described below (embedded sources, `_sources.json`, precedence cascade, conflict namespace, promotion). The **Flat** mode does NOT use any of that — jump to "Flat mode" if your repo is a single project. The **Workspace** mode operates *above* the repos (each with its own mode) — see "Forest Model".

### Flat mode (simplified — default)

The most common case: **one repo, one project, one memory**. `.roots/` carries the files directly, without a namespace subdirectory:

```
.roots/
├── _meta.json
├── roots_seed.md
├── context.md
├── journal/        (diary, notes, changelog)
├── tasks/          (todo, tasks)
├── debug/          (errors-log, fixes-log, migrations)
├── design/         (decisions, sketchbook)
├── docs/           (architecture, glossary, commits, ...)
├── hooks/
├── skills/
└── workbench/
```

**When to use Flat:**
- The repo is a bespoke project/product, not a source module consumed by N clients.
- You won't **embed the `.roots/` of other sources** (`sources/`) — or there are very few and you reference them by hand.
- You don't maintain **multiple versions/clients in parallel** in the same working tree.

**What Flat does NOT bring** (and doesn't need): the `{context}.{project}/` subdir, the `sources/` + `_sources.json` system, the precedence cascade, the conflict namespace. All that is machinery for multi-source; in flat it is ceremony without value.

**Context in Flat:** a flat repo **can still declare** its `context_format` / `context_parsed` in `_meta.json` (e.g. "Odoo 17.0, dev") so the agent can reason about the environment — **without** encoding it in the path. Context is *metadata*, not *layout* (see "Context Format Registry").

`_meta.json` includes `"layout": "flat"` + `"working_mode": "source"` (a flat is a source collapsed to a single project).

### When flat vs namespaced? — the rule

The layout is NOT decided by the framework ("it's Odoo → namespaced"). It is decided by **a single question: do I need to keep the memory of multiple contexts alive at the same time?**

- **No** → **Flat.** A project that evolves forward. The old version becomes history (git + `journal/changelog` + `debug/migrations.md`), not a parallel namespace you keep consulting.
- **Yes** → **Namespaced.** Three typical triggers:
  1. **Multi-source:** you embed the `.roots/` of N source modules (hybrid client).
  2. **Parallel multi-version/client:** the same code maintained on Odoo 16 for client A and 17 for B, simultaneously.
  3. **Migration** (see "Migration mode"): during the window, two versions coexist.

Most bespoke repos (one product, one version, going forward) are **Flat**. Namespaced is for reusable sources and for software houses that maintain many clients/versions in parallel.

### Migration mode (flat → temporary namespaced → collapse)

A migration (e.g. Odoo 17 → 19) is a *temporary* case of "concurrent multi-context memory". A normally **flat** repo can **temporarily fork** to namespaced for the transition, and **collapse back** when finished:

```
# Before (flat, in production on 17):
.roots/                          ← live project memory on 17

# During the migration (temporary namespaced):
.roots/17.0.{infra}/             ← fork of the 17 memory (reference: "how it works today")
.roots/19.0.{infra}/             ← new memory accumulated while migrating

# After (collapse to flat on 19):
.roots/                          ← 19 promoted to flat; 17 archived (git history + migrations.md)
```

**Why the namespace helps here:** `{major}.{minor}` is exactly the axis the migration changes. Splitting the memory along that axis lets you:
- Keep `.roots/17.0/` **intact as the source-of-truth of the current behavior** while you build 19.
- Let the agent read **both** without confusing them (don't apply a 17 fix to a 19 case; the ADRs stay tagged by version).
- Treat the migration as a **memory fork**: the decisions that survive are migrated, the version-specific ones are re-evaluated.

When closing the migration, **you collapse back to flat**: you promote `19.0/` to the `.roots/` root and archive `17.0/` (its historical value lives in git + `debug/migrations.md`). You don't stay namespaced forever if you have no other trigger (multi-source / multi-client).

### Hybrid multi-source model

> Applies to the **namespaced** modes (Source / Client branch). It does NOT apply to **Flat**.

A client project is always a **hybrid of one or more sources**. The client's `.roots/` is not an island — it references and embeds the `.roots/` of each source it consumes:

```
.roots/17.0.sh.acme/                    ← client branch
    _meta.json                           ← client manifest
    _sources.json                        ← registry of linked sources
    roots_seed.md                        ← self-contained seed
    journal/                             ← client's own journal
    tasks/                               ← client's own tasks
    debug/                               ← errors of the client context
    sources/                             ← copies of each source's .roots/
        meli_oerp/                       ← copy of .roots/meli_oerp/
            context.md
            journal/
            debug/
            skills/
            docs/                        ← manuals, technical documentation
        odoo_moldeo_sync/                ← copy of another source
            context.md
            journal/
            ...
```

**Why embed the sources?** Because the client's agent has full access to the source's knowledge:
- Reads `docs/` → knows how the module works for the end user
- Reads `debug/errors-log.md` → knows already-diagnosed errors and their fixes
- Reads `skills/patterns.md` → knows which patterns to follow and which anti-patterns to avoid
- Reads `tasks/` → sees whether there is work in progress in the source that could collide
- Reads `journal/diary.md` → knows whether a recurring topic was already discussed and what was decided
- Reads `design/decisions.md` → understands WHY an architecture decision was made

### `_sources.json` — Manifest of linked sources

Each client branch maintains a `_sources.json` file that registers its sources:

```json
{
  "sources": [
    {
      "source_id": "meli_oerp",
      "source_version": "1.6",
      "linked_at": "2026-05-10",
      "linked_by": "claude",
      "upstream_url": "github.com/your-org/your_suite",
      "roots_path": "sources/meli_oerp/",
      "sync_include": ["docs/", "debug/", "journal/", "tasks/", "skills/", "design/"],
      "sync_exclude": ["workbench/"],
      "last_sync": "2026-05-10"
    },
    {
      "source_id": "odoo_moldeo_sync",
      "source_version": "1.6",
      "linked_at": "2026-05-08",
      "linked_by": "claude",
      "upstream_url": "github.com/your-org/your_tooling",
      "roots_path": "sources/odoo_moldeo_sync/",
      "sync_include": ["docs/", "debug/", "skills/"],
      "sync_exclude": ["workbench/", "journal/"],
      "last_sync": "2026-05-10"
    }
  ]
}
```

| Field | Description |
|-------|-------------|
| `source_id` | Name/path of the source module |
| `source_version` | Seed version of the source at the time of linking |
| `linked_at` | Linking date |
| `linked_by` | Who linked it (agent or user) |
| `upstream_url` | Public repository of the source (if any) |
| `roots_path` | Relative path inside the client `.roots/` where the copy lives |
| `sync_include` | Folders to sync (empty = all) |
| `sync_exclude` | Folders to exclude from the sync |
| `last_sync` | Last synchronization date |

### Precedence cascade

When there are conflicts between the client and its sources, precedence is top to bottom:

```
Level 1 (highest priority):  .roots/17.0.sh.acme/            ← root client
Level 2:                      .roots/17.0.sh.acme/sources/X/  ← embedded source
Level 3 (base):               X/.roots/                       ← original source
```

The client **always wins**. If the client defines a pattern or skill that contradicts the source, the client's applies.

### Conflict namespace

When two sources define hooks, skills or patterns with the same name, a **namespace prefixed with the source** is used:

```
meli_oerp.discount_pattern        → PAT-001 of meli_oerp
meli_oerp_accounting.tax_rule     → pattern of the invoicing module
odoo_moldeo_sync.git_workflow     → workflow of the sync module
```

The agent that processes the repo's root `.roots/` (meta level) can:
1. **Compare** — did the `meli_oerp.patterns` of one client and another diverge?
2. **Promote** — if a client discovered a useful pattern, push it up to the original source
3. **Detect** — if a client skill overrides one from the source, the agent warns

### Discovery promotion

When the client discovers something valuable (pattern, fix, decision) that applies to all users of the source:

```
source .roots/  ──→  client .roots/sources/  ──→  client uses and adapts
                                                        │
                                                        ▼
root repo .roots/ ← aggregates all clients ← reviews with namespace
        │
        ▼
    worth it?  ──yes──→  promotes to the original source .roots/
               ──no──→   stays as a client override
```

**Rule:** promotion is **semi-automatic**. The agent suggests ("this pattern from acme applies to all clients, should I promote it to the source?"), the user decides.

When the client overrides a skill or pattern from the source, the agent records the override in the client's journal with the reason.

### Client Branch mode

The developer works on a branch derived from the source, adapting and configuring it for a specific client. The namespace isolates that client's history.

**Characteristics:**
- The namespace `{context}.{project}` follows the Context Format Registry format (see § below)
- Multiple clients can coexist: `.roots/17.0.sh.acme/`, `.roots/17.0.premise.farmacia/`
- When merging to the source, each client brings its `.roots/` without overwriting others'
- `_meta.json` includes `"working_mode": "client"`, `"context_format"`, `"context_parsed"`

**When it is used:**
- Implementation branches for specific clients
- Forks with customizations
- Testing/staging branches that capture environment context

### Source mode

The developer works directly on the module's source. It is the source of truth.

**Structure:**
```
.roots/
├── _meta.json
├── roots_seed.md
├── {module_a}/
│   ├── context.md
│   ├── journal/
│   ├── debug/
│   └── ...
└── {module_b}/
    └── ...
```

**Characteristics:**
- No extra namespace — modules go directly under `.roots/`
- It is the project's canonical `.roots/`
- `_meta.json` includes `"working_mode": "source"`
- Can receive contributions promoted from client branches

**When it is used:**
- Main development branch (e.g.: `19.0`, `main`)
- Canonical repository of the module
- Source maintenance without client context

### Mode detection on seed-process

When running `on-seed-process` for the first time (bootstrap), the agent determines the layout. **The default is Flat** — it does NOT ask if the repo is a single project. The agent only asks when it detects **namespaced signals**:
- The repo is a **reusable source module** (consumed by other projects/clients), or
- It will **embed the `.roots/` of other sources** (`sources/`), or
- It maintains **multiple versions/clients in parallel**, or
- It is entering a **migration** (see Migration mode).

Without those signals → Flat directly, without asking. With signals, the agent asks:

```
I detected signals of a multi-source/multi-client setup. Which layout do I use?

0. Flat (default) — One project, one memory. .roots/ directly, no namespace.
   → No subdir is created. (Optional: declare context_format in _meta.json.)

1. Source — Multi-module source repo (source of truth of several modules).
   → .roots/{module}/ is created per module.

2. Client branch — Client branch that consumes/embeds sources.
   → .roots/{context}.{project}/ is created with an isolated namespace.
   → It will ask: context_format (Odoo/generic/custom) + sources to link.
```

The answer is persisted in `_meta.json` (`layout` + `working_mode`) and **is not asked again** in later sessions. A Flat repo can become namespaced later (e.g. when starting a migration) — see Migration mode.

### Merge between modes

| Scenario | Behavior |
|-----------|----------------|
| Client A → Source | `.roots/{context}.{client_a}/` coexists with `.roots/{module}/` — they don't overwrite each other |
| Client A + Client B | Each client has its namespace, they coexist without conflict |
| Client → Client (same namespace) | Standard git merge — the append-only files (diary, errors-log) resolve naturally |
| Source → Client | The client embeds the source's `.roots/` in `sources/` — it is a reference copy |
| Source updates → Client | The agent detects a diff between the embedded source and the original source, proposes a sync |

**Merge rule:** when detecting multiple namespaces in `.roots/`, **do not consolidate automatically**. Each namespace is an independent history. If the user wants to consolidate (e.g.: close a client branch and bring the learnings to the source), it must be explicit:

```
"Consolidate .roots/17.0.sh.acme/ → .roots/meli_oerp/"
```

The agent then:
1. Reads both `.roots/`
2. Proposes what to migrate (decisions, patterns, glossary are good candidates; diary and errors-log are contextual)
3. The user approves item by item
4. The selected content is merged
5. The client's namespace can be archived or deleted

---

## Context Format Registry

The `{context}` in `.roots/{context}.{project}/` (**namespaced** layout) is not a free string — it has **semantic structure per domain**, which agents parse to reason about the environment.

> **Layout vs metadata (v1.7):** the Context Format describes TWO independent things — (1) how the subdir is *named* when the layout is `namespaced`, and (2) the `context_format`/`context_parsed` *metadata* of `_meta.json`. A **Flat repo does NOT use the subdir**, but **can still declare** `context_format`/`context_parsed` in its `_meta.json` so the agent knows "this is Odoo 17.0, dev" without encoding it in the path. In other words: context can be **registered without namespacing**. The Registry below defines the formats; they apply to the metadata in any layout and to the subdir name only in namespaced.

### Registered formats

#### Odoo Context

**Pattern:** `{major}.{minor}.{infra}`

| Segment | Values | Description |
|----------|---------|-------------|
| `major` | `16`, `17`, `18`, `19` | Odoo major version |
| `minor` | `0`, `1`, ... | Odoo minor version |
| `infra` | `sh`, `premise`, `cp`, `vps`, `docker`, `dev` | Deployment infrastructure |

**Recommended infrastructure codes:**

| Code | Meaning |
|--------|-------------|
| `sh` | Odoo.sh (official PaaS) |
| `premise` | On-premise (client's own server) |
| `cp` | CloudPepper (third-party PaaS) |
| `vps` | Generic VPS |
| `docker` | Docker / containers |
| `dev` | Development / local |

**Examples:**
```
.roots/17.0.sh.acme/              → Odoo 17.0, SH, client Acme
.roots/16.0.premise.farmacia/     → Odoo 16.0, on-premise, client Farmacia
.roots/17.0.cp.tienda/            → Odoo 17.0, CloudPepper, client Tienda
.roots/18.0.vps.coop/             → Odoo 18.0, VPS, client Coop
.roots/19.0.dev.testing/          → Odoo 19.0, development, testing environment
```

The infrastructure codes are **semi-open**: the common ones are defined above, but the user can use custom ones (e.g.: `aws`, `gcp`, `hetzner`).

#### Generic Context (default)

**Pattern:** `{version}`

For non-Odoo projects or projects without a domain-specific structure:
```
.roots/v2.acme/                   → Version 2, project Acme
.roots/main.internal/             → main branch, internal project
```

#### Custom Contexts

Domains can register their own context format in `_meta.json`. The seed does not pretend to cover all frameworks — the community can contribute formats for Django, Rails, Next.js, etc.

### `context_parsed` in `_meta.json`

The `_meta.json` of each `.roots/` explicitly declares its context format so the agent can parse it:

```json
{
  "context_format": "odoo",
  "context_parsed": {
    "major": 17,
    "minor": 0,
    "infra": "sh",
    "project": "acme"
  }
}
```

This way the agent can reason about the environment (it knows it is Odoo 17 on SH) without guessing.

---

## Extended _meta.json

**Flat (default)** — the simple case; `context_format`/`context_parsed` are optional (metadata to reason about the environment, without namespacing):

```json
{
  "seed_version": "1.7",
  "created_at": "2026-05-30T00:00:00",
  "layout": "flat",
  "working_mode": "source",
  "lang": "en",
  "context_format": "odoo",
  "context_parsed": { "major": 17, "minor": 0, "infra": "dev" },
  "project": "mi_proyecto",
  "modules": ["mi_proyecto"]
}
```

**Namespaced (Client branch / multi-module Source)** — uses the subdir + multi-source machinery:

```json
{
  "seed_version": "1.7",
  "created_at": "2026-05-10T00:00:00",
  "layout": "namespaced",
  "working_mode": "client",
  "lang": "es",
  "context_format": "odoo",
  "context_parsed": {
    "major": 17,
    "minor": 0,
    "infra": "sh",
    "project": "acme"
  },
  "project": "17.0.sh.acme",
  "modules": ["meli_oerp", "meli_oerp_stock", "odoo_moldeo_sync"],
  "sources": ["meli_oerp", "odoo_moldeo_sync"]
}
```

| Field | Flat (default) | Source | Client branch |
|-------|----------------|--------|---------------|
| `layout` | `"flat"` | `"namespaced"` | `"namespaced"` |
| `working_mode` | `"source"` | `"source"` | `"client"` |
| `lang` | working language (default `"en"`; **auto-detected** on existing deployments) | same | same |
| `context_format` | optional (metadata) | optional | `"odoo"`/`"generic"`/custom |
| `context_parsed` | optional (metadata) | optional | parsed object |
| `project` | project name | project name | `"{context}.{project}"` |
| `modules` | project modules | source modules | client modules |
| `sources` | usually absent / `[]` | not applicable (it is the source) | linked source_ids (ref. `_sources.json`) |

> `layout` absent ⇒ assume `"flat"` (back-compat: pre-v1.7 `.roots/` without `layout` that have files directly under `.roots/` are already flat in fact).

---

## Language & glossary (i18n)

> **The canonical seed is written in English.** But the language of the *memory you write into a `.roots/`* is a **per-deployment** choice that the seed must never override. This section defines that contract. The goal is **zero noise**: updating the seed must not change the language a project already writes in.

### Two separate things

1. **The seed's language** — `roots_seed.md`, `manual.md` and the rest of the toolkit are **canonical in English** (single source that evolves; one language to maintain).
2. **A deployment's working language** — each `.roots/` writes its memory (context, journal, decisions, glossary…) in **one** working language, recorded in `_meta.json.lang` (BCP-47 short code: `"en"` default, `"es"`, `"fr"`, …). **Code and technical identifiers are always English regardless of `lang`** (field names, module names, commands).

These are independent: an English canonical seed can drive a `.roots/` that is written entirely in Spanish.

### The language-lock rule (no noise)

- **New deployments** are born in **`en`** by default (the seed is English). The agent only asks if the user signals another language up front.
- **Existing deployments** keep their language. On seed-process the agent **auto-detects** the language of the existing `.roots/` content and **persists** it to `_meta.json.lang` if absent. A `.roots/` already written in Spanish stays `"es"` — the agent keeps writing Spanish in that project.
- **Updating / re-distributing the seed NEVER translates or rewrites existing memory.** `on-seed-update` only refreshes the canonical `roots_seed.md` copy (English) and the `glossary/` tables. Prose already written in a project is left untouched. The English-ification of the canonical seed is **not** a migration of your projects.
- **Switching language** of a deployment is **explicit and rare** (`"set this .roots/ to en"`); it is never implied by a seed bump.

### Auto-detection (on seed-process, step 0b)

```
if _meta.json.lang exists        → use it, do not ask, do not re-detect
elif .roots/ already has content → detect dominant language of existing
                                    *.md prose (context.md, journal/, decisions…)
                                    → persist to _meta.json.lang  (NO rewrite of content)
else (brand-new .roots/)         → default "en"  (ask only if the user signals otherwise)
```

The detection is a one-time stamp: once `lang` is set it is authoritative and the content is never machine-translated as a side effect.

### The glossary system (`glossary/`)

The cross-language **Forest vocabulary** lives in the seed's `glossary/`:

| File | Role |
|---|---|
| `glossary.json` | **Canonical** source of truth. Key = English slug; each term has `en`/`es`/`fr` (`term` + `def`), a `category`, and `see_also`. |
| `gen.py` | Generator (stdlib only) → emits one `GLOSSARY.<lang>.md` table per language. `--check` guards staleness. |
| `GLOSSARY.{en,es,fr}.md` | **Generated** tables — do not edit by hand. |

English is primary (the key); `es`/`fr` are translations and may lag (a missing one falls back to the English term, flagged). This gives an agent or human writing a project's `.roots/` in any `lang` a **consistent rendering of the model's terms** (Roots, Grove, Tree, modes, axes…). It is distinct from a project's own `docs/glossary.md`, which holds **domain** terms in that deployment's `lang`.

> **To add/curate vocabulary:** edit `glossary/glossary.json`, run `python3 gen.py`, commit the regenerated tables. To add a language: extend `meta.languages` + `gen.py` headings.

---

## Tool Compatibility

### Philosophy

`.roots/` is **tool-agnostic by design**. The structure is plain files and directories — any AI tool that can read files can use it. Portability comes from the **simplicity and clarity of the description**, not from automatic translations.

### Main tools with known compatibility

| Tool | Integration point | Merge strategy |
|-------------|---------------------|---------------------|
| **Claude Code** | `.claude/` + `CLAUDE.md` | File-based — reads `.roots/` directly. Bridge via `CLAUDE.md` (see § Integration) |
| **Codex** | `AGENTS.md` + `.agents/skills/` + `.codex/agents/` | File-based — `AGENTS.md` is the bridge (Claude Code imports the same file); skills and subagents activated by `sync-agents-skills.sh` (see § Integration → Codex) |
| **Antigravity** | native | File-based — direct support of `.roots/` |
| **VS Code + Copilot** | `.github/copilot-instructions.md` | Instruction-based — reference `.roots/` from instructions |
| **Cursor** | `.cursorrules` | Instruction-based — reference `.roots/` from rules |

### Merging Strategies

Each tool integrates context differently:

- **File-based**: The tool reads files from `.roots/` directly at session start (Claude Code, Antigravity)
- **Instruction-based**: The tool needs a pointer file that references `.roots/` (Copilot, Cursor)
- **Hybrid**: The tool has native support + a configuration file

### Extensibility

- **Maximum 5 main tools**, 10 cap in the seed — the rest is community
- Additional integrations can be contributed as skills in the upstream (`ctmil/roots_seed`)
- The idea is that the description be so clear and simple that any new AI understands it without translation
- Always think in terms of an **infinite progression of AIs** — the references to the 5 main ones serve to situate future tools

---

## Complementary toolkit (`scripts/` + `skills/` + `tools/`)

The `.roots/` structure is **tool-agnostic** and stands on its own, but persistent memory does not live in thin air: it lives in **repos**. The seed is published alongside a toolkit that mounts that substrate, improves it and visualizes it. These tools are **complementary and optional** — they don't change the `.roots/` format; they operate it, enrich it and expose it.

> **Principle:** the toolkit is **referenced, not inlined**. Each tool is self-contained, with its own README, and evolves apart from the spec. This section systematizes the concept and points to the directories; the code lives in them.

### `scripts/` — mount and operate the fleet

`.sh` templates copied to the root of a **workspace** (the folder that contains the repos) that build the physical substrate of the memory with the **bare + worktrees** pattern (one `.bare` per repo, one worktree per version/branch — shared git objects, optimized local space):

| Script | Role |
|--------|-----|
| `setup-module.sh` | Clones a repo as bare + worktrees per branch |
| `setupbranch.sh` | Adds a worktree for a branch (auto-detects existing/new) |
| `dashboard.sh` | Launches the viewer (`tools/forest-dashboard`) pointing at the workspace |
| `leaf-fall.sh` | Leaf fall: `status` · `sweep` · `compost` over `workbench/leaves/` (§ *Workbench*). **Warns, never blocks** |
| `autopoda.sh` | Branch shedding: `status` · `prune` · `fall` · `unpublish` `<tree>` — dry worktrees pruned at 14 days, local refs fall at 90, each leaving a ring with the GB recovered (§ *Autopoda*). Dry-run unless `--apply` |
| `work-claim.sh` | Work semaphore: `check` (`--self` probes the prober) · `take` · `touch` · `release` · `list` |
| `sync-lock.sh` | Sync semaphore over a Tree's worktrees: `check` · `acquire` · `release` · `list` |
| `roots-skills-save.py` | Saves in `.roots/` every skill and agent designed in a tool's folder, by itself (§ *Agents and skills*) |
| `roots-public-guard.py` | Before a push to a public repo: stops private information and undeclared inner process (§ *Privacy*) |
| `roots-pseudonyms.py` | Private names ↔ codes, with the table in a private place; `clean` for the whole repo (§ *Privacy*) |
| `roots-seal.py` | Private material sealed with `age` for the people on a list: `seal` · `open` · `check` (§ *Privacy*). Needs age 1.3 or later |
| `roots-upstream.sh` | Contributions up to the public seed: `check` · `scrub` · `issue` · `url` (§ *Contributing to the upstream*) |
| `roots-report.py` | **The whole forest at once**: every Tree x Branch, ranked by what can still be **lost** — uncommitted `.roots/` memory first, the bench weighted at zero. Prints its weights and the reason per row. Read-only git queries |
| `roots-seed-audit.py` | **Before re-distributing a bumped seed**: classifies every local copy as FIEL / BANNER / DIVERGE(n) / ORPHAN by hashing it *normalized* against every historical canonical, so an update does not delete contributions nobody sent up |

See `scripts/README.md`.

### `skills/` — reusable strategies (shared library)

**Cross-cutting** and well-designed skills that live in the seed to improve common strategies. They are the **shared** library, distinct from the `skills/` that each `.roots` has locally (`prompts.md`/`workflows.md`/`patterns.md` specific to the module): a module references or copies/adapts from here, and promotes back whatever turns out to be general.

First skills:

| Skill | For what |
|-------|----------|
| `odoo-module-merging.md` | Merge of branches/clients toward official Odoo repos: layered review, cross-version conflict patterns, `.roots` promotion |
| `md-to-pdf-reporting.md` | `manual.md` / `documentation.md` → PDF (pandoc / HTML+CSS / Odoo QWeb) — reporting base |
| `roots-suggest.md` · `roots-issue.md` · `roots-pr.md` · `roots-triage.md` | **The community family**: propose · report · merge · receive (§ *Contributing to the upstream*) |
| `roots-report.md` · `roots-seed-audit.md` | **The forest pair**: where is work that can still be lost, and which distributed copies of the seed are forks rather than merely stale |

See `skills/README.md`.

### `tools/` — apps on top of the memory

Applications that **read the `.roots`** and expose them. First of the toolkit:

- **`forest-dashboard/`** — navigable web viewer (cards → recursive drill-down, changes HERO + tabs for tasks/docs). Architecture in 3 layers: collector → `state.json` (reusable contract) → view. Designed as a **base to port to an Odoo backend** (e.g. `odoo_moldeo_sync`), where the same `state.json` is emitted from models and the hierarchy maps to a tree pattern (`odoo_moldeo_htree`).

See `tools/<name>/README.md`.

### Relationship with the spec

The toolkit assumes the bare+worktrees pattern, but the **`.roots/` format does not depend on it**: any project (a single repo, a single dir) uses the same memory structure without needing the toolkit. Adopt the tools if they help you; ignore them if your setup is simpler.

---

## Forest Model — workspace coordination (multi-repo)

> This section formalizes the **`workspace`** working_mode: a `.roots/` that does not document *a* project but **coordinates N repos** from the folder that contains them. It is the layer used by the toolkit's `scripts/` and the `forest-dashboard`. It **does not replace** the per-repo modes (Flat/Source/Client-branch) — it lives *above* them.

### When it applies

When you mount several repos together (bare+worktrees pattern) and need a place that **indexes and relates** the fleet without duplicating the memories that already live in each repo. The golden rule of the workspace level: **index and point, don't duplicate** — the root `.roots/` coordinates; the real memories stay in `<repo>/<worktree>/.roots`.

### Vocabulary (grows from the roots)

The metaphor starts at `.roots` and goes up:

| Term | Is | Example |
|---|---|---|
| **Roots** (`.roots`) | the memory/knowledge layer | `context.md`, `decisions.md`, `journal/` |
| **Forest** | the whole workspace — all coordinated repos | the folder that contains the repos |
| **Grove** | a **product/suite**: a cluster of Trees with a common function | Meli · OCAPI · GeoEcon |
| **Tree** | a **repo** (mounted bare+worktrees) | `meli_oerp`, `geoecon_map` |
| **Trunk** | the Tree's **deploy branches** — what production checks out; lives as long as the Tree, **never dries** | `main`, `17.0`, `lab` |
| **Branch** | a git branch / worktree of the Tree — a **task** branch is born, fruits and is designed to fall (§ *Autopoda*) | `claude/<task>`, `mapdev` |
| **Folio** (`folios/`) | the **leaf kept**: a document turned outward — published, exposed, seen | a landing page, a manual, a release note |
| **Leaf** (`workbench/leaves/`) | the **leaf shed**: an *ephemeral* session artifact; hangs from a Branch (a task), never from the Forest | a DOM snapshot, a verification capture, a raw API dump |

> Fits git: a worktree contains a *working **tree*** and the branches are *branches*.
> And *folio* is *folium*: **leaf**. Roots absorb, branches carry, leaves face the light — see
> § *Folios — the leaf*.
> **The first five terms are structural — they name what must stay. `Leaf` is the sixth, and it
> names what must GO** (§ *Workbench*): an artifact with no place in the ontology ends up on the
> ground — measured once as 1929 loose files invisible to `git status`.

### The same shape at every scale

A person's forest, a client inside a workspace and a project of that person are **the same thing at different sizes**: a folder with
its `.roots/`, its own git and, if it needs them, others like it inside. What was learned to work at one scale works at all of them.

```
<forest>/                     git of the person: private
├── .roots/                   how THEY work: skills, agents, what is going on, forest.json
└── projects/                 ignored by the git above
    ├── <project-a>/          its own git
    │   ├── .roots/           what this project is and why, for whoever works on it
    │   └── ...
    └── <project-b>/          its own git, and the same again
```

1. **Each one is whole.** A project is born with its `.roots/` and its git, and is understood without the forest around it. It can be
   shared, moved to another person or closed, and nothing else moves.
2. **The one above points, it does not contain.** The forest's git ignores its projects and lists them in `forest.json`. Two gits
   never follow the same file: that is what keeps gits inside folders of other gits from becoming a problem.
3. **Access goes down one step at a time.** Sharing a project shares **its** roots, never those of the forest nor of its siblings.
4. **What a project cannot show, the one above keeps.** The kitchen of a public or shared project goes in the private forest,
   `.roots/<project>/`.
5. **Knowledge goes both ways, by copy and on purpose.** Skills come down to the project that needs them; what a project teaches goes up
   to the forest, clean of the particular case, and from the forest to the seed.
6. **It does not divide for its own sake.** A new level is worth it when it has its own life: other people, another pace, another
   destination. A piece inside a project is a folder until it needs to be on its own.

### Axes of each Tree (orthogonal)

A Tree is described with **independent** labels; don't confuse "what it is" with "who makes it", "where it lives" or "what it uses":

| Axis | Question | Cardinality | Values |
|---|---|---|---|
| `grove` | which **product** is it part of? | **1 primary** | Meli, OCAPI, Fulfillment, GeoEcon… |
| `also_groves` | does it co-belong to another product? (rare) | 0..N tags | only genuine co-membership, **NOT** dependency |
| `vendor` | who **creates/maintains** it? | 1 (ownership) | `moldeo-interactive`, `oca`, `odoo-sa`, `3rd-party` |
| `kind` | what **nature** does it have? | 1 | enum below |
| `org` | where does the repo **live**? (hosting) | 1 | the hosting org/namespace |

**`kind` enum:** `producto-suite` (end-user product) · `plataforma` (abstract base that others depend on) · `agregador` (deployment that nests modules from many Groves) · `external-upstream` (vendored, not authored by us: Odoo core, OCA) · `seed` (roots tooling/seed).

**`vendor` = ownership + optional profile:** `vendor` is a field of the Tree, NOT a structural node. Optionally each vendor/author/person has a profile in `.roots/vendors/<slug>.md` (its descriptive "own root") that ownership references. The same actor can be a vendor (author) and a Grove (product) without clashing.

### Relations = graph (the golden rule)

> **`grove` = "what it is" · edge = "what it uses" · `also_groves` = "also belongs to" (rare).**

**Dependencies are NOT modeled as membership or as nesting** — they are **edges** of a directed graph (DAG). A shared base (e.g. a `connector_api` platform) is **depended on by Trees of different products**; if the dependency were membership/hierarchy we would break the products (a node can't have two parents; a platform tag would mean both "is part of" and "depends on" at once).

`relations[]`: `{ "from": <tree/module>, "to": <tree/module/service>, "type": <type> }` — types: `depends-on`, `extends`, `integrates`, `relates`.

### `forest.json` — structured registry

It is the rename of `fleet.json`. The `forest-dashboard` reads `forest.json` (with fallback to `fleet.json`); **`fleet.json` is kept as a symlink** for compat with old tools or upstream forks. The array is still `repos[]` with `name`/`role`/`notes`; the new axes (`grove`/`vendor`/`kind`/`org`) are added as additional fields (an old tool ignores what it doesn't know).

```jsonc
{
  "vocabulary": "Roots > Forest > Grove > Tree > Branch",
  "groves":  [ { "id": "ocapi", "label": "OCAPI", "kind": "plataforma", "vendor": "moldeo-interactive" } ],
  "vendors": [ { "id": "moldeo-interactive", "label": "Moldeo Interactive", "profile": "vendors/moldeo-interactive.md" } ],
  "repos": [               // = Trees ('repos' key for compat with the dashboard)
    { "name": "meli_oerp_multiple", "org": "...", "grove": "meli", "vendor": "moldeo-interactive",
      "kind": "producto-suite", "role": "source", "worktrees": ["17.0"], "bare_size": "4.3M" }
  ],
  "relations": [
    { "from": "meli_oerp_multiple",       "to": "connector_api", "type": "depends-on" },
    { "from": "connector_api_fulfillment","to": "connector_api", "type": "extends" }
  ]
}
```

> The workspace level is registered in `_meta.json` with `working_mode: "workspace"`. The `forest-dashboard` **draws `relations[]` as a graph** in its *Forest map* tab.

### Sync semaphore (multi-session over the same source)

When several sessions (agentic or human) work over the **same worktrees** of a Tree
(a bare module + N branches/versions), one can overwrite **uncommitted** changes of another. To
coordinate without git commits or locks, the seed defines a **lightweight per-module semaphore**:

- **One flag per Tree, in the CONTAINER of its branches** (NOT recursive per branch — it would be slow and
  would leave *stale* flags if a session dies): `<wt_container>/<module>/.SYNCING`.
- **Content** (instant read/write): `FREE` (released) | `LOCKED|by=…|since=ISO8601|scope=…|task=…`.
- **Flow**: before porting/syncing a module cross-version → `check`; if `LOCKED` by another and
  recent, **wait**; if `FREE` → `acquire`, do the sync, `release` (leaves `FREE`).
- **Forest view**: `list` scans all the `.SYNCING` (there is no aggregate file to keep
  in sync — the per-module flags ARE the source of truth).
- **Stale**: a `LOCKED` older than a threshold (def. 2h) is considered abandoned and can be taken
  (`SYNC_FORCE=1`). Session identity via `SYNC_WHO`.
- The `.SYNCING` are **runtime** (out of git, not committed). Reference helper:
  `scripts/sync-lock.sh {check|acquire|release|list}`.

> Why container and not per-branch: a cross-version sync touches **all** the branches of the module,
> so the natural flag is at the module level (one file, fast), not 1-per-branch (N files, stale).

### `state/` — live operational memory

The folders of the base structure answer *what this module is* (`docs/`), *what was decided*
(`design/`), *what happened* (`journal/`), *what is broken* (`debug/`). None of them answers the
question a session actually opens with: **where does the work stand right now.** That is `state/`.

```
state/
├── comms.md              # the inter-session bus (below)
├── <topic>.md            # living context-card per open topic — rewritten, not appended
├── <audit>-YYYY-MM-DD.md # dated one-shots: audits, diagnostics, snapshots
└── *.secret, *.local.env # credentials — GITIGNORED, never committed
```

- **Context-card per topic** (`state/<topic>.md`): the durable hand-off between sessions on a piece
  of work that outlives one session. Unlike `journal/`, it is **rewritten in place** — it describes
  the *present*, not the history. Rule of thumb: if a new session would have to re-derive it by
  reading code and git log, it belongs here.
- **Dated one-shots** carry the date **in the filename**: they are snapshots, and a snapshot without
  its date silently becomes a lie.
- **`state/` vs `workbench/`:** `state/` is *our* current understanding (authored, **tracked**);
  `workbench/` is the local work surface — raw material, drafts and `leaves/` — and is **never
  tracked**. `state/` vs `journal/`: present vs past.
- **Secrets:** `state/` is where credential files naturally land, so the gitignore rule ships with
  the structure — and note that `.roots/` is otherwise **tracked wholesale**, so the exclusion has to
  be re-stated *after* the `!.roots/**` un-ignore or it does not apply:

  ```gitignore
  !.roots/
  !.roots/**
  # re-exclude AFTER the un-ignore, or these get committed:
  .roots/**/*.secret
  .roots/**/*.local.env
  .roots/**/secrets.local.env
  .roots/**/__pycache__/
  ```

> Everything a **public** repo's `.roots/` carries is published with it. Before making a repo public,
> grep its `state/` for hostnames, client names, account ids and tokens — see § *Public hygiene*.

### Inter-session comms (`state/comms.md` — point-to-point fallback)

The semaphore is a **mutex** (prevents two sessions from colliding on a module); it carries **no
information**. When a session or agent needs to *tell another* something durable and async — there
is **no live IPC between Claude sessions** — the seed defines a **file-based message bus**, the
**fallback channel** that always works because it is just a file in the repo:

- **One append-only log per repo/workspace**: `state/comms.md` (committed — survives sessions; lives
  beside the other `state/` docs). At the **workspace** level it coordinates the Forest; inside a
  Tree it is local to that repo.
- **Each message is a block, newest on top:**
  ```
  ## <ISO-8601> · from: <who> · to: <who|@all> · re: <topic> · status: open
  <body: what happened / what to keep in mind / what is requested>
  ```
- **Fields:** `from`/`to` = session/agent identity (reuse `SYNC_WHO`, or the branch/worktree it runs
  on). `to: @all` = broadcast. `status`: `open` → `ack` (read/seen) → `done` (resolved/obsolete).
- **Etiquette:**
  - On session start, and **before any push/sync**, READ `state/comms.md`; act on messages addressed
    `to: me | @all` with `status: open`.
    ⚠️ **This line alone does not work, and that is measured** — a reader existed and nothing obliged
    anyone to run it, so the bus was written and never read. Deliver the open messages **into** the
    session instead of asking it to fetch them: § *The delivery layer*.
  - To acknowledge, flip `status` to `ack` (or append a reply block under it); mark `done` when resolved.
  - Keep messages short and **link** to the detail (commit SHAs, files, other `state/` docs) — don't
    inline it. Prune `done` messages older than ~2 weeks to keep the log light.
- **Semaphore vs comms (complementary):** `.SYNCING` = *mutual exclusion* ("don't both touch module
  X"); `state/comms.md` = *information* ("here's what you need to know / a heads-up / a hand-off").
  Use the lock to avoid collisions, the bus to pass context.
- **Fallback discipline:** prefer a live channel (the human relaying, a shared ticket) when one
  exists; `comms.md` is the durable async default. It is point-to-point (`to: <who>`) **and**
  broadcast (`to: @all`); a hand-off between agents is just a message whose `body` says what was left
  half-done and where.

### Work semaphore — the second lock, and the one that protects the WORK

The sync semaphore above protects **worktrees**: that two sessions do not overwrite each other's
uncommitted files. It says nothing about the other collision, which is more expensive because it is
invisible: **two sessions working the same subject**. Nothing in a ticket tracker, a chat or a task
list says *"someone is already looking at this"* — and the day two sessions answered the same tasks,
neither found out until after both had posted.

- **One file per scope**, out of git (runtime state, like the `.SYNCING` flags — locks are not
  commits and must never produce merge conflicts): `<claim_dir>/<scope>.claim`.
- **Scope** is a flat identifier for the subject: `task-<id>`, `project-<id>`, `domain-<name>`,
  `module-<name>`, `client-<id>`.
- **Content**: `LOCKED|by=…|since=…|touched=…|session=…|loop=…|note=…`.
- **Flow**: before entering a front → `check`. Taken by someone else and fresh → **do not touch**:
  your contribution goes to the bus, addressed to the owner. Free → `take`, work, `touch` as a
  heartbeat on long runs, `release` at the end.
- Reference helper: `scripts/work-claim.sh {check|take|touch|release|list|mine|owner}`.

#### Two fields that change what "stale" means

A claim that has not been touched in a while used to mean *abandoned*, and the tool invited you to
take it. That is wrong half the time, and the wrong half is the expensive one — it steals work from
someone mid-task. Two fields fix it:

**`session=<tab>/<pid>/<uuid8>`** — because **`by=` is a ROLE, not a session**: several tabs share
the same owner name. With the pid, liveness becomes a **verifiable fact** rather than an inference
from elapsed time: does this session's runtime socket still exist? (More precise than signalling the
pid — a recycled pid has no such socket.)

| | Meaning |
|---|---|
| **ALIVE** | the session is running right now |
| **DEAD** | the claim belongs to a session that no longer exists |
| **`?`** | claim written before the field existed — compatible, not a verdict |

⚠️ **A liveness probe must detect ITSELF first.** A guessed socket path once reported **16 of 16
dead**, including the very session running the check — which reads as "16 abandoned fronts" and
invites stealing work from people who are working. If the probe cannot see its own session, it
reports `?`, never DEAD.

**`loop=<name>@<interval>`** — whether that front **gets looked at again by itself**, and how often
(`review@10m`, `deploy@1h`, `triage@on-demand`). It is **declared, not detected** (nothing in the
environment reveals a running loop), but it cannot lie for long: if the session is DEAD the value is
printed with a warning, and **every `touch` rewrites it**, so a loop that stops corrects itself.

> **The rule this changes:** **STALE + DEAD** = take it, no guilt. **STALE + ALIVE** = *someone is
> working and did not check in* → **do not take it**.

And the two fields answer different questions, so **read both**: `loop` says whether you can trust
the front to be revisited; **`touched` says whether it actually is being revisited — and what you
read is the SERIES, not one value**. A front beating every 19–20 minutes that has been silent for 43
is not "recent": it is **2.9× its own period**. ⇒ **a gap is judged against the front's own cadence,
never against a global threshold** (an 8-hour staleness limit arrives 24 times too late for a
15-minute loop).

⚠️ **A declared loop can die without a sound.** Recurring jobs scheduled *by a session* may
**auto-expire** (seven days in one common agent runtime) and never survive the session that created
them. Measured: a watch loop armed on day 1 stopped on day 7, and the front stayed **two days blind**
right after a message to a client that still needed verifying — with `loop=` still reading as if it
were alive until the next `touch`. ⇒ **write the expiry date in the front's plan when you arm the
loop, and have the last round before it renew it.** When a front looks "quiet" for days, list the
scheduled jobs **before** concluding nothing happened: *absence of rounds is not absence of news.*

### Environment semaphore — the third lock, and the one that protects the ENVIRONMENT

The sync semaphore protects **files**, the work semaphore protects **the subject**. Neither protects
a **shared environment**: one test checkout + one database + one service that every front deploys
to. It fails in the most expensive way — silently. Measured once: a front verified a feature on the
shared test environment; two days later another front **re-cloned the database from production and
re-pointed the checkout**. The verification was not stale, it was **gone — code and data** — and the
front's memory kept saying *verified*, with the exact commit.

- **One claim for the environment**, same shape and flow as the work semaphore: `check` before
  touching it; held by another → **do not touch**; free → `take <branch> "<note>"`, `touch` on long
  runs, `release` at the end. A shorter staleness window than for subjects (hours, not a day).
- **Moving the environment goes through the script, never by hand**: one command that does
  fetch + checkout + update + restart **under a file lock**, respects the claim, and **leaves a seal**
  (who, when, which commit, which modules).
- **A refresh/re-clone asks and seals**: it erases every front's work at once, not just yours.
- ⚠️ **It coordinates, it does not authenticate.** When every session reaches the server as the same
  user, the `who` is *declared*. **The authoritative record is the SEAL**: if the current commit
  appears in no seal, someone moved the environment from outside — say so in `status`. Real
  enforcement needs one OS account per session; that is a human decision, not a script's.
- **A broken or missing semaphore LETS THROUGH, and says so.** It never freezes the environment for
  everyone.
- **Before acting on a verification made earlier — yours or another front's — re-measure the
  environment** (current commit, installed version, the tables/fields you expect). The memory saying
  *verified* is not evidence that it still is.

---

## The delivery layer — a memory that is not delivered does not exist

> **New in 1.19, and it is the reason for the version.** Everything above solves how memory is
> **stored**: where a decision goes, how a front is claimed, where a message is left. All of it
> assumes the reader will **go and get it** — and measured on a live Forest, that assumption is
> false.

Three independent failures, same shape:

| What was written | What happened |
|---|---|
| *"On session start, READ `state/comms.md`"* | the bus was written and never read: a reader command existed, and **nothing obliged anyone to run it** |
| A project's reasoning rules, dated and restated | a whole session violated five of them **with the documents open** |
| § *Contributing to the upstream* (since 1.4) | fifteen versions as prose, invoked by nothing |

The cause is not negligence, and this is the part worth internalizing: **documents are selected by
TOPIC, and normative documents do not compete in that selection** — they do not talk about the topic,
they talk about the *form* of the work. So the document that would have prevented the error is
exactly the one that does not get opened while making it.

> **A rule in a file nobody loads does not happen.**
> ⇒ The memory must not be **searched**: it must **ARRIVE**.

### The three invariants of a hook that runs

A hook in `hooks/` (see the base structure, and the templates at the end of this document) is a
**written protocol** — a contract for what to do at a given moment. This section is about the other
half: **making that moment fire by itself**, in whatever harness runs the agent. The seed already
said the bridge existed (§ *Integration with CLAUDE.md and Claude Code*: *"the logic lives in
`.roots/`, the trigger in `.claude/`"*) — what it never said is **which triggers are worth wiring,
and how they must behave**, which is what the rest of this section is.

1. **INJECT, don't block.** A hook that interrupts the work costs more than the problem it solves and
   ends up bypassed (the same reason leaf-fall hygiene warns instead of rejecting a commit). What it
   does is **put the text in front of the agent** at the moment it is needed.
2. **Everything inside try/except: a hook that breaks is worse than a hook that is missing.** It must
   fail silently and let the session continue; a coordination layer that can take the session down
   will be removed after the first bad day.
3. **The registry is data, not code.** Which project maps to which normative document lives in a
   small map file; adding one is adding a line, never editing the hook. Four copies of the same
   credential-reading block once meant a rename fixed one and left its sibling open.

### The four deliveries worth having

| Delivery | Fires on | What it puts in front of the agent |
|---|---|---|
| **Inbox** | every prompt | the claims this session holds + the **open** bus messages addressed to it |
| **Manifest** | every prompt | the normative document of the **active** project — the rules of *form* |
| **Minutes** | before context compaction | a **record** of the session, written from the transcript |
| **Context guard** | every prompt | a two-step warning **before** the context fills, not after |

**Inbox — and its routing rule.** A bus entry reaches a session if its `to:` names that session **or
any scope the session holds a claim on**. That indirection is what makes the bus usable: another
session can write to `@client-42` **without knowing which tab is handling it**, and it lands on
whoever holds the claim. Resolved entries are marked closed and stop being delivered.

**Minutes — the one that protects the human.** When the context is compacted, the summary is written
**by the agent**, which makes it precisely what the human cannot audit: if the agent was wrong, the
summary inherits the error and becomes the only surviving version of events.

> **The minutes are not a summary, they are a RECORD.** They come from the transcript and list
> verifiable facts — what was asked, what commands ran, which files changed, which commits went out,
> which messages were posted and with what id. No narrative. **If the minutes and the agent's account
> disagree, the minutes win.**

They **append** per session (one compaction does not overwrite the previous one) — the point is the
whole series.

**Context guard.** Until it existed, the only signal that the context was full was **the compaction,
already done**: the warning arrived after the damage. Two thresholds (warn / cut), the measurement
delegated to a script instead of duplicated, and — like everything here — **it does not block**.

### The index budget — a memory that does not fit is not delivered

*(1.36)* The deliveries above assume that what is written **arrives**. One more failure has the same
shape and no hook catches it: the **memory index** — the single file a harness loads every session so
the agent knows which memories exist — has a **load budget**, and past it the harness cuts at a whole
line and loads the head. Nothing errors; the tail is never read. Measured on one live forest: an index
of 271 lines of which **125 were loaded** — 146 entries written, committed, and delivered to nobody,
while everything still *looked* written down.

- **The budget is in characters, not bytes** *(1.39: precisely, UTF-16 units; most emoji count as two)* (in the measured harness: 25,000 of whole
  lines joined by newlines, and at most 200 lines). Accents and emoji make bytes and characters
  diverge, and a byte count puts the cut in the wrong place. Other harnesses have other numbers:
  measure yours once, then pass them.
- **An index line is a POINTER, not the fact.** One line per memory, short (≈ 200 characters), with
  the detail in the memory's own file. Entries that tell the whole story in the index are what pushes
  the rest out.
- **Topic indexes.** *(1.39)* Keep in the main index what is always true; move what belongs to ONE topic to
  `index-<topic>.md` and leave one line at the top: *before touching X, open this*. Move entries whole, check that
  every link that existed is still reachable, delete nothing. The cost is real: a moved rule arrives only if
  the agent opens its index, so a rule that must always hold stays in the main one.
- **Wire it.** *(1.39)* `roots-memory-check.py --hook` as a `UserPromptSubmit` hook (recipe in the skill): silent while healthy,
  one warning per session from 90 % on.
- **Measure it, don't trust it:** `scripts/roots-memory-check.py --index <file>` (or `--claude` for
  Claude Code's auto-memory) reports the line where the cut falls, how many entries never arrive and
  the longest ones. It **warns and never blocks**; trimming is a human decision, and consolidating is a
  separate job (archive, never delete — and with a commit).

### The tool's own memory is not the memory

*(1.40)* Assistants keep notes of their own, in a folder of theirs, on one machine, usually outside any repository and out of the
person's sight. Measured on one live forest: 949 files that no clone, no colleague and no other tool could see. It is convenient
and it has the same defect as a skill that lives only in the tool's folder: **the person does not know what is remembered about
their work, cannot correct it easily, and loses it when they change tool or machine.** So:

- **What concerns the work goes in `.roots/`**, where the person sees it, corrects it and takes it with them. The tool's memory may
  keep a pointer.
- **The tool's memory is for what is personal** to that person and that machine, and it does not go to a shared repo.
- **The person can ask at any time** "what do you remember about this, and where is it written?", and the answer is a path, not a summary.
- **A memory says who said it and when.** What the person decided and what the agent inferred are not the same thing (below).

### Provenance and the human lock

*(1.36)* A rule the human dictated and a note an agent wrote on its own initiative look identical on
disk, and an agent that "improves" its memory will rewrite both. Two **optional** front-matter keys
make the difference visible — at the top level, or inside an existing `metadata:` block if the
harness has a schema:

```yaml
origin: human      # human = dictated by the human · asked = written by an agent when asked
                   # unasked = written by an agent on its own initiative
lock: human        # pinned: no agent rewrites it — to change it, ask the human
lock_hash: sha256:3ee4015eeebb   # written by `roots-memory-check.py --stamp FILE` (a HUMAN action)
```

- **`lock: human` is a contract for agents:** read it, cite it, never edit it; propose the change
  instead — *(1.37)* where a board with Florum exists, as a topic in the project's Florum:
  `htree.py propose --forum N "Rule: <what changes>" -f <diff + path + lock_hash>`, so the change is
  seen, voted and accepted by the human instead of happening in a file. The `--stamp` that pins a file is run by the human, on purpose — an agent that stamps its
  own notes has turned the lock into decoration.
- **`lock_hash` is what makes the lock checkable outside git.** Harness memory directories are often
  not repositories; the hash of the body (whitespace-normalised) is the only evidence there. Inside
  git, the check adds uncommitted changes and the commits that touched the file in the last N days —
  listed for a human to judge, because the human may have made them.
- **`origin` measures how much of the memory nobody asked for.** It is not a quality judgement; it is
  the number that tells you whether a curation pass is due.

### Where this leaves the written hooks

They stay exactly as they are, and this section is what makes them fire. A `session-start` hook that
nobody triggers is documentation; the same hook delivered by the harness is behaviour. **Write the
protocol in `hooks/` · wire the moment in the harness · never let the wiring hold the rules** (the
harness changes, the memory should not).

---

## Folios — the leaf (the outward face)

> *Folio* is *folium*: **leaf**. The model had roots (memory, downward, private) and branches (git,
> the structure that carries) — and no leaf. This is the other half.

### Why it is a primitive and not a publishing feature

What separates `roots/` from `folios/` is **direction**, not material:

| | `roots/` | `folios/` |
|---|---|---|
| Direction | inward / down | outward / up |
| Visibility | private | exposed |
| Function | absorbs and retains | shows itself and **captures** |
| Material | the same markdown | the same markdown |

It is **the same document with two faces**. That is why publishing is not a pipeline bolted onto the
side of the memory: a `docs/manual.md` and its published page are not two artifacts to keep in sync —
they are the inner and outer face of one leaf. A project with no folios is not a different *kind* of
project; it is a project that does not show itself.

### A leaf hangs from a branch

You do not publish a project. **You publish a branch** — a version, a variant, a state. This falls
out of the model rather than being added to it: the folio carries the branch it is *of*, so a preview
of `ai/hero-v2` and the canonical page of `main` are two leaves of the same tree, not a page and its
draft. Merge the branch and the leaf follows; abandon it and the leaf falls.

### Photosynthesis: the return path

A leaf exposed to light **brings energy back down**. This is the half that publishing systems
usually lack, and it is what makes the difference between a distribution pipeline and something
alive: the reception of a published thing — who read it, what they asked, what they cited, who got
in touch, what they misunderstood — is **the only thing that enters a project from the outside**, and
by default it lands nowhere. It has to have a place, or the cycle is open and the tree only spends.

So each folio carries a **`reception.md`**, and what that reception *teaches* is promoted inward:
a recurring question becomes documentation, a recurring misreading becomes an ADR in
`design/decisions.md`, a demand becomes an entry in `tasks/`. That promotion is the energy reaching
the root.

### Structure

```
folios/
├── channels.yaml           # where folios publish: stages, approval, auto-promote
└── <slug>/
    ├── folio.md            # front-matter (below) + presentation-only body
    ├── sections/           # optional: the body split into ordered pieces
    ├── media/              # assets + media.yaml (renditions / profiles)
    └── reception.md        # THE RETURN: what came back, and what it taught
```

```yaml
---
slug: <url-slug>
title: <what it is called outward>
of: docs/manual.md          # the ROOT document this is the outer face of
branch: main                # the leaf hangs from a branch
state: draft | preview | published
channels: [site, print]
layout: <layout name>
seo: { title: ..., description: ..., image: ... }
---
```

### Rules

- **A folio is a view, not a second original.** The substance lives in the `.roots/` document named
  by `of:`; the folio adds only what is presentational — slug, layout, channel, SEO, ordering. The
  moment a folio holds content that exists nowhere else, you have two truths and the published one
  silently wins. (Same failure, same rule, as store↔activation in § *Agents and skills*.)
- **State is a gate, not a label:** `draft` → `preview` (visible, not announced) → `published`.
  Channels declare which states they accept; that is what makes a preview URL safe.
- **`folios/` is created lazily**, on the first thing you publish.
- **A public folio publishes its whole leaf** — media and `reception.md` included. Apply
  § *Public hygiene* before the first publish, and keep personal data out of `reception.md`:
  record *what was asked*, not who asked it, unless you have a reason to keep the identity.

### Where it sits next to the other folders

`journal/` is the past, `state/` is the present, `docs/` is what the thing *is* — all inward.
`folios/` is the outward face, and `reception.md` is the only inbound channel among them.
`workbench/` and `collective/` are the other two directions: raw material coming in, and influences
that stay. Together they close the cycle: **material in → memory down → structure up → leaf out →
reception back down.**

> Reference implementation: the models of a portfolio/publication platform (works, docs, releases,
> publications, layouts, channels, image profiles) are the same objects seen from a database instead
> of from files — see `recipes/design-forest.md`. Files-first inverts the ownership: the repo is the
> source of truth and such a platform becomes a renderer and an index over it, not the origin.

---

## Deploy discipline (git-first)

> The `.roots/` memory lives on repos; those repos end up **running somewhere**. This section is the
> minimum contract that keeps the two in step. It is not Odoo-specific and not fleet-specific: it
> applies wherever an agent can reach a server.

**The rule: a server is always *a commit*, with a clean `git status`.**

### The cycle
1. **A branch per task.** Cut `<agent>/<task>` from the deploy branch. Never work directly on it.
2. **Commit there.** The work is committed before it is deployed, not after.
3. **Deploy = the server does `git fetch` + `git checkout <commit>`** (or `reset --hard <branch>`).
   Nothing else.

### What an agent must never do on a versioned checkout
Writing files into a checkout that git tracks — `scp`, editing in place over SSH, applying a `.patch`
— leaves it **drifted**: modified files that were never committed. From that moment the next
`checkout`/`pull` conflicts, the next patch collides, and *nobody can tell what is actually running*.
The failure is not the drift itself; it is that it is **invisible until the next deploy**, and by
then the drifted state is the only copy of something.

**Code reaches a server only through git.** The single exception is administration and data work that
touches **no versioned file**: an application shell (seeds, queries, data writes), a service restart,
a backup. Code through git; data and admin through scripts.

### Two different pushes — do not confuse them

| Push | Confirmation | Why |
|---|---|---|
| **The work branch** (`<agent>/<task>`) | **automatic** | It is the agent's own branch. It backs up the work and affects nobody. |
| **Merge to the deploy branch / deploy to production** | **always confirmed with the human** | It affects every other session and the live system. |

An agent that asks permission to push its own branch is noise; an agent that deploys without asking
is a hazard. The line between them is *who else is affected*.

### Verify what is live, not what you remember
Before deploying, confirm the target is actually the machine you think it is and is actually up —
stored credentials and old notes outlive the servers they describe. After deploying, verify the
service answers, not just that the command exited 0: a compile check does **not** catch a missing
import that only fails at runtime.


### Monitoring measures DAMAGE, not the expected signal
A post-deploy watcher that only asks *"does the fix act?"* is **blind to damage — and worse than none,
because it returns PROVEN.** Measured once: the fix worked on its first case and was reported as
solved, while the deploy had left **most of the day's work stuck in an unprocessed state**; the
client reported it twice before anyone looked, because the session had no loop.
- **No deploy without the watch loop armed first.** The loop is part of the deploy, not the
  aftermath. A session that cannot hold a loop does not deploy — it hands the front over.
- Measure at fixed intervals (e.g. 15 min / 1 h / 4 h) **against the same window of the previous
  days**: the distribution of records by state (a jump in "unprocessed" is the alarm), invalid values
  (negative totals, broken prices), and lock/deadlock errors in the log.
- **"Zero cases" without traffic is not proof: without a denominator there is no measurement.**
- **Under damage: revert first, diagnose after.** And data repair is not computed by hand — clear the
  field and re-run the instrument that already exists, **one verified case before the batch**.
- Two technical causes that recur, worth checking in every review: **an amount defined at an
  aggregate level applied at a finer level without prorating**, and **a network call inside a database
  transaction** (it stretches the transaction and the damage comes from the latency, not the logic).

### A hotfix deployed from a branch lands in the SAME act
An emergency deploy made from a work branch leaves the deploy branch **behind what is running**. The
next ordinary deploy then reinstalls the old code — often without the upgrade step and without a log
line, because the installed version already looks newer. ⇒ **closing an emergency deploy includes
landing it on the deploy branch** (with the human's OK), or writing the pending landing down as a
blocker. *"Deployed" without "landed" is not done.* Footprint to sweep for: a branch whose version is
**greater** than the deploy branch's and which is **not an ancestor** of it.

---

## Instruments that lie plausibly

> 1.21 recorded seven ways two forest-wide commands lied before they were right, and the pattern under
> all of them: **every one returned a plausible answer.** This section keeps the cases that are not
> about one command but about **how an agent reads any instrument** — each measured once on a live
> forest, each invisible from the inside.

| The instrument says | What actually happened | The control |
|---|---|---|
| **"None found" / "not linked" / `0`**, for every row, neatly | The query **failed**: the error went to `stderr`, `stdout` was empty, and empty was printed as a negative result. A broken query fails for *all* rows, so the false finding is uniform — exactly the shape of a real one | The wrapper checks exit code **and** `stderr`, and returns `ERR: …`, never `""`. Count the same fact **by another path** before believing a uniform negative |
| **"Cause: connection down"** for hours | An upstream step returned empty, and the script's `else` branch **assigned a cause** to it — while the connection was being used by hand in the same console | **An `else` that names a cause turns any failure into THAT cause.** The instrument must distinguish *"could not connect"* from *"connected and got nothing"*; run by hand exactly what the instrument runs |
| **✓ sent** | The acknowledgement described **the command, not the effect**: an unsupported flag was sent *as the message body*, and the ✓ was printed anyway. Two messages never arrived — one for 2 days, one for 7 | After sending, **grep for a distinctive phrase of the body** at the destination. A ✓ confirms the entry was written, not that the payload travelled |
| **`ok: true`** from a write API | A wrong key name: the API accepted the call **and wrote nothing** | After any write, **re-read the field and compare**. The response proves nothing about the record |
| **"Checked: nothing new"**, then the action | The check and the action ran **in the same command**: the check printed a new message from the other side, three minutes old, and the post went out anyway, answering the previous one | **Check in one step, read its output, act in the next.** A verification that cannot stop the action is not a verification |
| **"The code does X"** about a repository | The folder read was a **worktree parked on another branch** (in the bare+worktree pattern this spec promotes, the directory named after a branch may have *any* branch checked out). A false finding, twice in one hour — the second while stating the rule | To assert anything about a branch, read **the ref**: `git show <ref>:<path>` / `git archive <ref>`. Never the folder. And a finding goes to the record only after that read |
| **"Not in memory — diagnose from scratch"** | The memory **index the agent carried in context was older than the one on disk** (the one loaded at session start had been rewritten since). Half a day was spent on a problem already solved and recorded | **Before an expensive diagnosis, search the memory on disk** (`ls`/`grep` over the memory folder), not your recollection of the index |

**The common rule:** an instrument's output is a claim about the world, and **it must be able to say
"I don't know"**. Where it can't, the agent adds the control — a positive case that must come back
positive, or a second path to the same fact — before the output reaches a decision or a person.

---

## Per-domain recipes (`recipes/` + `manual.md`)

The `.roots`/Forest model is not only for Odoo: the same primitives apply to software, design and narrative. The applied detail lives in `recipes/` (referenced, not inlined); the navigable front door is `manual.md`.

**Thesis:** three primitives are reused across N domains →

| Primitive | Code (Odoo) | Design (Folio) | Narrative/game |
|---|---|---|---|
| **vendor** | who maintains the module | the artist/user | the author/screenwriter |
| **`relations[]`** | `depends-on` between modules | prototype→layout, work→author | character→NPC, scene→scene, concept↔concept |
| **branch** | git branch | design variant (`prototype.branch`) | script arc (canon/what-if/playtest) |

Recipes (`recipes/`):
1. **odoo-suite** — `Grove = suite · Tree = module · relations = depends`.
2. **design-forest** — `1 vendor (artist) > N trees > designs`; bridge `ai_context_md` ↔ `.roots/context.md`.
3. **narrative-game** — domain pack `working_mode: narrative` (worldbible, entries, arcs=branches, **character skills ≡ AI skills**).
4. **token-economy** — see the next section.

> **Domain pack:** a domain overlay (extra folders like `worldbible/`, `arcs/`) on top of any base mode, marked in `_meta.json` (e.g. `working_mode: "narrative"`). Reuses the seed skeleton; does not replace it.

---

## Token economy & model benchmarking

The `.roots` saves tokens by design: **read by layers, don't reload the corpus every turn**. Applies to any `.roots`.

### Layer ladder

```
L0  cheap index       context.md · _meta.json · forest.json · MEMORY    (almost always)
L1  active slice      tasks/todo.md + _meta.current_feature + 1–2 docs   (the task)
L2  domain doc        drill on-demand: ONE file from docs/               (when needed)
L3  full corpus       read everything                                    (rare, explicit)
```
Rule: stay at the lowest layer that solves the task. `hooks/` and `_meta.current_feature` exist to load the right slice without sweeping everything.

### Formula (two readable numbers)

- **CER** (Context Efficiency Ratio) = `useful_tokens / loaded_tokens` — density of what was read.
- **FS** (Frugality Score) = `tokens_if_I_read_everything / loaded_tokens` — "I read 1/N of the corpus".
- **Tiers** (loaded tokens): trivial ≤5k (L0) · normal ≤20k (L0+L1) · deep ≤80k (L0+L1+L2) · full no cap (L3, justify).

### Benchmark + techniques

- `journal/benchmarks.md` — one row per session: `date · model · task · tokens_in/out · layers · FS · quality(1–5) · note`.
- `skills/model-techniques.md` — per-model distillate (when to use Opus/Sonnet/Haiku, prompt patterns, cache ~5min, when to delegate to subagents, when to move up to L3).
- Loop: **measure → distill technique → apply → measure**. The knowledge of how to spend tokens well is persisted, not relearned.

Detail: `recipes/token-economy.md`.

---

## Agents and skills — importable library (on-demand)

> The **skills** and the **subagents** (Claude Code format) form a **canonical library that grows** in `roots_seed/{skills,agents}/` and is **referenced** from this `roots_seed.md`. Each repo keeps its copy in **`.roots/{skills,agents}/`** — because **`.roots` always goes tracked/committed** (versioned, evolves, travels with the seed's distribution). `.claude/{skills,agents}/` is **activation only**: you copy there what you want Claude Code to use **generally**; it is local and **does not need to be tracked**.

**Two layers + base (don't confuse them):**

| Layer | Where | Tracked? | Role |
|---|---|---|---|
| **Store** | `<repo>/.roots/{agents,skills}/` | **yes** (with the repo) | where they **live** and evolve; local source of truth; copyable |
| **Activation** | `<repo>/.claude/{agents,skills}/` (Claude Code) · `<repo>/.codex/agents/` + `<repo>/.agents/skills/` (Codex) | no (local) | you copy here what you want to use; each tool reads from its own |
| **Base** | `roots_seed/{agents,skills}/` | yes (seed) | cross-client library everyone draws from |

**Why import on-demand:** the base can become huge. Not everything is preloaded in each client: the seed reports *what exists and where*; you copy to `.roots/` what that repo needs and **activate in `.claude/`** what you are going to use (fits the *layer ladder* of Token economy: the library is L2/L3, not L0).

**Lifecycle:**
1. **Design** in the workspace's `.roots/agents/` (or `.roots/skills/`); **activate** by copying to `.claude/` and test in real use.
2. **Promote** the tested version to the seed base (`roots_seed/{agents,skills}/`).
3. **Reference** here so every client discovers it.
4. In each client: the copy lives in its `.roots/` (tracked) and is **activated on-demand** in `.claude/` when needed.

**Subagent** (`<name>.md`): an expert persona with **its own context**, restricted `tools` and `model`. **Skill** (`<name>.md` in the store): a reusable procedure; an agent can use skills (e.g. `odoo-migrator` uses `odoo-module-merging`).

### File format, and the store↔activation conversion

```markdown
---
name: <kebab-case, matches the filename>
description: <what it is for + WHEN to use it + what it is NOT for, naming the sibling that owns it>
tools: Read, Grep, Glob, Bash, Edit      # agents only — least privilege; omit to inherit everything
model: opus | sonnet | haiku             # optional
---
<body: for an agent, its system prompt; for a skill, its procedure>
```

| | Store (`.roots/`) | Activation (`.claude/`) |
|---|---|---|
| Agent | `agents/<name>.md` | `agents/<name>.md` (same file) |
| Skill | `skills/<name>.md` (flat) | `skills/<name>/SKILL.md` (**directory**) |

| | Store (`.roots/`) | Activation for Codex |
|---|---|---|
| Agent | `agents/<name>.md` | `.codex/agents/<name>.toml` — **generated** (`name`, `description`, `developer_instructions` = body) |
| Skill | `skills/<name>.md` (flat) | `.agents/skills/<name>/SKILL.md` (same file as Claude's) |

> The Codex agent is the one place where activation is **not** a plain copy, because Codex wants TOML.
> It is still mechanical and one-way: `sync-agents-skills.sh activate` generates it, `check`
> regenerates and compares, and `harvest` never reads it back. Edit the `.md`, never the `.toml`.
> `tools` and `model` are Claude-only and are dropped (a Codex subagent inherits the parent's sandbox).

> ⛔ **A skill with no front-matter copies fine, activates fine, and is NEVER LISTED as a command.**
> It does not error — it is simply absent, which is the hardest failure to notice: you invoke it, the
> harness does not know it, and nothing anywhere says why. Measured in this very repo: **every agent
> had front-matter and not one skill did**, while this section already required it — so four
> commands written to be invoked as `/<name>` would not have been invocable at all. ⇒ `name` and
> `description` (with its negative routing) are **part of the artifact**, not decoration, and
> `sync-agents-skills.sh check` now reports their absence and exits non-zero, so a CI or a pre-commit
> catches it instead of a person noticing months later.

**Rule: activation is a copy, never a rewrite.** The store file carries the same front-matter as the
activated one, so the conversion is purely mechanical (`scripts/sync-agents-skills.sh`). The failure
mode this rule exists to prevent is real and silent: the two layers slowly become **two different
documents** — a long one in the store that nobody loads, and a short one in `.claude/` that is the
one actually running. Whenever they differ, the activated copy is what the agent believes.
**And saving is not a step somebody remembers.** A skill designed while working is born in the tool's folder
(`.claude/skills/`, `.agents/skills/`), and if nobody copies it, it belongs to one tool on one machine. `roots-skills-save.py`
saves in the store everything new or changed, by itself, as a session hook. If both copies changed it touches neither and says so;
if the text looks like it holds a key, it does not save it. What matters is that the store has them **all**: having one
stored and not active is fine, having one active and not stored is not.

```json
{"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command",
  "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/roots-skills-save.py\" --hook"}]}]}}
```

**A bridge is not drift.** An active skill may be a few lines that point to the full `.roots/skills/<name>.md`. The two then differ
on purpose, and no command copies the short one over the full one.

Run `sync-agents-skills.sh check` at session close; it exits non-zero on drift, and it also catches
the other leak — a skill that exists **only** in `.claude/` and is therefore **not versioned at all**.

### The domain triad (the shape this converges to)

Past a handful of agents, what emerges is not a flat list of helpers but **one triad per domain**:

| Piece | Form | Role | Does it act? |
|---|---|---|---|
| `<domain>-keeper` | agent | **owner** of the domain — you delegate a whole task to it | yes, with its own context |
| `/<domain>` | skill | **session framing** — loads state + topology and leaves the session primed | no, on purpose |
| `/<playbook>` | skill | one concrete **operation** (sync a grove, deploy, close a batch) | yes, step by step |

The framing skill is worth its own file precisely *because* it does not act: it is how a fresh
session (or a human) gets to "I know where the work stands" without reading the whole `.roots/`.
The keeper is who you ask; the playbooks are what it runs.

**A domain is not a repo.** It is the area a single owner should hold end-to-end — usually spanning
several Trees, and one Tree may serve two domains. The unit is the domain because that is the unit
of *who do I ask*. Template: `agents/domain-keeper.template.md`.

### Negative routing (the rule that keeps a catalog usable)

Beyond ~5 agents the orchestrator's failure mode stops being "no agent fits" and becomes **"several
look plausible"** — and a mis-routed task is worse than an unrouted one, because it runs. So every
`description` must close by saying what the agent is **not** for, naming the sibling that is:

> `…Use it for X, Y, Z. NOT for version migrations — that is `odoo-migrator`; NOT for tickets — that is the support keeper.`

Check it as a set, not one by one: read all the descriptions together and confirm that for any
plausible request exactly one agent claims it.

### Base catalog (`roots_seed/agents/`, `roots_seed/skills/`)

| Agent | For | Model |
|---|---|---|
| `bug-hunter` | diagnosis + minimal verified fix | sonnet |
| `grove-keeper` | keep a grove's branches in sync, in dependency order | opus |
| `designer` | UI/UX: layout, components, tokens, theming (Figma MCP) | sonnet |
| `odoo-architect` | architecture: models, inheritance, ADRs | opus |
| `odoo-migrator` | backport/forward-port between majors | opus |
| `domain-keeper.template` | **template** to derive one keeper per domain | opus |

| Skill | For |
|---|---|
| `roots-refresh` | closing step of a batch: bring the `.roots/` up to date across module·version |
| `allowlist-sync` | keep the permission allowlist in step with real usage and structure |
| `odoo-module-merging` | merge strategy across versions/clients |
| `md-to-pdf-reporting` | `docs/` → PDF reports |

> The Odoo pair is deliberately domain-specific: it is the worked example of the `odoo-suite` recipe,
> not a dependency of the seed. Domain keepers are **not** promoted to the base — they are derived
> from the template in each Forest, where the domains actually live.

---

## Seed distribution (mandatory)

**Rule:** each `.roots/` carries a copy of the seed that generated it, as `.roots/roots_seed.md`. It is not optional — it is the mechanism that makes the module self-contained and reprocessable.

### Why

1. **Self-contained:** if the module is extracted to another repo, the seed travels with it. Any AI/human who opens the isolated module has the spec to interpret and maintain the `.roots/`.
2. **Reprocessable:** when in doubt about conventions, the agent can re-read the local seed and reapply without depending on the canonical (which may have moved or not be accessible).
3. **Versionable:** the local copy reflects which seed version this `.roots/` was generated with. It allows detecting desync and migrating conventions when the canonical evolves.
4. **Auditable:** diff between the local copy and canonical = delta pending to apply to the module.

### Where the canonical lives

The seed's canonical lives in the module that maintains it. In this repo:

```
odoo_moldeo_roots/roots_seed.md   ← canonical (editable)
```

Every distributed copy carries the header:

```html
<!-- CANONICAL: odoo_moldeo_roots/roots_seed.md -->
<!-- This is a distributed COPY of the seed so the module is self-contained. -->
<!-- For permanent changes: edit the canonical and re-distribute to all .roots/. -->
<!-- For local experimental changes: add a footnote to this file. -->
```

### When to re-distribute

- **When creating a new `.roots/`** → copy the canonical with header (part of the module bootstrap).
- **When bumping the canonical version** → run `hooks/on-seed-update.md` → re-distribute to all the repo's copies.
- **When bringing in an external module that already has `.roots/`** → compare embedded seed vs canonical, resolve the delta.

### Distribution command (one-shot, tool-agnostic)

```bash
SEED="odoo_moldeo_roots/roots_seed.md"  # adjust per repo
HEADER='<!-- CANONICAL: '"$SEED"' -->
<!-- This is a distributed COPY of the seed so the module is self-contained. -->
<!-- For permanent changes: edit the canonical and re-distribute to all .roots/. -->
<!-- For local experimental changes: add a footnote to this file. -->

'
find . -type d -name ".roots" -not -path "*/node_modules/*" | while read -r dir; do
    { printf '%s' "$HEADER"; cat "$SEED"; } > "$dir/roots_seed.md"
done
```

---

## Workbench — the local work surface (and `leaves/`, the ephemeral level)

**Rule:** each `.roots/` carries a **`workbench/`** folder: the **work surface**. It holds raw
material, drafts, heavy assets and session evidence — and it is **entirely outside git**.

> **Corrected in 1.19.** Until 1.18 this section said the workbench was *the user's* folder, that the
> agent "does not invent content there", and that light files "can be committed". Two years of real
> use inverted all three: the agent is the one who works on the surface, and **a partially ignored
> workbench is how the repository silently fills up**. The rule is now one line: **the whole
> `workbench/` is out of the repo.**

### Why it lives *inside* `.roots/`

Because that is what keeps it **out of the visible versioned tree**. `.roots/` is the memory that
travels (another session, a fresh clone, a server needs it); `workbench/` is the surface that stays
on this machine. Putting it inside `.roots/` and ignoring it wholesale is what lets the two coexist
without ever mixing.

```gitignore
/*                      # ignore everything by default
!.gitignore
!.roots/                # BOTH lines are needed: git does not descend into an
!.roots/**              # excluded directory, so `**` alone re-includes nothing

# ...and the work surface goes back out, AFTER the re-inclusion or it does nothing.
# `**/` matches zero or more directories, so this covers `.roots/workbench/` and
# `.roots/<module>/workbench/` alike:
.roots/**/workbench/
```

> ⚠️ **And an idempotence guard that checks ONE marker silently withholds every rule added later.**
> A bootstrap that appends its `.gitignore` block only when some earlier marker is absent will skip
> the whole block on any workspace installed before the rule existed — so those workspaces keep
> versioning the work surface forever, and the installer reports *"already up to date"* while doing
> it. Check for **the rule you are about to add**, not for the block as a whole, and let the upgrade
> path add just what is missing.

> **Verify it, don't trust the line.** `git check-ignore -v <file>` names which rule actually decided,
> and `git add -A -n` lists exactly what would enter. A `.gitignore` that *looks* right and a
> `.gitignore` that *works* differ precisely where it costs most — and the first test written for
> this one was wrong, not the rule: it omitted `!.roots/`, ignored the whole memory, and looked like
> a bug in the convention.**If your check breaks something already measured as healthy, suspect the
> check.**

### What goes on the surface

| | Examples |
|---|---|
| **Incoming material** (the human shares it) | screenshots, mockups, PDFs, sample datasets, third-party files to study |
| **Work in progress** (the agent produces it) | drafts, scratch analyses, generated assets, heavy renders |
| **`leaves/`** — session evidence | DOM snapshots, verification captures, raw API dumps (see below) |

### Rules

1. **Both sides write here** — the human drops reference material, the agent works on it. What the
   agent must not do is treat it as memory: nothing durable lives *only* on the surface.
2. **The agent MUST review `workbench/`** at session start (see `session-start`) and on topic shift
   (see `on-topic-shift`). If there are new files, read them or mention that they exist.
3. **No mandatory format** — it is free space, it needs no internal structure.
4. **Everything here is deletable** without consequence. That is the contract, not an accident.
5. **Not redistributed** — unlike the seed, workbench content is local and is never copied between
   `.roots/`.
6. **If a material inspires a decision** → reference it from `design/decisions.md` (e.g. *"see
   `workbench/mockup-v3.png`"*). The decision is tracked; the material is not.
7. ⚠️ **Never carve an exception into the ignore.** If something on the surface deserves to be
   versioned — a tool, a preset, a reusable storyboard — **it does not get whitelisted: it MOVES**
   out of `workbench/`. One exception is how a work surface turns back into a tracked folder.

### `leaves/` — the leaf, the level that is *meant* to fall

> `Roots > Forest > Grove > Tree > Branch > `**`Leaf`**

The first five terms are **structural**: they name what must stay. None of them named what must
**disappear** — and *an artifact with no place in the ontology ends up on the ground*. Measured on a
live Forest (27 Aug 2026): **1929 loose files / 246 MB** at the workspace root, **invisible to
`git status`** because the `.gitignore` starts with `/*`. The origin of the mess was **a missing noun**.

A **leaf** is the **organ of exchange with the outside**: the instant a session touched something
external and kept the evidence. It hangs from a **Branch** — a task — not from the Forest, and its
life is the task's life.

**It is designed to fall.** Falling is not failure, it is a season. That reframes the cleanup: it is
not *"tidying up the mess"* (which is embarrassing, so it gets skipped) but **leaf fall** (which gets
scheduled).

> **Before the leaf falls, what it taught must already have gone down into `.roots/`.**

The fallen leaf becomes litter → humus → root food. So sweeping is not "throwing away": it is
**verifying that the finding already reached** the plan, the doc or the decision log. A leaf swept
with nothing extracted is a lost observation — and one that stays on the ground forever is lost too,
because nobody will read it. This is also *why* the on-task-start rule exists: **the leaf is the
by-product, the root keeps the nutrient.**

**Naming — one folder per front and date**, so sweeping can go by age with no human judgement:

```bash
export LEAVES="$ROOTS/workbench/leaves/$(date +%F)-<front>"   # absolute, always
mkdir -p "$LEAVES"
```

⚠️ **Never a bare relative name.** The `cwd` is the root of the workspace, and that is exactly where
the dirt lands (the 246 MB above got there that way).

**Sweeping** — `scripts/leaf-fall.sh`:

| | |
|---|---|
| `status` | counts the litter loose on the ground and what is already filed under `leaves/` |
| `sweep` | moves what is loose at the root into today's `leaves/` folder |
| `compost [days]` | lists leaves older than N days (default 30), candidates to delete |

**Hygiene WARNS, it does not block.** A check that rejects a commit ends up bypassed with
`--no-verify`; one that warns gets read.

### Leaf vs. Folio — the same word, two directions

Both are *leaves*, and the difference is **where they face**:

| | 🍃 **Folio** (`folios/`) | 🍂 **Leaf** (`workbench/leaves/`) |
|---|---|---|
| Faces | **outward, to the light** — published, seen | **outward, to the world** — evidence brought back in |
| Lifetime | as long as what it shows | that of the task |
| Tracked | yes | **never** |
| Ends as | reception, which comes back down | litter → humus → root |

A folio is a leaf **kept**; a leaf in `leaves/` is a leaf **shed**. Both close the same cycle from
opposite ends: *material in → memory down → structure up → leaf out → reception back down.*

---

## Autopoda — the branch level that falls

*Leaf fall* clears what a session leaves on the ground. One level up the same thing happens to whole
branches: every task gets its worktree, the task ends, and the worktree stays — a full checkout,
often with its own virtualenv and build output. Measured on one Tree: **148 worktrees, 104 G**, and a
disk that filled up and froze the machine. Nobody deletes them by hand, because deleting *feels*
like losing work. Botany already solved it: **cladoptosis** — a tree drops, by itself, the branches
that stopped producing, closes the wound, and the trunk is never touched.

### Trunk and Branch

A shedding rule needs a word the vocabulary did not have. **Trunk** = the Tree's deploy branches
(`main`, `17.0`, `19.0`, `lab`…): what production checks out; it lives as long as the Tree and **never
dries**. **Branch** = a task branch (`claude/<task>`): it is born for one piece of work and is
**designed to fall**. Without the distinction, *"merged and idle for 14 days"* also describes `17.0`
in a quiet month.

### The cycle

**bud** (branch + worktree) → **alive** (commits, a claim) → **fruited / pollinated** (its work is in
the trunk) → **dry** → **prune** (`git worktree remove`: frees the disk, **reversible** — the branch
is still in the bare) → **fall** (the *local* ref is deleted) → **ring** (a permanent line in the
memory).

### Dry = six criteria, all at once

| # | Criterion | Measured as |
|---|---|---|
| 1 | **fruited or pollinated** | tip is an ancestor of `origin/<trunk>` (*fruited*), or `git cherry` finds every patch already in it (*pollinated*: cherry-pick / squash). After a `fetch`; a failed fetch can only prune *less* |
| 2 | **no light** | no commit and no **reflog entry** in the worktree for ≥ `PRUNE_DAYS` (14). **Never file mtimes**: `git status` rewrites the index, `logs/HEAD` is touched without a new entry — both once "revived" 60 idle branches, and the checker itself was the one touching them |
| 3 | **clean** | `git status` empty; ignored files only regenerable ones (`__pycache__/`, `*.pyc`) |
| 4 | **no owner** | no work claim (`.claims/*.claim`) names the branch |
| 5 | **free** | no process has its `cwd` inside the worktree |
| 6 | **not trunk** | deploy branches never dry |

A branch whose work never reached the trunk (a `+` patch left) **never dries on its own** — it is
reported, not touched.

### Fall — the memory stays on the remote

A pruned branch **falls** when it has also been ≥ `FALL_DAYS` (90) without light **and the remote
holds the same tip** — if it does not, it is pushed first; no verified remote, no fall. Only the local
ref goes: the remote branch is the memory of the code and costs zero local bytes. With the tip from
the ring, `git branch <name> <tip>` brings it back.

**A public Tree keeps that memory elsewhere.** In a public repo the task branches are a list of clients, tickets
and attempts. `git config roots.memoryRemote <remote>` names a **private** remote: `fall` looks and pushes there,
never to origin. With no private remote, a branch that is missing on the server is not pushed and does not fall;
if the server cannot say whether it is private, it counts as public. `autopoda.sh unpublish <tree>` takes the
work branches already on a public origin off it, once the private remote holds every commit.

A nightly run may start before the network is up: the fetch is retried (`NET_TRIES` 10 × `NET_SLEEP` 30 s) only
when the network is what failed.

### The ring

Each prune and each fall writes one line to **`.roots/journal/autopoda.log` (versioned)** — date ·
tree · PRUNE/FALL · branch · tip · where it fruited · days · GB recovered — plus a summary per run.
The worktree and the ref go; **the ring stays**, like a trunk's growth rings: the history is in the
wood, not in the branches.

### Running it

```bash
scripts/autopoda.sh status <tree>            # what is dry, and why each other branch stays
scripts/autopoda.sh prune  <tree> --apply    # prune dry worktrees (dry-run without --apply)
ONLY=<branch> scripts/autopoda.sh fall <tree> --apply   # one case first, then the batch
# daily cron, one line per Tree:
23 4 * * * cd <forest> && scripts/autopoda.sh prune <tree> --apply; scripts/autopoda.sh fall <tree> --apply
```

Env: `FOREST`, `CLAIM_DIR`, `PRUNE_DAYS`, `FALL_DAYS`, `TRUNK` (deploy branches), `FALL_GLOB`
(default `refs/heads/claude/*`). **Precision before the batch:** pilot one Tree, verify the first
unattended run (rings, remote tips, no session complaining about a vanished worktree), then extend.

---

## Collective — project influences and references (permanent)

**Rule:** each `.roots/{module}` (and/or the grove/project level) can include a `collective/` folder:
the **permanent memory** of the **third-party references** that nourish the project — people, ideas,
sites, works, organizations, books. It is the record of *who/what we draw from*, with attribution.

**`collective` ≠ `workbench` — the difference is PERMANENCE:**

| | `workbench/` | `collective/` |
|---|---|---|
| Nature | work surface | memory / lineage / contrib |
| Permanence | **ephemeral** (deleted systematically) | **kept** |
| Content | material the user drops for a task | curated and attributed references |
| Redistribution | local to the module, not copied | part of the repo's versioned memory |

What in `workbench/` inspires something and **deserves to stay** → is **promoted** to an entry in `collective/`.

### Branching (emergent categories)
`collective/` **branches inward** into subfolders according to what the author needs to track closely.
There are **no** fixed categories (`code/`/`inspiration/` are not forced): they emerge from the project. Each subfolder
is a *family* of references with its `README.md` (what it groups + naming format) + `.md` entries.
For **code**, `collective/` works as a **contrib** (third-party reference contributions/implementations);
for **creative** projects, as attributed **inspiration sources**. Same format.

### `library/` — library (first-class)
References to **books/publications** are foundation, not decoration. Recommendation:
- **Single spine `library/bibliografia.md`**: *annotated* bibliography (numbered corpus; per entry:
  a table `Author · Publisher · Year · Discipline · Link · Cover` + **Summary** + **Connection with the
  project**). It is kept as **a single text** because the books **dialogue with each other**; it renders
  to PDF (md→PDF pipeline).
- **Graduation**: a book moves to `library/<slug>.md` (its own entry) only when it accumulates a reading
  log / quotes / essay, and the bibliography **links** it.

### Attribution, contact and media (mandatory)
Since `.roots/` is **versioned and pushed**, everything in `collective/` is public in the repo:
1. **Each entry credits authorship and rights** (author, source, use/license). The author **chooses the
   citation/name format** and keeps it consistent per subfolder.
2. **Contact + media** are part of the entry (to return to the source and sustain the link):
   a `Contact` block (email · phone/WhatsApp · Instagram/social · web) and a `Media and references` block
   (images · videos · works/links). **Local or remote**: `![alt](assets/…)` or `![alt](https://…)`.
3. **Privacy** — project handles/emails are public (they go without issue). Sensitive personal
   data (private phone/WhatsApp) → the author decides: **omit**, **`gitignore`**, or note
   "ask". Do not expose third parties' private contact without agreement.
4. **Heavy binaries** (video, high resolution) → selective `gitignore` or only the link; the `.md`
   entries and light thumbnails are committed. Local media: `collective/<family>/assets/`.

### Entries (reference formats)
It is not a rigid form — the `.roots/` is a **new writing format**: the entry is living text
that grows with the author's follow-up (a "Follow-up (live)" log-style section, latest on top).
Base models:
- **Person / idea / site / work** — identity · contact · media · what it contributes to the project · links · follow-up.
- **Organization / studio / friendly project** — what it is and does · contact · media · what it contributes · follow-up.
- **Book** — bibliographic data · rights · summary · connection with the project · quotes · log.

> When a collective reference inspires a decision → link it from `design/decisions.md`.

---

## Sync with the canonical upstream (ctmil/roots_seed)

**Rule:** the seed's canonical is published as an open-source copy at:

```
https://github.com/ctmil/roots_seed/blob/main/roots_seed.md
```

This public upstream is the **parity reference**. The private repo's canonical (`odoo_moldeo_roots/roots_seed.md`) may have its own extensions, but the core conventions must stay aligned with the upstream.

### Canonical hierarchy

| Level | Location | Role |
|-------|-----------|-----|
| **Public upstream** | `github.com/ctmil/roots_seed/main/roots_seed.md` | Open-source reference, core conventions |
| **Repo canonical** | `odoo_moldeo_roots/roots_seed.md` | Local source of truth, can extend the upstream |
| **Distributed copies** | `.roots/roots_seed.md` (each module) | Self-contained, reflects the repo's canonical |

### Sync protocol on seed-process

Every time an agent or human **processes the seed** (bootstrap, session-start, version bump), it must:

1. **Get the upstream version** — fetch `https://raw.githubusercontent.com/ctmil/roots_seed/main/roots_seed.md`, read the `**Version:**` field.
2. **Compare with the local canonical version** — read `odoo_moldeo_roots/roots_seed.md`, same field.
3. **Resolve per case:**

| Case | Action |
|------|--------|
| Local < Upstream | Review the upstream changelog, apply new changes to the local canonical, bump the version, re-distribute |
| Local = Upstream | No action — at parity |
| Local > Upstream | The local canonical has its own extensions. Evaluate whether the extensions should go up to the upstream (PR to `ctmil/roots_seed`) |
| Diff without version change | Cosmetic or local change. Document in `journal/notes.md` |

4. **If there is a substantial delta** → warn the human before applying. Don't merge blindly.
5. **If the upstream is not accessible** (offline, rate limit) → continue with the local canonical, note in `journal/notes.md` that it could not be verified.

### When to sync with the upstream

- **When bootstrapping a new `.roots/`** → verify that the local canonical is up to date with the upstream.
- **When bumping the local canonical version** → evaluate whether the bump includes things that should go up to the public upstream.
- **At session start** (optional, non-blocking) → if the agent has internet access, do a quick check. Don't block the session if it fails.

### Contributing to the upstream

If the local canonical evolves with conventions useful to the community:

1. Prepare the diff between the local canonical and upstream.
2. Separate private extensions (repo-specific) from generic improvements.
3. Generic improvements → PR to `github.com/ctmil/roots_seed`.
4. Private extensions → stay only in the local canonical.

#### The four commands (1.19) — because a policy with no surface does not run

The four steps above were written in 1.4 and stayed prose for fifteen versions: **nothing invoked
them**, so contributions happened when someone remembered, which is the same failure mode as a bus
that gets written and never read. Since 1.19 each direction has a command
(`skills/roots-{suggest,issue,pr,triage}.md`), all running on `scripts/roots-upstream.sh`:

| Command | Direction | For |
|---|---|---|
| `roots-suggest` | out | **propose** something this deployment learned — carries the *measurement*, not the opinion |
| `roots-issue` | out | **report** that the seed's own text is wrong, ambiguous or silently harmful |
| `roots-pr` | out | **merge** an improvement already written locally, split generic-vs-local |
| `roots-triage` | **in** | **receive**: read what the community opened and decide what enters |

> `roots-triage` is the one that is easy to skip and the one that makes the difference: without a
> hand coming back, "collaborative" runs outward only, and a project that only speaks is a broadcast.

**The capability ladder.** Publishing must not depend on a tool the reader happens to have, so
`roots-upstream.sh` degrades and **declares which rung it used**:

| | Rung | Result |
|---|---|---|
| 1 | `gh` CLI authenticated | publishes directly |
| 2 | `$GITHUB_TOKEN` in the environment | publishes via the REST API |
| 3 | **prefilled issue URL** | **always available, no credentials** — a human presses the button |

Two rules that outrank convenience:
- ⛔ **Never report an issue as "opened" when only a URL was printed.** Rung 3 is a success of the
  ladder, not of the publication — and the difference is exactly the kind a report tends to blur.
- ⛔ **Publishing is an outward action**: the text is shown and goes out with an explicit OK, never as
  a side effect of drafting. `roots-upstream.sh issue` refuses to send without `--yes`.

**And the scrub is part of the command, not a reminder** — `roots-upstream.sh scrub` runs the
mechanical pass of § *Public hygiene* (domains, IPs, keys, absolute paths, emails). Invoked on its own
it **warns without blocking** (a gate that blocks gets bypassed, one that warns gets read), **but on
every path that renders the body outward it blocks**: a leaf sweep can be re-run, a public issue
cannot be unpublished, and a credential is leaked the moment it renders.

> ⚠️ **And "outward" includes rung 3.** Until 1.20 the block lived *inside* the branch that can
> publish, so a machine with neither `gh` nor a token — **the default state of anyone who clones
> this** — was handed the prefilled URL anyway, with the client name, the host, the IP and the
> credential file inside the query string, as the **last line printed**: the one you copy. The gate
> guarded the door almost nobody walks through and left open the one everybody uses. A prefilled URL
> **is** the body; handing over the link is rendering it. Since 1.20 the gate is one, it runs before
> the ladder branches, and `url` passes through it too. `--scrubbed` stays as the deliberate
> override for hits a human has actually read.

**And the file that implements a check cannot always pass it.** The scrub's own pattern line
*contains* the forbidden terms; an installer has to name the package manager's real prefix; a prompt
may legitimately contain the word *password*. <!-- scrub-ok: names the term on purpose -->
The answer is **not** to widen the pattern — every
widening silently drops a whole class of real hits. It is a per-line marker, `scrub-ok`, with one
rule attached: **every exemption is printed, with its line, every run.** A silent override is
indistinguishable from a miss, and the marker verifies nothing by itself — it only records that a
human decided. (An exemption is counted only when the line *would* have flagged: counting every
mention of the marker inflated the number with the tool's own machinery, and an audit figure nobody
believes is an audit figure nobody reads.)

**The rule has to hold in the exit code too, not only in the sentence.** A caller that cannot tell
*"handed you a URL"* from *"published"* re-creates the exact confusion the rule forbids, so the
command reports `0` published · `3` could publish but was not confirmed · `4` **not published, URL
handed over** · `5` refused by the scrub. A human reads the sentence, a script reads the code, and
both must reach the same conclusion.

### Public hygiene (the upstream is a public repo)

Promotion moves text from a private workspace into a **published** repository, and the material most
worth promoting — a battle-tested agent, a real playbook — is exactly the material most likely to
carry the traces of the environment that produced it. Scrub before the PR:

| Never | Instead |
|---|---|
| Client, employer or partner names | the role: *"the client"*, *"a partner"* |
| Hostnames, domains, IPs, SSH aliases, ports | *"the production host"*, *"the deploy target"* |
| Account / ticket / project ids, phone numbers, emails | drop them, or `<account-id>` |
| Absolute paths from the private workspace | paths relative to the repo |
| Credential **contents** *and* their exact locations | the convention: *"the gitignored env file"* |
| Internal endpoints and their payload shapes | describe the capability, not the API surface |

Generalizing is not only redaction — it is the work that makes a skill reusable. If removing the
specifics leaves nothing behind, the piece was never generic and belongs in the local canonical.

> ⚠️ **A scrub with a hole where you actually work is worse than no scrub**, because it answers
> *clean* and you believe it. The first version of this check matched `/home/…` and `/Users/…` — the
> two roots everyone thinks of — and would have missed the workspace that wrote it, which lived under
> `/media/…`. Found by running the check on its own output before a real publish. Widen the path
> alternation to every root you plausibly work under, and **test it with a positive control**: feed
> it a line that *should* trip it and confirm it does.

**Mechanical check before pushing** — it lives in the script, not here:

```bash
scripts/roots-upstream.sh scrub <file>        # or pipe a diff through it
```

> Two reasons it is a pointer and not a copy, and the second one is the interesting one. First, the
> seed's own rule: canonical content lives in one place and everything else references it — an
> inlined pattern drifts from the one that actually runs. Second, **a document that spells out the
> forbidden terms trips its own check**: while the pattern was written out here, every scrub of this
> very file came back dirty, so `roots-pr` on the spec refused every time and the only way through
> was the override. **A check that is always red teaches the reflex of overriding it** — which is
> precisely the hole the publishing gate exists to close.

Same rule for any `.roots/` that becomes public: it is tracked wholesale, so **making a repo public
publishes its memory** — `state/` and `journal/` included. The next section is what makes the rule happen.

---

## Privacy: what a forest shows, and what it keeps

> Good intentions were measured and they fail: whoever writes a plan at three in the morning is thinking about the problem, not
> about who will read the repo. So the responsibility sits in the tool, before the push, and not in somebody remembering.

### The principles

| Principle | Here it means |
|---|---|
| **Data minimisation** | the best protected datum is the one not written. *"A client's orders were duplicated"* explains the bug as well as the name does |
| **Privacy by design and by default** | with nothing configured, inner process does not go to a public repo. Opening is the decision, not closing |
| **Pseudonymisation** | when it matters that it is *the same* client as last time, a **code** takes the place of the name, and the table stays private |
| **Purpose** | what a client told you to solve their problem was not told to you to be published |
| **Irreversibility** | what was pushed to a public repo stays in forks, clones and caches. Deleting it afterwards is damage control, not a fix |

### Three rings: where each thing may live

Working with an agent leaves a record of the kitchen: conversations, doubts, what a client told you, attempts that failed. It is
valuable, it belongs to the person, and most of it is for nobody else. Every file is in one of three rings:

| Ring | What | Where |
|---|---|---|
| **1. This machine** | keys, raw material, captures, dumps | `workbench/`, `state/*.secret`: out of git. It never leaves |
| **2. Private** | the kitchen: plans, diagnoses, conversations, journal, the table of pseudonyms | `.roots/`, in the person's folder. Its backup, if they want one, is a **private** git |
| **3. Public** | what somebody decided to show, already clean | folios, manuals, changelog, and the roots declared visible |

- **Without a decision, it is ring 2.** Moving outward is always an act of a person; moving inward needs no permission.
- **A backup is not a publication.** Losing the kitchen because it was on one disk is as avoidable as leaking it. Offer the private
  backup; do not turn it on by yourself, and check that the remote is private before the first push **and** later: a repo can be
  made public afterwards, with its whole history.
- **Private is not the same as secret.** Whoever has access to the private repo reads it all. Keys stay in ring 1; what must be
  shared with a few is **sealed** (below).
- **Ring 2 of a public project lives one level up:** in the private forest that contains it (below, *the same shape at every scale*).

### Sealed: kept in the system, unreadable if it leaks

Some information has to live with the project (backed up, versioned, shared with a few) and must still say nothing if the repo
leaks. That is a **sealed** package: it lives in ring 2, and only the people on its list can open it.

```bash
age-keygen -pq -o my-key.txt                       # each person, once, on their own machine
age-keygen -y my-key.txt                           # the public half: a line in <sealed>/recipients.txt
scripts/roots-seal.py seal  <clear> <sealed>       # one package per file or folder; only what changed
scripts/roots-seal.py check <sealed> --clear <clear> --key my-key.txt
scripts/roots-seal.py open  <sealed> --key my-key.txt --out <new-folder>
```

- **An open tool, never our own cryptography.** [`age`](https://github.com/FiloSottile/age) (BSD-3), 1.3 or later, and
  only with its post-quantum keys (`age1pq1…`). A repo copied today can wait for the quantum computer that opens it, so older key
  types, SSH keys included, are refused.
- **The encryption has a name: hybrid ML-KEM-768 + X25519** (`MLKEM768-X25519`, also called X-Wing).

  | Part | Algorithm | Why |
  |---|---|---|
  | Who can open it, against a quantum computer | **ML-KEM-768**, the lattice-based standard of NIST, [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) (2024), known before as Kyber | elliptic curves alone would fall |
  | Who can open it, against today's computers | **X25519**, elliptic curve | ML-KEM is young: if a flaw appears in it, this one still holds. Both have to be broken |
  | The content | **ChaCha20-Poly1305**, with a 256-bit key | an altered package does not open |

  It is specified in public: [the age format](https://github.com/C2SP/C2SP/blob/main/age.md). It protects who can read; it is not a
  post-quantum signature.
- **One key per person.** Each one hands over only the public half. The private half is ring 1: never in git, a chat or a task,
  with a second copy off that machine.
- **The list is confirmed with each person, never just obeyed:** the first time and at every change. Whoever takes over an account can publish a public key of their
  own, and would read everything sealed from then on. So `recipients.txt` is never updated by itself from a page, an API or a
  message: `seal` stops, shows how each key it does not know ends, and goes on (`--list CODE`) after its owner has said the same ending by voice
  or in person. An agent does not confirm for them.
  The ending is read from the key file the person kept, never from a page: a page shows whatever its database says, and
  whoever can write in that database can show a key of their own there.
- **Sealing needs no secret.** An agent can seal with the public keys alone. It is not given a private key by default: what it
  opens enters its context, and from there goes to the model's provider.
- **Names show.** Package names, sizes, dates and commit messages are not sealed. Use numbers or codes.
- **The clear copy stays in ring 1**, ignored by git; the tool does not seal or open where git could pick it up.
- **Somebody else's package is not overwritten.** If it changed since this machine sealed it, the tool stops: open and compare.
- **Private repos only, by default.** In a public repo a sealed package is copied forever, waiting for a lost key. The guard
  stops it before the push, unless a person writes `"sealed_in_public": true` in `_meta.json`; the clear copy and private keys, always.

| It does not | So |
|---|---|
| take back what somebody already opened | removing a person protects what is sealed from then on; old versions stay in git's history |
| erase: what was sealed and pushed stays in the history of git | if somebody asks for their data to be deleted, the history and the clones count too |
| say who sealed a package: anybody with the public keys can make one | who changed it is what the repo's history and permissions say |
| survive losing every key | two keys at least, and a restore actually tried |
| replace writing less | the best protected datum is still the one not written |

### Pseudonyms: the original forest still understands

```bash
git config roots.privateNames <private-forest>/pseudonyms.json    # once per repo; the table is never in a public repo
scripts/roots-pseudonyms.py add client "Real Name" realname.example # -> client-k7qdm
scripts/roots-pseudonyms.py hide .roots/journal/changelog.md        # names become codes
scripts/roots-pseudonyms.py read .roots/journal/changelog.md        # on screen, with the real names
```

- **Not anonymising**, which nobody can undo: the forest that wrote it has to be able to go back to the case.
- **Not encrypting the text**, which nobody outside could read: the point of a visible root is that it is read.
- **Codes are random, not a hash:** a hash of a name is undone by trying names.
- **A code hides who, not everything.** An account number, a date with an amount, or a very particular story may still identify
  somebody. Pseudonymised data about a person is still personal data. Drop what the reader does not need.
- **Losing the table is losing the meaning:** keep it in a private, versioned place, with access for those who need it.

### The guard, before every push

```bash
scripts/roots-public-guard.py --install      # this repo's pre-push hook
scripts/roots-public-guard.py --audit        # what is already exposed
scripts/roots-pseudonyms.py clean            # what it would clean in the whole repo; --apply does it
```

It asks the server, with no credentials, whether the repo can be read; if it can, the repo is public. Then it stops:

1. **Anything private, anywhere:** private names and keys in any file, commit message or branch name; e-mails and addresses in `.roots/`.
2. **Inner process nobody declared visible.** `context.md`, `docs/`, `folios/`, `skills/`, `agents/`, `hooks/` and
   `journal/changelog.md` face outward. The rest shows when `.roots/_meta.json` says so, after reading it as a stranger would:
   `"visible_roots": ["design/", "journal/"]`.

> **Why this one blocks, when the seed says hooks inject and do not block:** because that rule is for work that can be corrected
> later, and a publication cannot. It looks at new commits only, so an old leak does not stop today's fix; `--audit` shows the old.

### Strict: for whoever needs more

`git config roots.privacy strict` (one person, one machine) or `"privacy": "strict"` in `_meta.json` (everybody). Either is
enough, and neither lowers the other. Private repos are checked too, the list of names becomes mandatory, `scrub-ok` and
`visible_roots` stop being accepted, and e-mails and addresses stop the push in any file.

### What a tool cannot do

It does not recognise a client described without being named, nor a name missing from the table, nor text inside an image or a
PDF. And `git push --no-verify` skips it: an agent never uses that by its own decision. **A clean result means "nothing known
was found", not "this can be published".** The last reading is made by whoever publishes, and answers for it.

### If something already got out

1. If it is a key, **revoke it first**; cleaning comes later.
2. Stop publishing more: install the guard, and tell whoever works on that repo.
3. Copy to a private place, check the copy, clean the present. History is a separate decision: rewriting it breaks every clone,
   and forks keep theirs.
4. Tell the person responsible what was exposed, since when and to whom. It is their decision whether the people affected must know.

---

## Integration with CLAUDE.md and Claude Code (.claude/)

**Principle:** `.roots/` is tool-agnostic — any agent or human must be able to read it. `CLAUDE.md` and `.claude/` are specific to Claude Code. When both coexist, `.roots/` is the **source of truth** and `CLAUDE.md`/`.claude/` are **bridges**.

### Context hierarchy

| File | Scope | Who reads it | Role |
|---------|---------|--------------|-----|
| `CLAUDE.md` (root) | Global project | Claude Code (auto-loads) | Index and top-level directives |
| `.roots/{module}/context.md` | Specific module | Any agent/human | Module detail |
| `.claude/` (root) | Claude Code config | Only Claude Code | Optional bridge — settings, json hooks |
| `AGENTS.md` (root, and per directory) | Global / per directory | Codex (auto-loads) and most other agents | **Canonical bridge** — `CLAUDE.md` imports it with `@AGENTS.md` | <!-- scrub-ok: @AGENTS.md is Claude Code's import syntax, not an address -->

### No-duplication rules

1. **`CLAUDE.md` indexes, it does not repeat.** If `.roots/` exists, `CLAUDE.md` lists the active modules and points to each `.roots/{module}/context.md`. It does not copy the content of context.md or other `.roots/` files.
2. **`.claude/hooks/*.json` can bridge.** Claude Code hooks can trigger reading/execution of the tool-agnostic protocols in `.roots/*/hooks/*.md`. The logic lives in `.roots/`, the trigger in `.claude/`.
3. **Without `.roots/`, `CLAUDE.md` is autonomous.** If a project has no `.roots/` (it is legacy or simple), `CLAUDE.md` documents stack and directives directly. The creation of `.roots/` is not forced on projects that don't need it.
4. **With `.roots/`, `CLAUDE.md` is light.** It only contains: (a) global directives that apply to the whole project (e.g.: Odoo routing rules), (b) index of modules with `.roots/`, (c) reference to the seed.

### Permissions allowlist (`.claude/settings.json`)

So the agent can run without attending permission prompts, the project's `.claude/settings.json`
keeps a `permissions.allow` of **broad patterns per family** (`Bash(git *)`,
`Bash(python3 *)`, fleet scripts, `Read` of read-only sources), **not** exact commands
(hyper-specific entries make each variant ask again).

- **It evolves with the `.roots`/workspace structure:** when adding scripts (e.g. in `.roots/*/scripts/`),
  read-only source paths or new flows, the allowlist is updated accordingly.
- **Skill `allowlist-sync`** (`.claude/skills/allowlist-sync/`): scans real usage + the structure
  and merges generalized patterns into `settings.json`. Invoke it when prompts reappear or the
  structure changes.
- **Explicit trade-off:** patterns like `Bash(python3 *)`/`Bash(curl *)`/`Bash(rm *)` enable
  broad execution/deletion — a conscious decision of the workspace owner; document it, don't hide it.

### Rule on seed-process (mandatory)

When bootstrapping or bumping the seed, verify `CLAUDE.md`:

| Situation | Action |
|-----------|--------|
| `CLAUDE.md` does not exist | Create with a minimal template (see below) |
| Exists but does not list modules with `.roots/` | Add a module index section |
| Exists and lists modules | Verify the listed modules match the current `.roots/` — add new ones, mark removed ones |
| `.claude/` exists | Verify its hooks reference `.roots/` without duplicating logic |

### Minimal CLAUDE.md template

When `CLAUDE.md` is created from the seed, use this template as a base:

```markdown
# {Project} - Development Directives

## Modules with persistent memory (.roots/)

| Module | Context | Status |
|--------|---------|--------|
| `{module_a}` | [context.md](.roots/{module_a}/context.md) | Active |
| `{module_b}` | [context.md](.roots/{module_b}/context.md) | Active |

## Seed

**Version:** {X.Y}
**Canonical:** `odoo_moldeo_roots/roots_seed.md`
**Upstream:** `github.com/ctmil/roots_seed`

## Before writing or publishing

Who will be able to read this, and do they need to know who it is about? No private names in a public repo:
`.roots/roots_seed.md` § *Privacy*. The push guard stays installed and is never skipped.

## Global project directives

(Rules that apply to the whole project, not to a specific module.
Example: Odoo multi-website routing conventions, JS standards, etc.)
```

### Codex (`AGENTS.md`, `.agents/skills/`, `.codex/agents/`)

A forest is often worked with **Claude Code and Codex at the same time** (on one laptop, or one
person on each). The rule is the same as for `CLAUDE.md` — `.roots/` is the truth, the tool files
are bridges — plus one more: **the two bridges must not become two rulebooks.**

- **`AGENTS.md` is the canonical bridge.** Codex reads it natively: one global
  (`~/.codex/AGENTS.md`) and then one per directory from the repo root down to the working directory
  (`AGENTS.override.md` wins in its directory), concatenated, **up to 32 KiB** — past that it stops
  reading. So the same index discipline applies, harder: `AGENTS.md` points into `.roots/`, it does
  not copy it.
- **`CLAUDE.md` imports it:** first line `@AGENTS.md`, then only what is Claude-specific (hooks, <!-- scrub-ok: @AGENTS.md is Claude Code's import syntax, not an address -->
  settings, Claude-only commands). An existing `CLAUDE.md` with rules of its own: move the shared
  rules to `AGENTS.md` and leave the import — otherwise the next rule gets written in one file only.
- **Skills and subagents:** `sync-agents-skills.sh activate` (default `--for both`) writes
  `.agents/skills/<name>/SKILL.md` and `.codex/agents/<name>.toml` next to the `.claude/` ones. Both
  generated directories are gitignored (the installer adds both rules).
- **Hooks:** the protocols in `.roots/*/hooks/*.md` are tool-agnostic; the Claude Code wiring in
  `.claude/` (json hooks, `UserPromptSubmit` injections) does **not** run under Codex. Whatever must
  happen at session start for a Codex session has to be **said in `AGENTS.md`** (e.g. *"read
  `.roots/state/` and run `work-claim.sh check` before touching a front"*).
- **Semaphores:** `sync-lock.sh`, `work-claim.sh` and `leaf-fall.sh` work unchanged (they default to
  `$PWD` when `$CLAUDE_PROJECT_DIR` is unset). What Codex does **not** give them is the session
  identity: `work-claim.sh` resolves *alive/dead* from Claude Code's per-session socket, so a Codex
  session's claim shows `?` — set `CLAIM_WHO` explicitly and `touch` the claim, because the
  liveness check cannot speak for it.

### Future compatibility

Anticipated problems and how to resolve them:

| Problem | Resolution |
|----------|------------|
| Another agent (Codex, Cursor, Copilot) ignores `CLAUDE.md` | Doesn't matter — `.roots/` is self-contained and tool-agnostic. Codex reads `AGENTS.md`, which is why the shared rules live there and `CLAUDE.md` imports them |
| Claude Code ignores `.roots/` | `CLAUDE.md` points to `.roots/` — Claude Code follows the links. Alternatively, a `session-start` hook in `.claude/hooks/` can force the read |
| A module extracted to another repo loses `CLAUDE.md` | The module carries its `.roots/` with the embedded seed — it is reprocessable without `CLAUDE.md`. The new repo can generate its own `CLAUDE.md` from the seed |
| `CLAUDE.md` grows too much | A sign that content should migrate to `.roots/`. `CLAUDE.md` must stay a light index |

---

## Base structure

The structure varies according to the layout (see § "Working modes"):

**Flat mode (default):** files directly under `.roots/`, no namespace subdir.
```
.roots/
├── _meta.json          ← "layout": "flat"
├── roots_seed.md
├── context.md
├── journal/  (diary, notes, changelog)
├── tasks/    (todo, tasks)
├── debug/    (errors-log, fixes-log, migrations)
├── design/   (decisions, sketchbook)
├── docs/     (architecture, glossary, commits, manual, ...)
├── state/    ← where the work stands NOW (context-cards, comms.md, secrets: gitignored)
├── folios/   ← the leaf: what faces outward (published) + reception.md (what comes back)
├── hooks/
├── skills/      (+ agents/ once the repo has any)
├── workbench/   ← local work surface (NOT tracked; holds leaves/)
└── collective/  ← permanent influences/references (≠ workbench)
```

> **Create folders lazily.** This tree is a **reference**, not a scaffold: bootstrap writes only
> `_meta.json`, `roots_seed.md` and `context.md`, and every other folder appears **on its first real
> write**. Measured on a live Forest, a full-scaffold bootstrap leaves ~75% of the folders empty
> forever — and an empty folder is not neutral: it is read, listed and reasoned about on every
> session start, and it makes a memory that *is* thin look like one that was *abandoned*.

**Source mode (namespaced multi-module):**
```
.roots/
├── _meta.json
├── roots_seed.md
└── {module_name}/
```

**Client Branch mode:**
```
.roots/
└── {context}.{project}/
    ├── _meta.json
    ├── _sources.json
    ├── roots_seed.md
    ├── sources/                    ← copies of each source's .roots/
    │   ├── {source_module_a}/
    │   │   ├── context.md
    │   │   ├── journal/
    │   │   ├── debug/
    │   │   ├── skills/
    │   │   ├── docs/
    │   │   └── ...
    │   └── {source_module_b}/
    │       └── ...
    └── {module_name}/              ← client's own modules
```

Inside each module, the internal structure is identical in both modes:

```
{module_name}/
    ├── context.md             # Quick module briefing (30 sec)
    │
    ├── workbench/             # Local work surface — NOT tracked (holds leaves/)
    │   └── (free files)       # Images, PDFs, videos, analysis, etc.
    │
    ├── collective/           # Permanent influences/references (≠ workbench)
    │   ├── README.md          # concept + branching + contact/media + attribution
    │   ├── {family}/          # emergent subfolders (people, orgs, ...) w/README + entries
    │   │   └── assets/        # local media (selective gitignore for heavy ones)
    │   └── library/           # library: bibliografia.md (annotated corpus) + graduated entries
    │
    ├── journal/               # Log - temporal records
    │   ├── changelog.md       # Version history (for clients)
    │   ├── diary.md           # Daily reflections, what happened, thoughts
    │   └── notes.md           # Precise ideas, pre-features, observations
    │
    ├── debug/                 # Debugging and troubleshooting
    │   ├── errors-log.md      # Errors found, analysis, status
    │   ├── fixes-log.md       # What was fixed, how, when
    │   └── migrations.md      # Data, field, schema migrations
    │
    ├── design/                # Design and architecture
    │   ├── decisions.md       # ADRs (Architecture Decision Records)
    │   └── sketchbook.md      # Sketches, diagrams, visual ideas
    │
    ├── docs/                  # Documentation
    │   ├── README.md          # Documentation index
    │   ├── manual.md          # User manual (how to USE)
    │   ├── documentation.md   # Technical documentation (how it WORKS)
    │   ├── architecture.md    # System architecture
    │   ├── glossary.md        # Domain terms and conventions
    │   └── commits.md         # Detailed commit history
    │
    ├── tasks/                 # Task management
    │   ├── tasks.md           # Tasks in progress
    │   └── todo.md            # Backlog and pending
    │
    ├── hooks/                 # Session hooks and automation
    │   ├── session-start.md   # What to run at session start
    │   ├── on-task-start.md   # Write the task BEFORE doing it (mandatory)
    │   ├── on-task-done.md    # Close the task before reporting it (mandatory)
    │   ├── session-end.md     # What to run at session end
    │   ├── on-error.md        # Protocol when detecting an error
    │   ├── on-fix.md          # Protocol when committing a fix
    │   └── on-seed-process.md # Seed bootstrap/reprocessing
    │
    └── skills/                # Module skills and workflows
        ├── prompts.md         # Reusable module-specific prompts
        ├── workflows.md       # Common module workflows
        └── patterns.md        # Module patterns and conventions
```

---

## Style standards

### General rules

| Aspect | Standard |
|---------|----------|
| **Language** | per `_meta.json.lang` (see "Language & glossary (i18n)"); English for code/technical names |
| **Headings** | Use hierarchical `#`: `#` title, `##` section, `###` subsection |
| **Dates** | Format: `DD Month YYYY` (e.g.: `23 March 2026`) |
| **IDs** | Prefix + sequential number: `ADR-001`, `ERROR-001`, `WF-001` |
| **Separators** | Use `---` between main sections |
| **Lists** | Use `-` for bullets, `1.` for numbered, `- [ ]` for checkboxes |
| **Emphasis** | `**bold**` for key terms, `code` for technical |
| **Links** | Relative within .roots: `[text](./file.md)` |

### Document structure

Every `.md` file in `.roots/` MUST follow this structure:

```markdown
# {Module} - {Document Title}

> One-line brief description of the document's purpose.

---

## Main Section

Content...

---
```

### Who is going to read it

A document is written for the person who will have it in their hands, not for the conversation it came out of. A *manual* is,
literally, something to hold: a new colleague, a client or another agent opens it with no idea of what was being discussed that day.
Before writing, name that reader; before delivering, read it as they would.

| Belongs to the conversation, or to the plan | Belongs to the document |
|---|---|
| who asked for it, their words, when, in what mood | what the reader needs to know or do |
| what was wrong before, what is still pending, what awaits approval | how it is now |
| "as we agreed", "the correction", "the new version" | the text as if it had always been so |

A quote is published only if the person quoted wants to be quoted **there**. The origin of an idea is not lost: it goes in
`tasks/` or in `design/decisions.md`, which is where somebody will look for the reason.

### Voice and tone

| Document | Voice | Tone |
|-----------|-----|------|
| `context.md` | Impersonal | Concise, essential |
| `changelog.md` | Third person | Professional, client-oriented |
| `diary.md` | First person | Reflective, informal |
| `notes.md` | Impersonal | Concise, technical |
| `errors-log.md` | Impersonal | Precise, analytical |
| `fixes-log.md` | Impersonal | Descriptive, technical |
| `migrations.md` | Impersonal | Precise, with versions |
| `decisions.md` | First person plural (we) | Formal, justificatory |
| `manual.md` | Second person (you) | Instructive, friendly |
| `documentation.md` | Impersonal | Technical, detailed |
| `glossary.md` | Impersonal | Definitional, with examples |
| `prompts.md` | Imperative | Direct, clear |
| `workflows.md` | Imperative | Step by step, precise |
| `patterns.md` | Impersonal | Technical, with examples |
| `hooks/*.md` | Imperative | Procedural, executable |

---

## Population protocols

### General protocol

```
┌─────────────────────────────────────────────────────────────┐
│  BEFORE any work session:                                   │
│  → Run hooks/session-start.md                        │
│  1. Read context.md (module briefing)                       │
│  2. Read diary.md (last 5 entries)                          │
│  3. Read notes.md (pending ideas)                           │
│  4. Review tasks/todo.md (backlog)                          │
│  5. Review errors-log.md (active errors)                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  DURING the work:                                           │
│  - Found an error → hooks/on-error.md → errors-log.md      │
│  - Fixed something → hooks/on-fix.md → fixes-log.md        │
│  - Made an important decision → decisions.md                │
│  - Had an idea → notes.md                                   │
│  - Completed a task → tasks/tasks.md (mark done)            │
│  - New term → glossary.md                                   │
│  - Changed schema/data → migrations.md                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  AT THE END of the session:                                 │
│  → Run hooks/session-end.md                          │
│  1. Update diary.md with the day's summary                  │
│  2. If there was a release → changelog.md                   │
│  3. If there were significant commits → commits.md          │
│  4. If I created a reusable pattern → patterns.md           │
│  5. If the stack/state changed → update context.md          │
└─────────────────────────────────────────────────────────────┘
```

---

### Protocol per document

#### context.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (when initializing or changing direction) |
| **When** | When creating the module, when changing the stack or significant architecture |
| **Purpose** | 30-second briefing for any new agent or dev |
| **What to include** | What it is, stack, current state, key conventions, dependencies |
| **What NOT to include** | History, implementation details (that goes in docs/) |
| **Size** | Maximum 50 lines — if longer, it doesn't fulfill its purpose |

**Entry format:**
```markdown
# {Module} - Context

> One line describing what the module does.

---

## Stack

- **Framework:** Odoo 17 / Django / etc.
- **Language:** Python 3.10+
- **Database:** PostgreSQL
- **External APIs:** MercadoLibre API v2

## Current State

Brief description of the state: in development, production, maintenance.
Main features working, what's missing.

## Key Conventions

- Convention 1: brief explanation
- Convention 2: brief explanation

## Critical Dependencies

- `module_a`: what it is used for
- `module_b`: what it is used for

---
```

---

#### changelog.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human (final review) or AI (draft) |
| **When** | When releasing a version |
| **Human trigger** | "Prepare changelog for version X.Y" |
| **AI trigger** | Detect commits with a version tag |
| **What to include** | Changes grouped by functional area |
| **What NOT to include** | Technical details, individual commits |
| **Language** | per `_meta.json.lang`; no technical jargon |

**Entry format:**
```markdown
## Version X.Y
DD Month YYYY

**Changes:**

1. **Functional area:** Description of the change in 1-3 user-oriented sentences.
   Explain the benefit, not the technical how.

2. **Another area:** Description...
```

---

#### diary.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (based on the session) |
| **When** | At the end of each work session |
| **Human trigger** | "Update diary" or implicit when closing |
| **AI trigger** | End of session with significant changes |
| **What to include** | What was done, problems, decisions, reflections |
| **What NOT to include** | Code, excessive details |
| **Language** | per `_meta.json.lang`; personal tone |

**Entry format:**
```markdown
**DD Month** - One-line summary.

Development of the day: what was worked on, what problems arose,
what decisions were made and why. Personal reflections
on the code or architecture. Maximum 5-7 lines.
```

---

#### notes.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (idea capture) |
| **When** | Any time an idea arises |
| **Human trigger** | "Note idea: ..." |
| **AI trigger** | Detect an improvement suggestion during work |
| **What to include** | Ideas, observations, things to investigate |
| **What NOT to include** | Concrete tasks (those go to tasks/) |
| **Processing** | Review weekly, move to tasks/ or discard |

**Entry format:**
```markdown
### Idea title (DD Month)

Brief description. Why it could be useful.
References or context if applicable.

**Status:** New | Under evaluation | Discarded | → tasks/todo.md
```

---

#### errors-log.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (when finding an error) |
| **When** | Immediately when detecting an error |
| **Human trigger** | "Log error: ..." |
| **AI trigger** | Exception, failed test, unexpected behavior |
| **What to include** | Symptoms, context, analysis, severity |
| **Lifecycle** | Active → In progress → Resolved (move to fixes-log) |

**Entry format:**
```markdown
### ERROR-XXX: Descriptive title

**Reported:** DD Month YYYY
**Severity:** High | Medium | Low
**Status:** Active | Investigating | In progress | Resolved

**Symptoms:**
What is observed, how the error manifests.

**Context:**
When it occurs, what triggers it, frequency.

**Analysis:**
Possible causes, hypotheses, investigation findings.

**Resolution:** (when resolved)
See fixes-log.md → FIX-XXX
```

---

#### fixes-log.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (when resolving an error) |
| **When** | After committing the fix |
| **Human trigger** | "Document fix for ERROR-XXX" |
| **AI trigger** | Commit that references an error |
| **What to include** | What was fixed, how, commit, files |
| **What NOT to include** | Full code (only relevant snippets) |

**Entry format:**
```markdown
### DD Month - Fix title

**Commit:** `abc1234`
**Resolves:** ERROR-XXX (if applicable)
**Files:** file1.py, file2.py

Description of what was fixed and how. Explain the root cause
and the implemented solution. If there is an impact on performance or
behavior, mention it.
```

---

#### migrations.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (when modifying schema/data) |
| **When** | When renaming fields, changing types, migrating data |
| **Human trigger** | "Document migration of field X" |
| **AI trigger** | Detect a schema change in models |
| **What to include** | Old field → new, migration script, affected version |
| **What NOT to include** | Changes that don't affect existing data |
| **Lifecycle** | Pending → Applied → Verified |

**Entry format:**
```markdown
### MIG-XXX: Migration title

**Date:** DD Month YYYY
**Version:** X.Y → X.Z
**Status:** Pending | Applied | Verified

**Change:**
Description of what changed in the schema or data.

**Migration:**
```python
# Script or steps to migrate existing data
```

**Rollback:**
How to revert if something fails (if applicable).

**Verification:**
How to confirm the migration was successful.
```

---

#### decisions.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human (important decisions) |
| **When** | When making a significant architecture/design decision |
| **Human trigger** | "Document decision: ..." |
| **AI trigger** | Suggest documenting when it detects an important decision |
| **What to include** | Context, options considered, decision, consequences |
| **Immutability** | Do NOT delete, mark as Deprecated/Replaced |

**Entry format:**
```markdown
## ADR-XXX: Decision title

**Date:** DD Month YYYY
**Status:** Proposed | Accepted | Deprecated | Replaced by ADR-YYY

**Context:**
Situation that motivated the decision. Problem to solve.

**Options considered:**
1. Option A - pros and cons
2. Option B - pros and cons

**Decision:**
What we decided to do and why we chose this option.

**Consequences:**
What this decision implies. Accepted trade-offs.
```

---

#### sketchbook.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (visualization of ideas) |
| **When** | When designing UI, flows, visual architecture |
| **Human trigger** | "Sketch: ..." |
| **AI trigger** | Create a diagram to explain a concept |
| **Visual format** | ASCII art, mermaid (if supported), descriptions |

**Entry format:**
```markdown
## Design name (DD Month)

**Purpose:** What this sketch is for.

```
┌─────────────────┐
│  ASCII diagram  │
│  of the concept │
└─────────────────┘
```

**Notes:** Additional explanation, alternatives, visual decisions.
```

---

#### manual.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human (structure) + AI (content) |
| **When** | When adding features, when releasing |
| **Audience** | End users, non-technical |
| **Structure** | Installation → Configuration → Daily use → Troubleshooting |
| **Style** | Step by step, with screenshots if possible |

**Mandatory sections:**
1. Installation/Requirements
2. Initial configuration
3. Common operations (with numbered steps)
4. Troubleshooting

---

#### documentation.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (technical documentation) |
| **When** | When creating/modifying models, APIs, important functions |
| **Audience** | Developers |
| **Structure** | Models → Methods → Cycles → Extension |
| **Style** | Technical, with example code |

**Suggested sections:**
1. Module architecture
2. Main models (fields, methods)
3. Cycles and flows (sequence diagrams)
4. API/Endpoints
5. Hooks and extension
6. Diagnosis/Debugging

---

#### glossary.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (when using an ambiguous term) |
| **When** | When introducing a new concept, when detecting term confusion |
| **Human trigger** | "Add to the glossary: ..." |
| **AI trigger** | Technical or domain term used without prior definition |
| **What to include** | Term, definition, usage example, synonyms if any |
| **Ordering** | Alphabetical |
| **Language** | per `_meta.json.lang` (this is a **domain** glossary) |

> This is the module's **domain** glossary, written in the deployment's `lang`. For the **Forest vocabulary** (Roots, Grove, Tree, modes, axes…) across languages, see the seed's `glossary/` — § "Language & glossary (i18n)".

**Entry format:**
```markdown
### term

**Definition:** What it is, in the context of this module.
**Example:** `field.binding_id` — reference to the MercadoLibre binding.
**Synonyms:** other names used for the same thing (if applicable).
**See also:** related terms.
```

---

#### prompts.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (after using a successful prompt) |
| **When** | When identifying a repetitive task that benefits from a prompt |
| **Trigger** | "Save this prompt as reusable" |
| **What to include** | Use, required context, exact prompt |
| **Test** | The prompt must have been tested and work |

**Entry format:**
```markdown
## PROMPT-XXX: Descriptive name

**Use:** In what situation to use this prompt.
**Required context:** What information the agent needs.
**Variables:** {variable1}, {variable2} (if any)

```
Prompt text here.
Use {variables} for parts that change.
```

**Usage example:**
Show a concrete example with variables replaced.
```

---

#### workflows.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human (defines) + AI (can execute) |
| **When** | When identifying a repetitive multi-step process |
| **Requirement** | Each step must be executable and verifiable |
| **What to include** | Trigger, steps, expected result, notes |

**Entry format:**
```markdown
## WF-XXX: Workflow name

**Trigger:** When/why to run this workflow.
**Expected result:** What is obtained on completion.
**Estimated time:** X minutes/hours.

### Steps

1. **Step name** — Description. Specific command or action.
2. **Next step** — Description. Success verification.
3. ...

### Verification

How to confirm the workflow completed correctly.

### Rollback

What to do if something fails (if applicable).
```

---

#### patterns.md

| Aspect | Protocol |
|---------|-----------|
| **Who writes** | Human or AI (when identifying a pattern) |
| **When** | When establishing a convention or detecting a repeated pattern |
| **What to include** | Correct example + anti-pattern |
| **Mandatory** | Include the reason for the pattern |

**Entry format:**
```markdown
## PAT-XXX: Pattern name

**Applies to:** Models | Views | Controllers | JS | CSS | Tests
**Reason:** Why we use this pattern.

### Correct example

```python
# Code to DO follow
```

### Anti-pattern

```python
# Code NOT to do and why
```

### Exceptions

When it is allowed not to follow this pattern (if applicable).
```

---

#### hooks/

Hooks are **executable protocols** that define what to do automatically on specific events. Each hook is a `.md` file that describes the steps to follow — it can be executed by an AI agent, by a script, or by a real hook of tools like Claude Code (`.claude/hooks/`).

##### session-start.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Load context at session start |
| **Executor** | AI agent or tool hook |
| **Mandatory** | Yes — without context, the agent works blind |

**Entry format:**
```markdown
# Hook: Session Start

> Development session start protocol.

## Steps

1. Check the seed version:
   - Read `.roots/roots_seed.md` (local copy, self-contained) → `**Version:**` field
   - Read the canonical (if accessible in the repo) → same field
   - If the local copy and canonical differ → trigger `hooks/on-seed-update.md` before continuing
   - If the version differs from the last one known by the agent's
     memory → re-read the full seed and apply the new conventions.
   - If `.roots/roots_seed.md` does NOT exist → copy the canonical with the
     distribution header (mandatory rule § "Seed distribution").
2. Read `context.md` — understand what the project is.
3. Read `journal/diary.md` — last 5 entries.
4. Read `journal/notes.md` — pending ideas and technical observations.
5. Read `tasks/todo.md` — pending backlog.
6. Read `tasks/tasks.md` — work in progress (if any, resume).
7. Read `debug/errors-log.md` — active unresolved errors.
8. List `workbench/` — if there are new or recent files, read or
   mention their existence to the human. They are reference materials.
9. Read `_meta.json` — `active_branch` and `current_feature`.
10. Verify git state:
    - `git branch --show-current`
    - `git log --oneline -10`
    - `git status`
11. If `_meta.json.active_branch` or `tasks/tasks.md` do not reflect the
    current branch → the `.roots/` is out of sync. Warn the human before
    making assumptions; don't decide blindly.
12. If there is an active feature, look for design docs in `docs/design-*.md` and
    read the relevant section before touching code.
13. **Florum nudge (v1.34, optional, non-blocking):** if the forest has board credentials, run
    `python3 scripts/htree.py florum --pending` ONCE per session. It prints one line only if open
    proposals in your Florum wait for your vote (else nothing; it never fails loudly). Show that line
    to the human as is. **Never vote for them** — `vote --yes` only when the person says so.

## Expected output

Internal summary of: project state, pending tasks,
active errors, context of the last session, git state synced
with `.roots/`, reference materials available in workbench.
```

##### session-end.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Persist what was learned before closing the session |
| **Executor** | AI agent or tool hook |
| **Mandatory** | Yes — always update `.roots/` before closing; prevents loss of context |

**Entry format:**
```markdown
# Hook: Session End

> Session close protocol.

## Steps

1. Add an entry to `journal/diary.md` with a summary of the work
2. If there were new errors → add to `debug/errors-log.md`
3. If something was fixed → add to `debug/fixes-log.md`
4. If a task was completed → mark in `tasks/tasks.md`
5. If a pattern was identified → propose for `skills/patterns.md`
6. If there were commits → update `docs/commits.md`

## Expected output

`.roots/` files updated with the session's work.
```

##### on-error.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Document an error in a structured way when detected |
| **Trigger** | Exception, failed test, unexpected behavior |

**Entry format:**
```markdown
# Hook: On Error

> Protocol when detecting an error.

## Steps

1. Determine the next ID: review the last ERROR-XXX in errors-log.md
2. Add an entry with the standard format to `debug/errors-log.md`
3. If the error is critical → add to `tasks/tasks.md` as a task
4. If there is a cause hypothesis → document in the Analysis section

## Template

Use the ERROR-XXX format defined in the errors-log.md protocol.
```

##### on-fix.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Document the fix and close the error cycle |
| **Trigger** | Commit that resolves a known error |

**Entry format:**
```markdown
# Hook: On Fix

> Protocol when committing a fix.

## Steps

1. Add an entry to `debug/fixes-log.md` with the standard format
2. If it resolves an ERROR-XXX → update status to "Resolved" in errors-log.md
3. If the fix introduces a reusable pattern → propose for patterns.md
4. If the fix requires a data migration → add to migrations.md

## Template

Use the format defined in the fixes-log.md protocol.
```

##### on-seed-update.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Re-distribute the canonical seed to all the repo's local copies (`.roots/roots_seed.md`) when the canonical version changes |
| **Executor** | AI agent or human developer |
| **Trigger** | (a) The canonical seed version is bumped, (b) a `session-start` detects desync between the local copy and canonical, (c) a new `.roots/` is created and must be populated |
| **Mandatory** | Yes — without this the modules stop being self-contained and the seed stops being reprocessable locally |

**Entry format:**
```markdown
# Hook: On Seed Update

> Protocol when bumping the canonical seed or detecting desync with local copies.

## Steps

1. Identify the canonical (a single source of truth in the repo).
2. For each `.roots/` directory in the repo:
    - Write `<dir>/roots_seed.md` with the distribution header
      followed by the canonical's content.
3. Verify with `diff` (or equivalent) that all copies match
   in content (ignoring the distribution header).
4. Record the re-distribution in `journal/diary.md` or `docs/commits.md`.
5. If any `.roots/` had local modifications to the seed → preserve them
   as a footnote in the local copy before overwriting. Warn the
   human if there is a conflict.
6. **Language-lock (no noise):** this hook updates ONLY the `roots_seed.md` copy
   (canonical, English) — it does **NOT** touch, translate or rewrite any other
   file in the `.roots/`. Each deployment keeps writing in its `_meta.json.lang`.
   See § "Language & glossary (i18n)".

## Reference command (bash, tool-agnostic)

SEED="odoo_moldeo_roots/roots_seed.md"
find . -type d -name ".roots" -not -path "*/node_modules/*" | while read -r dir; do
    cp "$SEED" "$dir/roots_seed.md"
done

## Expected output

All `.roots/roots_seed.md` copies aligned with the canonical.
Each module is again self-contained and reprocessable in isolation.
```

##### on-task-start.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | That the work **exists in writing before it exists in the world**: if the session, the commit or the `.git` is lost, another session can **resume from where it left off** instead of reconstructing the intent from memory |
| **Executor** | AI agent or human developer |
| **Trigger** | About to **launch an action** — any write or run — for work not yet written in `tasks/`. **Per action, not once per session** |
| **Mandatory** | Yes — it is the twin *before* `on-task-done`. Work executed without having been written first is not recoverable |

**Entry format:**
```markdown
# Hook: On Task Start

> Protocol BEFORE touching anything. The task is written first and done after.

## Minimum steps (always)

1. `tasks/todo.md` (or `tasks/tasks.md` → "In Progress") — **write the task BEFORE executing it**:
   what is going to be done, why (who asked / what triggered it), on which module·version·branch·server,
   and what the done criterion is.
2. If the task is a front with several steps → a `tasks/PLAN-<date>-<slug>.md` listing the steps, so
   progress can be read step by step (not just "done / not done").
3. Only then start working. Mark progress **as it happens**, not at the end.

## The trigger is EACH action, not the start of the session

- **Priority changed mid-session ⇒ a new plan before the first action of the new front.** "I already
  wrote the session plan" does not count. Each front carries its own.
- **Read-only diagnosis may come first** (reading files, `git status`, counting what survived): it is
  what allows writing a plan with facts instead of assumptions. The plan goes before the first
  **write or run**, not before the first read.
- **If the diagnosis changes the plan, rewrite the plan — before continuing.** The typical case:
  measuring first and discovering that something else had to be built.

## Why (the rule is born from an incident)

A corrupted `.git` / a crashed session takes the commits with it, **but it does not take `.roots/`**
if the plan was already written. Whatever is **not** written before being done is lost whole: someone
has to reconstruct from memory what was being done and why. Writing first turns a loss of work into a
**resumption**.

## Expected output

A human (or another session) reading only `.roots/tasks/` must be able to say **what is in progress
and where to resume it**, even if the session that started it no longer exists.
```

##### on-task-done.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Properly close each individual task (not at the end of the session) keeping `.roots/` in sync |
| **Executor** | AI agent or human developer |
| **Trigger** | A task listed in `tasks/tasks.md` or `tasks/todo.md` is completed and is about to be reported to the human |
| **Mandatory** | Yes — avoids leaving the `.roots/` out of date between tasks of the same session |

**Entry format:**
```markdown
# Hook: On Task Done

> Protocol when completing a task, before reporting it to the human.

## Minimum steps (always)

1. `tasks/todo.md` — mark the task as `[x]` or move it to "Completed"
2. `tasks/tasks.md` — move the task from "In Progress" to "Recently Completed"
3. `docs/commits.md` — if there was a commit, add an entry with hash, motivation and changes

## Conditional steps

- If an error was found during the task → `debug/errors-log.md` (ERROR-XXX)
- If a fix was applied → `debug/fixes-log.md` (FIX-XXX)
- If an architectural decision was made → `design/decisions.md` (ADR-XXX)
- If an idea arose → `journal/notes.md`
- If a new domain term appears → `docs/glossary.md`
- If schema/data changed → `debug/migrations.md`

## Expected output

`.roots/` synced with the completed task BEFORE reporting to the human.
A human reading only `.roots/` should be able to reconstruct what was done and why.
```

##### on-topic-shift.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Ensure the agent does not work blind when the conversation pivots to a file/system not covered by the bootstrap |
| **Executor** | AI agent, developer or any code assistance tool |
| **Trigger** | A file, module or system not touched in the last steps appears in the conversation |
| **Mandatory** | Yes — avoids redundant questions and decisions without context |

**Entry format:**
```markdown
# Hook: On Topic Shift

> Protocol when shifting focus to a file/system not covered by the session bootstrap.

## Steps

1. List `.roots/docs/` (`ls` or equivalent).
2. Look for a doc with a name related to the new focus.
3. If it exists, read the relevant section BEFORE asking for clarification
   or proposing a design.
4. Review `.roots/journal/notes.md` and `.roots/design/decisions.md` for
   observations or ADRs about the same system.
5. Review `.roots/workbench/` for related reference materials.
6. Only ask the human what remains genuinely undocumented.
7. If on finishing the task you discover information that should have
   been in `.roots/docs/` but wasn't → add it or propose a
   new doc.

## Expected output

Context of the new system loaded before writing code or asking for
clarification. Questions to the human reduced to the undocumented.

## Compatibility

This protocol is tool-agnostic. It applies to any AI assistant
(Claude Code, Cursor, Copilot Workspace, Aider, etc.) or human
developer who picks up the repo.
```

##### on-seed-process.md

| Aspect | Protocol |
|---------|-----------|
| **Purpose** | Consolidate all the seed bootstrap/reprocessing steps into a single executable hook |
| **Executor** | AI agent or human developer |
| **Trigger** | (a) A new `.roots/` is initialized, (b) the seed version is bumped, (c) desync with upstream or canonical is detected, (d) the human explicitly asks to "process the seed" |
| **Mandatory** | Yes — it is the entry point for any operation on the seed |

**Entry format:**
```markdown
# Hook: On Seed Process

> Master protocol when processing/reprocessing the seed. Consolidates upstream
> sync, distribution, and CLAUDE.md verification.

## Steps

0. **Detect working mode (only on initial bootstrap):**
   - If `_meta.json` already exists and has `working_mode` → use that mode, don't ask
   - If `_meta.json` does not exist or has no `working_mode` → ask the user:
     - Client branch → ask for the context format (see § Context Format Registry),
       context data, and sources to link → create `.roots/{context}.{project}/`
     - Source → create `.roots/{module}/` directly
   - Persist the answer in `_meta.json.working_mode`, `context_format`, `context_parsed`
   - This step is NOT repeated in later sessions

0b. **Detect working language (language-lock — see § "Language & glossary (i18n)"):**
   - If `_meta.json.lang` exists → use it, do NOT ask, do NOT re-detect
   - Else if `.roots/` already has content → detect the dominant language of the
     existing `*.md` prose (`context.md`, `journal/`, `design/decisions.md`…) and
     **persist it** to `_meta.json.lang`. **Do NOT translate or rewrite any content.**
   - Else (brand-new `.roots/`) → default `"en"`; only ask if the user signals another language
   - **Hard rule:** this is a one-time stamp. From here on, all memory in this `.roots/`
     is written in `_meta.json.lang`. Code/technical identifiers stay English regardless.
   - This step is NOT repeated in later sessions

1. **Sync with the public upstream:**
   - Fetch `https://raw.githubusercontent.com/ctmil/roots_seed/main/roots_seed.md`
   - Compare the upstream version vs the local canonical version
   - If local < upstream → warn the human, propose applying changes
   - If local > upstream → evaluate whether there are generic improvements for a PR
   - If there is no access to the upstream → note in `journal/notes.md`, continue

2. **Verify the repo's canonical:**
   - Read `odoo_moldeo_roots/roots_seed.md` (or the configured canonical path)
   - Confirm the `**Version:**` field matches what is expected
   - If there are local un-bumped edits → warn the human

3. **Distribute to all copies:**
   - Run `hooks/on-seed-update.md`
   - Each `.roots/roots_seed.md` ends up aligned with the canonical
   - Verify with diff that no copies were left out of sync

4. **Link/sync sources (client mode only):**
   - If `_sources.json` exists → for each registered source:
     - Compare the embedded `sources/{source_id}/` vs the original source
     - If there is a diff → propose a sync to the human (don't merge blindly)
     - Update `last_sync` in `_sources.json`
   - If `_sources.json` does not exist and it is client mode → ask the human
     which sources to link, create `_sources.json` and `sources/` with copies
   - Respect `sync_include`/`sync_exclude` from the manifest

5. **Verify/create CLAUDE.md:**
   - If `CLAUDE.md` does not exist at the root → create it with the template
     defined in § "Integration with CLAUDE.md"
   - If it exists → verify that the list of modules with `.roots/`
     is up to date (add new ones, mark removed ones)
   - If `.claude/` exists → verify that its hooks reference
     `.roots/` without duplicating logic

6. **Verify workbench/:**
   - For each `.roots/{module}/` that has no `workbench/` → create it **together with its ignore
     rule** — the folder without the rule is how a repo fills up silently; and the rule must come
     **after** any `!.roots/**` re-inclusion or it does nothing (§ *Workbench*)
   - Don't add content — it is the user's space

7. **Record:**
   - Add an entry in `journal/diary.md` or `docs/commits.md`
     documenting the seed processing, version, and actions taken

## Expected output

- Local canonical aligned (or with documented delta) with the upstream
- All `.roots/roots_seed.md` copies synced
- Embedded sources synced (client mode)
- `CLAUDE.md` updated with the module index
- `workbench/` folders existing in all modules
- Record of the processing in journal or commits
```

---

#### tasks.md and todo.md

| Aspect | tasks.md | todo.md |
|---------|----------|---------|
| **Content** | Active work | Backlog |
| **Item status** | In progress, Blocked | Pending |
| **Limit** | 3-5 tasks max | No limit |
| **Movement** | todo.md → tasks.md → Completed |

**tasks.md format:**
```markdown
## In Progress

### TASK-XXX: Title
**Assigned:** Name or "AI"
**Start:** DD Month
**Status:** In progress | Blocked by XXX

Brief description of the task.

- [ ] Subtask 1
- [x] Subtask 2 (completed)
```

**todo.md format:**
```markdown
## High Priority

- [ ] Important task 1
- [ ] Important task 2

## Medium Priority

- [ ] Normal task

## Ideas / Backlog

- [ ] Something we could do someday
```

---

## Use with AI Agents

### Instructions for the Agent

When starting a session in a project with `.roots/`:

```
1. READ context (follow hooks/session-start.md):
   - .roots/{module}/context.md (quick briefing)
   - .roots/{module}/journal/diary.md (last 5 entries)
   - .roots/{module}/tasks/todo.md
   - .roots/{module}/debug/errors-log.md (active errors)

2. BEFORE launching EACH action (follow hooks/on-task-start.md):
   - WRITE the task in tasks/ FIRST — what, why, on which module/branch, done criterion
   - Read-only diagnosis may come first; the plan goes before the first write or run
   - Mark progress as it happens, not at the end

3. DURING the work:
   - Before any batch/sweep: DEMONSTRATE it on one case first — scaling something that
     fails multiplies the error and hides the diagnosis
   - A large corpus REFUTES what already works small; it does not tell you whether it works
   - When finding an error: follow hooks/on-error.md → errors-log.md
   - When fixing something: follow hooks/on-fix.md → fixes-log.md
   - When having an improvement idea: ADD to notes.md
   - When making an important decision: ASK whether to document in decisions.md
   - When using a new domain term: ADD to glossary.md
   - When changing schema/fields: ADD to migrations.md

4. WHEN ENDING the session (follow hooks/session-end.md):
   - ADD an entry to diary.md summarizing the work
   - If there was a reusable pattern: PROPOSE adding it to patterns.md
   - If I created a useful prompt: PROPOSE adding it to prompts.md
   - If the project state changed: UPDATE context.md

5. NEVER:
   - Delete existing content without asking
   - Modify decisions.md (only add or mark deprecated)
   - Invent IDs that already exist (review the last number)
   - Ignore hooks/ — they are the standard protocol
```

### Automatic Triggers for AI

| Situation | Action |
|-----------|--------|
| Session start | → Run hooks/session-start.md |
| **About to launch an action (write or run) not yet written in `tasks/`** | → **Run hooks/on-task-start.md → write it FIRST.** Per action, not once per session |
| **About to run something over MANY items** (batch, sweep, whole corpus) | → **Stop. Is it demonstrated on ONE case?** If not, the task IS the single case. If yes, declare spend ceiling + stop criterion |
| A parse/validation fails and you need a fallback | → return a value that **cannot be mistaken for data** (`None`), never a plausible midpoint |
| **Rebuilding the state of a front** (after a pause, a handover, a compaction) | → The source is **the last INSTRUCTION, not the last SEND**: re-read the bus/thread of the front even if you read it yesterday. If the instruction has an *"and"*, count the parts and find the trace of **each** — the documented half silently takes the place of the whole |
| **About to ask the human a question that blocks the session** | → `touch` the claim and leave a line on the bus (*"waiting on X, still alive"*) **first**: a blocked session stops beating and its front gets taken over. On return: `check` the claim and read the bus **before the next write** |
| **About to act on a verification made earlier** (yours or another front's, on a shared environment) | → **Re-measure** the environment first (§ *Environment semaphore*) |
| **About to send/post to a person** | → Re-read the thread **in a separate step** and read the output; then send (§ *Instruments that lie plausibly*) |
| **About to assert what a branch's code does** | → `git show <ref>:<path>`, never the worktree folder |
| **About to start an expensive diagnosis** | → Search the memory **on disk** first; the index in your context may be older |
| **About to deploy** | → Arm the damage-measuring watch loop **before** the cut; no loop, no deploy (§ *Deploy discipline*) |
| Task completed, about to report it | → Run hooks/on-task-done.md |
| Exception in code | → Run hooks/on-error.md → errors-log.md |
| Commit with a fix | → Run hooks/on-fix.md → fixes-log.md |
| **The seed's own text is wrong, contradicts itself, or does damage if followed literally** | → **Offer `roots-issue`** — quote the line, scrub it, hand it up. Do not wait to be asked: a defect found and not reported dies with the session that found it |
| **Real use taught something the spec does not say — or says the opposite of** | → **Offer `roots-suggest`**, carrying the *measurement*. Offer, never publish as a side effect |
| User says "version X.Y ready" | → Propose updating changelog.md |
| Code pattern repeated 3+ times | → Propose documenting in patterns.md |
| Complex explanation given | → Propose saving in documentation.md |
| Undefined domain term | → Propose adding to glossary.md |
| Schema/field change | → Propose adding to migrations.md |
| End of a long session | → Run hooks/session-end.md |
| Bootstrap or seed bump | → Run hooks/on-seed-process.md |
| New material in workbench/ | → Read/mention to the human |

---

## Initialization Script

```bash
#!/bin/bash
# init_roots.sh - Initializes the .roots structure for a module

MODULE_NAME=${1:-"module"}
BASE_PATH=".roots/$MODULE_NAME"
SEED_VERSION="1.19"

mkdir -p "$BASE_PATH"/{journal,debug,design,docs,tasks,hooks,skills,workbench}
mkdir -p "$BASE_PATH/workbench/leaves"

# The work surface is created together with the rule that keeps it OUT of the repo.
# Creating the folder without the rule is how a repository silently fills up with drafts,
# heavy assets and session evidence — and the prose saying "not tracked" does not stop git.
# ORDER MATTERS: this must come AFTER any `!.roots/**` re-inclusion, or it is overridden.
if ! grep -qE '^\.roots/(\*\*/)?workbench/' .gitignore 2>/dev/null; then
  printf '\n# work surface: raw material, drafts and leaves/ — never tracked (seed >= 1.19)\n.roots/**/workbench/\n' >> .gitignore
  echo "  + .gitignore: .roots/**/workbench/"
fi

# Meta — flat layout by default (v1.7). For namespaced (multi-module Source
# or Client branch) see "Working modes": change layout + add subdir.
cat > ".roots/_meta.json" << EOF
{
  "seed_version": "$SEED_VERSION",
  "created_at": "$(date -Iseconds)",
  "layout": "flat",
  "working_mode": "source",
  "project": "$MODULE_NAME",
  "modules": ["$MODULE_NAME"]
}
EOF

# Context
cat > "$BASE_PATH/context.md" << 'EOF'
# {MODULE} - Context

> Brief description of what the module does.

---

## Stack

- **Framework:** ...
- **Language:** ...
- **Database:** ...

## Current State

In development / production / maintenance.

## Key Conventions

- ...

## Critical Dependencies

- ...

---
EOF

# Journal
cat > "$BASE_PATH/journal/changelog.md" << 'EOF'
# {MODULE} - Changelog

> Version and change history.

---

*No releases yet*

---
EOF

cat > "$BASE_PATH/journal/diary.md" << 'EOF'
# {MODULE} - Development Diary

> Daily reflections on the development.

---

## $(date +%Y)

*Start documenting here*

---
EOF

cat > "$BASE_PATH/journal/notes.md" << 'EOF'
# {MODULE} - Notes

> Ideas and notes that could become features.

---

## Pending ideas

*Add ideas here*

---
EOF

# Debug
cat > "$BASE_PATH/debug/errors-log.md" << 'EOF'
# {MODULE} - Errors Log

> Log of errors found.

---

## Active Errors

*None currently*

---

## Resolved Errors

See [fixes-log.md](./fixes-log.md)

---
EOF

cat > "$BASE_PATH/debug/fixes-log.md" << 'EOF'
# {MODULE} - Fixes Log

> History of implemented fixes.

---

*No fixes documented yet*

---
EOF

cat > "$BASE_PATH/debug/migrations.md" << 'EOF'
# {MODULE} - Migrations

> Log of data, field and schema migrations.

---

*No migrations documented yet*

---
EOF

# Design
cat > "$BASE_PATH/design/decisions.md" << 'EOF'
# {MODULE} - Architecture Decisions

> Design and architecture decisions (ADRs).

---

*No decisions documented yet*

---
EOF

cat > "$BASE_PATH/design/sketchbook.md" << 'EOF'
# {MODULE} - Sketchbook

> Sketches, diagrams and visual ideas.

---

*No sketches yet*

---
EOF

# Docs
cat > "$BASE_PATH/docs/README.md" << 'EOF'
# {MODULE} - Documentation

> Documentation index.

---

## Documents

| File | Description | |
|---------|-------------|---|
| `manual.md` | User manual | *create when there is one* |
| `documentation.md` | Technical documentation | *create when there is one* |
| `architecture.md` | System architecture | *create when there is one* |

> These three are **lazy**: this index names them so you know where they go, and they are created
> the day they have content. An empty file committed on day one is indistinguishable from a document
> nobody wrote, and it is the thing that makes a memory look full while it is empty.

---
EOF

cat > "$BASE_PATH/docs/glossary.md" << 'EOF'
# {MODULE} - Glossary

> Domain terms and naming conventions.

---

*Add terms in alphabetical order*

---
EOF

# Tasks
cat > "$BASE_PATH/tasks/tasks.md" << 'EOF'
# {MODULE} - Tasks

> Tasks in progress.

---

## In Progress

*No active tasks*

---
EOF

cat > "$BASE_PATH/tasks/todo.md" << 'EOF'
# {MODULE} - TODO

> Backlog and pending tasks.

---

## High Priority

*No pending tasks*

---

## Medium Priority

---

## Ideas / Backlog

---
EOF

# Skills
cat > "$BASE_PATH/skills/prompts.md" << 'EOF'
# {MODULE} - Prompts

> Reusable prompts for frequent tasks.

---

*No prompts documented yet*

---
EOF

cat > "$BASE_PATH/skills/workflows.md" << 'EOF'
# {MODULE} - Workflows

> Common workflows.

---

*No workflows documented yet*

---
EOF

cat > "$BASE_PATH/skills/patterns.md" << 'EOF'
# {MODULE} - Patterns

> Code patterns and conventions.

---

*No patterns documented yet*

---
EOF

# Hooks
cat > "$BASE_PATH/hooks/session-start.md" << 'EOF'
# Hook: Session Start

> Development session start protocol.

---

## Steps

1. Read `context.md` — understand what the project is
2. Read `journal/diary.md` — last 5 entries
3. Read `tasks/todo.md` — pending backlog
4. Read `debug/errors-log.md` — active errors
5. If there is `tasks/tasks.md` with tasks in progress → resume

## Expected output

Internal summary of: project state, pending tasks,
active errors, context of the last session.

---
EOF

cat > "$BASE_PATH/hooks/on-task-start.md" << 'EOF'
# Hook: On Task Start

> Protocol BEFORE touching anything. The task is written first and done after.

---

## Minimum steps (always)

1. `tasks/todo.md` (or `tasks/tasks.md` → "In Progress") — **write the task BEFORE executing it**:
   what, why (who asked / what triggered it), on which module·version·branch·server, and the
   done criterion.
2. If it is a front with several steps → a `tasks/PLAN-<date>-<slug>.md` with the list of steps.
3. Only then start working. Mark progress **as it happens**, not at the end.

## The trigger is EACH action, not the start of the session

- Priority changed mid-session ⇒ **a new plan before the first action of the new front**.
- **Read-only diagnosis may come first** — it is what allows writing a plan with facts instead of
  assumptions. The plan goes before the first **write or run**, not before the first read.
- If the diagnosis changes the plan, **rewrite the plan before continuing**.

## Why

A crashed session or a corrupted `.git` takes the commits with it, **but not `.roots/`** if the plan
was already written. Whatever is not written before being done is lost whole.
**Writing first turns a loss of work into a resumption.**

## Expected output

Someone reading only `tasks/` can say **what is in progress and where to resume it**, even if the
session that started it no longer exists.

---
EOF

cat > "$BASE_PATH/hooks/session-end.md" << 'EOF'
# Hook: Session End

> Session close protocol.

---

## Steps

1. Add an entry to `journal/diary.md` with a summary of the work
2. If there were new errors → add to `debug/errors-log.md`
3. If something was fixed → add to `debug/fixes-log.md`
4. If a task was completed → mark in `tasks/tasks.md`
5. If a pattern was identified → propose for `skills/patterns.md`
6. If there were commits → update `docs/commits.md`
7. If the project state changed → update `context.md`

## Expected output

`.roots/` files updated with the session's work.

---
EOF

cat > "$BASE_PATH/hooks/on-error.md" << 'EOF'
# Hook: On Error

> Protocol when detecting an error.

---

## Steps

1. Determine the next ID: review the last ERROR-XXX in errors-log.md
2. Add an entry with the standard format to `debug/errors-log.md`
3. If the error is critical → add to `tasks/tasks.md` as a task
4. If there is a cause hypothesis → document in the Analysis section

## Template

Use the ERROR-XXX format defined in the errors-log.md protocol.

---
EOF

cat > "$BASE_PATH/hooks/on-fix.md" << 'EOF'
# Hook: On Fix

> Protocol when committing a fix.

---

## Steps

1. Add an entry to `debug/fixes-log.md` with the standard format
2. If it resolves an ERROR-XXX → update status to "Resolved" in errors-log.md
3. If the fix introduces a reusable pattern → propose for patterns.md
4. If the fix requires a data migration → add to migrations.md

## Template

Use the format defined in the fixes-log.md protocol.

---
EOF

# Replace placeholder
find "$BASE_PATH" -type f -name "*.md" -exec sed -i "s/{MODULE}/$MODULE_NAME/g" {} \;

echo "✓ Created .roots/$MODULE_NAME structure (seed v$SEED_VERSION)"
echo "  - context.md: module briefing"
echo "  - journal/: changelog, diary, notes"
echo "  - debug/: errors-log, fixes-log, migrations"
echo "  - design/: decisions, sketchbook"
echo "  - docs/: README (index), glossary"
echo "  - tasks/: tasks, todo"
echo "  - skills/: prompts, workflows, patterns"
echo "  - workbench/: local work surface, NOT tracked — its ignore rule was written too"
echo "  - workbench/leaves/: where ephemeral session evidence falls"
echo "  - hooks/: session-start, on-task-start, session-end, on-error, on-fix"
echo "  - _meta.json: initialization metadata"
echo ""
echo "NOT created on purpose (lazy — the base tree is a reference, not a scaffold):"
echo "  - docs/{manual,documentation,architecture}.md · state/ · folios/ · collective/"
echo "  Create each the day it has content. Measured on a live Forest, a full scaffold left"
echo "  ~75% of the folders empty, which makes a memory look full while it is empty."
```

---

## Best practices

1. **context.md is the front door** — The first thing any new agent or dev reads
2. **diary.md is short-term memory** — Update at the end of each session
3. **changelog.md is for clients** — No technical jargon, focused on benefits
4. **decisions.md is immutable** — Do not delete, only deprecate or replace
5. **errors-log.md is temporary** — Move to fixes-log.md when resolved
6. **notes.md is free** — Quick ideas, process weekly
7. **glossary.md avoids ambiguities** — Define domain terms only once
8. **migrations.md prevents data loss** — Document every schema change
9. **hooks/ are the standard protocol** — Following them guarantees consistency between sessions
10. **skills/ is module-specific** — Do not duplicate generic patterns
11. **patterns.md includes anti-patterns** — What NOT to do is equally important
12. **workflows.md must be executable** — Clear steps an agent can follow
13. **Keep IDs unique** — Review the last number before creating a new one
14. **Format consistency** — Follow the templates in this document
15. **_meta.json is automatic** — Don't edit it manually, it is for tools
16. **workbench/ is the work surface, and it is NOT tracked** — both sides write there, nothing durable lives only there, and what deserves versioning MOVES out of it (never a gitignore exception); review it at the start of each session
17. **Embedded sources are reference** — In client mode, `sources/` is a consultation copy; changes are made in the original source and synced
18. **Namespace avoids conflicts** — Use `source.skill_name` when two sources define the same concept
19. **Promotion is explicit** — The agent suggests, the user decides whether a client discovery goes up to the source
20. **Context format is parseable** — The `.roots/` directory name has semantic structure, it is not a free string

---
