#!/usr/bin/env bash
# sync-agents-skills.sh — move agents/skills between the three layers of the seed:
#
#   base   roots_seed/{agents,skills}/*.md      (cross-project library, this repo)
#   store  <repo>/.roots/{agents,skills}/*.md   (tracked: where they live and evolve)
#   act.   Claude Code: <repo>/.claude/agents/*.md            (flat .md)
#                       <repo>/.claude/skills/<name>/SKILL.md  (directory form)
#          Codex:       <repo>/.codex/agents/<name>.toml       (GENERATED from the .md)
#                       <repo>/.agents/skills/<name>/SKILL.md  (same file as Claude's)
#
# The store keeps skills as a flat <name>.md; both tools want <name>/SKILL.md (same front-matter:
# name + description). Codex subagents are TOML (name, description, developer_instructions), so
# each agent .md is converted: front-matter -> keys, body -> developer_instructions. The Claude-only
# keys (`tools`, `model`) are dropped: a Claude model name means nothing to Codex, and a Codex agent
# inherits the parent's sandbox and cannot narrow it from this file. The .md in the store stays
# the single source; the TOML is never edited by hand and never harvested back.
#
# Usage:
#   ./sync-agents-skills.sh activate [<name>...]   store  -> .claude   (all if no name given)
#   ./sync-agents-skills.sh harvest  [<name>...]   .claude -> store    (bring local edits back)
#   (to SAVE what was designed in a tool's folder use roots-skills-save.py: it never overwrites
#    a change made in the store, and it runs by itself as a session hook. harvest overwrites.)
#   ./sync-agents-skills.sh import <name>...       base   -> store     (needs --seed)
#   ./sync-agents-skills.sh check                  report drift, exit 1 if any (stored but not active is
#                                                  only information: activation is on demand)
#   ./sync-agents-skills.sh list                   what exists in each layer
#
# Options:
#   --repo <path>   repo root (default: cwd)
#   --seed <path>   roots_seed checkout (default: ./roots_seed/main, then ./roots_seed)
#   --for claude|codex|both   which activation layer(s) (default: both)
#   --agents-only | --skills-only
#   -n, --dry-run
#
# Portable: POSIX-ish bash, works with bash 3.2 (stock macOS) and BSD or GNU coreutils.
set -euo pipefail

REPO="$PWD"; SEED=""; DRY=0; DO_AGENTS=1; DO_SKILLS=1; CMD=""; NAMES=(); FOR="both"

die() { printf 'error: %s\n' "$*" >&2; exit 1; }
say() { printf '%s\n' "$*"; }
run() { if [ "$DRY" -eq 1 ]; then printf '  [dry-run] %s\n' "$*"; else eval "$@"; fi; }

while [ $# -gt 0 ]; do
  case "$1" in
    activate|harvest|import|check|list) CMD="$1" ;;
    --repo) REPO="${2:?}"; shift ;;
    --seed) SEED="${2:?}"; shift ;;
    --for) FOR="${2:?}"; shift ;;
    --agents-only) DO_SKILLS=0 ;;
    --skills-only) DO_AGENTS=0 ;;
    -n|--dry-run) DRY=1 ;;
    -h|--help) sed -n '2,28p' "$0"; exit 0 ;;
    -*) die "unknown option: $1" ;;
    *) NAMES+=("$1") ;;   # bash 3.1+ (stock macOS bash 3.2 is fine)
  esac
  shift
done
[ -n "$CMD" ] || { sed -n '2,28p' "$0"; exit 1; }
case "$FOR" in claude|codex|both) ;; *) die "--for must be claude, codex or both" ;; esac
for_claude() { [ "$FOR" != codex ]; }
for_codex()  { [ "$FOR" != claude ]; }

[ -d "$REPO" ] || die "repo not found: $REPO"
STORE_A="$REPO/.roots/agents"; STORE_S="$REPO/.roots/skills"
ACT_A="$REPO/.claude/agents";  ACT_S="$REPO/.claude/skills"
CDX_A="$REPO/.codex/agents";   CDX_S="$REPO/.agents/skills"

if [ -z "$SEED" ]; then
  for c in "$REPO/roots_seed/main" "$REPO/roots_seed" "$REPO/../roots_seed/main"; do
    [ -d "$c/agents" ] && SEED="$c" && break
  done
fi

wanted() {  # wanted <name> -> 0 if it should be processed
  [ ${#NAMES[@]} -eq 0 ] && return 0
  for n in "${NAMES[@]}"; do [ "$n" = "$1" ] && return 0; done
  return 1
}

# A BRIDGE is a short active skill that points to the full one in .roots/skills/<name>.md. It is a
# correct state, not drift, and it must never be copied over the full text (nor replaced by it).
is_bridge() {  # is_bridge <active SKILL.md> <store .md> <name>
  [ -f "$1" ] && [ -f "$2" ] || return 1
  grep -qF ".roots/skills/$3" "$1" || return 1
  [ "$(wc -c < "$1")" -lt "$(wc -c < "$2")" ]
}

# --- agents: flat .md on both sides -------------------------------------------------
sync_agents() {  # sync_agents <src_dir> <dst_dir>
  local src="$1" dst="$2" f base
  [ -d "$src" ] || return 0
  run "mkdir -p '$dst'"
  for f in "$src"/*.md; do
    [ -e "$f" ] || continue
    base="$(basename "$f" .md)"
    case "$base" in README|*.template) continue ;; esac
    wanted "$base" || continue
    if [ -e "$dst/$base.md" ] && cmp -s "$f" "$dst/$base.md"; then continue; fi
    say "  agent  $base"
    run "cp '$f' '$dst/$base.md'"
  done
}

# --- skills: flat <name>.md  <->  <name>/SKILL.md ------------------------------------
skills_to_act() {  # skills_to_act <act_dir>   store -> activation (flat -> dir)
  local f base ACT_S="$1"
  [ -d "$STORE_S" ] || return 0
  for f in "$STORE_S"/*.md; do
    [ -e "$f" ] || continue
    base="$(basename "$f" .md)"
    case "$base" in README) continue ;; esac
    wanted "$base" || continue
    if [ -d "$STORE_S/$base" ]; then   # files that travel with the skill
      run "mkdir -p '$ACT_S/$base'"; run "cp -R '$STORE_S/$base/.' '$ACT_S/$base/'"
    fi
    if [ -e "$ACT_S/$base/SKILL.md" ] && cmp -s "$f" "$ACT_S/$base/SKILL.md"; then continue; fi
    if is_bridge "$ACT_S/$base/SKILL.md" "$f" "$base"; then continue; fi
    say "  skill  $base"
    run "mkdir -p '$ACT_S/$base'"
    run "cp '$f' '$ACT_S/$base/SKILL.md'"
  done
}

skills_to_store() {  # skills_to_store <act_dir>   activation -> store (dir -> flat)
  local d base ACT_S="$1"
  [ -d "$ACT_S" ] || return 0
  run "mkdir -p '$STORE_S'"
  for d in "$ACT_S"/*/; do
    [ -e "$d" ] || continue
    base="$(basename "$d")"
    wanted "$base" || continue
    [ -f "$d/SKILL.md" ] || { say "  ! $base has no SKILL.md — skipped"; continue; }
    if [ -e "$STORE_S/$base.md" ] && cmp -s "$d/SKILL.md" "$STORE_S/$base.md"; then continue; fi
    if is_bridge "$d/SKILL.md" "$STORE_S/$base.md" "$base"; then say "  = $base is a bridge to .roots — kept"; continue; fi
    say "  skill  $base"
    run "cp '$d/SKILL.md' '$STORE_S/$base.md'"
  done
}

# --- Codex agents: .md (front-matter + body) -> .toml ---------------------------------
# TOML basic strings: escape \ and ". The body goes in a multi-line basic string; a literal '''
# string would need no escaping but breaks on a body that contains ''' and fails silently later.
agent_toml() {  # agent_toml <agent.md>  -> TOML on stdout
  awk -v src="$(basename "$1")" '
    function esc(s) { gsub(/\\/, "\\\\", s); gsub(/"/, "\\\"", s); return s }
    function unq(s) { sub(/^[ \t]+/, "", s); sub(/[ \t]+$/, "", s)
                      if (s ~ /^".*"$/) { s = substr(s, 2, length(s) - 2); gsub(/\\"/, "\"", s) }
                      else if (s ~ /^\047.*\047$/) s = substr(s, 2, length(s) - 2)
                      return s }
    NR == 1 && $0 == "---" { fm = 1; next }
    fm && $0 == "---"      { fm = 0; next }
    fm { if (match($0, /^[A-Za-z_]+:/)) meta[substr($0, 1, RLENGTH - 1)] = unq(substr($0, RLENGTH + 1)); next }
    { if (!started && $0 ~ /^[ \t]*$/) next; started = 1; body = body $0 "\n" }
    END {
      print "# GENERATED by sync-agents-skills.sh from .roots/agents/" src " -- edit the .md, not this file."
      if (meta["tools"] != "") print "# (Claude tools: " meta["tools"] "; Codex inherits the parent sandbox)"
      print "name = \"" esc(meta["name"]) "\""
      print "description = \"" esc(meta["description"]) "\""
      printf "developer_instructions = \"\"\"\n%s\"\"\"\n", esc(body)
    }' "$1"
}

agents_to_codex() {  # store -> .codex/agents (md -> toml)
  local f base tmp
  [ -d "$STORE_A" ] || return 0
  run "mkdir -p '$CDX_A'"
  tmp="$(mktemp)"
  for f in "$STORE_A"/*.md; do
    [ -e "$f" ] || continue
    base="$(basename "$f" .md)"
    case "$base" in README|*.template) continue ;; esac
    wanted "$base" || continue
    agent_toml "$f" > "$tmp"
    if [ -e "$CDX_A/$base.toml" ] && cmp -s "$tmp" "$CDX_A/$base.toml"; then continue; fi
    say "  agent  $base  (codex)"
    run "cp '$tmp' '$CDX_A/$base.toml'"
  done
  rm -f "$tmp"
}

case "$CMD" in
  activate)
    say "→ store → activation [$FOR]  ($REPO)"
    if for_claude; then
      [ "$DO_AGENTS" -eq 1 ] && sync_agents "$STORE_A" "$ACT_A"
      [ "$DO_SKILLS" -eq 1 ] && skills_to_act "$ACT_S"
    fi
    if for_codex; then
      [ "$DO_AGENTS" -eq 1 ] && agents_to_codex
      [ "$DO_SKILLS" -eq 1 ] && skills_to_act "$CDX_S"
    fi
    say "✓ done. Activation is local — it does not need to be committed."
    ;;
  harvest)
    # One source per harvest: with --for both, Claude's layer wins (it is the one with editable
    # agents). Codex agents are generated TOML and are never harvested — edit the .md instead.
    if for_claude; then
      say "→ activation (.claude) → store  ($REPO)"
      [ "$DO_AGENTS" -eq 1 ] && sync_agents "$ACT_A" "$STORE_A"
      [ "$DO_SKILLS" -eq 1 ] && skills_to_store "$ACT_S"
    else
      say "→ activation (.agents/skills) → store  ($REPO)   [codex agents are generated: not harvested]"
      [ "$DO_SKILLS" -eq 1 ] && skills_to_store "$CDX_S"
    fi
    say "✓ done. The store IS tracked — review and commit the diff."
    ;;
  import)
    [ -n "$SEED" ] || die "seed checkout not found — pass --seed <path>"
    [ ${#NAMES[@]} -gt 0 ] || die "import needs at least one name"
    say "→ base ($SEED) → store"
    [ "$DO_AGENTS" -eq 1 ] && sync_agents "$SEED/agents" "$STORE_A"
    if [ "$DO_SKILLS" -eq 1 ] && [ -d "$SEED/skills" ]; then
      for n in "${NAMES[@]}"; do
        [ -f "$SEED/skills/$n.md" ] || continue
        say "  skill  $n"
        run "mkdir -p '$STORE_S'"
        run "cp '$SEED/skills/$n.md' '$STORE_S/$n.md'"
      done
    fi
    say "✓ imported into the store. Now: $0 activate ${NAMES[*]}"
    ;;
  check)
    drift=0
    if for_claude; then
    for f in "$STORE_A"/*.md; do
      [ -e "$f" ] || continue
      base="$(basename "$f" .md)"; case "$base" in README|*.template) continue ;; esac
      if [ ! -e "$ACT_A/$base.md" ]; then say "store-only agent : $base"
      elif ! cmp -s "$f" "$ACT_A/$base.md"; then say "DRIFT agent      : $base"; drift=1; fi
    done
    for f in "$ACT_A"/*.md; do
      [ -e "$f" ] || continue; base="$(basename "$f" .md)"
      [ -e "$STORE_A/$base.md" ] || { say "activation-only agent: $base (not tracked!)"; drift=1; }
    done
    for f in "$STORE_S"/*.md; do
      [ -e "$f" ] || continue
      base="$(basename "$f" .md)"; case "$base" in README) continue ;; esac
      if [ ! -e "$ACT_S/$base/SKILL.md" ]; then say "store-only skill : $base"
      elif ! cmp -s "$f" "$ACT_S/$base/SKILL.md" && ! is_bridge "$ACT_S/$base/SKILL.md" "$f" "$base"; then say "DRIFT skill      : $base"; drift=1; fi
    done
    for d in "$ACT_S"/*/; do
      [ -e "$d" ] || continue; base="$(basename "$d")"
      [ -e "$STORE_S/$base.md" ] || { say "activation-only skill: $base (not tracked!)"; drift=1; }
    done
    fi
    if for_codex; then
      tmp="$(mktemp)"
      for f in "$STORE_A"/*.md; do
        [ -e "$f" ] || continue
        base="$(basename "$f" .md)"; case "$base" in README|*.template) continue ;; esac
        agent_toml "$f" > "$tmp"
        if [ ! -e "$CDX_A/$base.toml" ]; then say "store-only agent : $base (codex)"
        elif ! cmp -s "$tmp" "$CDX_A/$base.toml"; then say "DRIFT agent      : $base (codex)"; drift=1; fi
      done
      rm -f "$tmp"
      for f in "$CDX_A"/*.toml; do
        [ -e "$f" ] || continue; base="$(basename "$f" .toml)"
        [ -e "$STORE_A/$base.md" ] || { say "activation-only agent: $base (codex, not tracked!)"; drift=1; }
      done
      for f in "$STORE_S"/*.md; do
        [ -e "$f" ] || continue
        base="$(basename "$f" .md)"; case "$base" in README) continue ;; esac
        if [ ! -e "$CDX_S/$base/SKILL.md" ]; then say "store-only skill : $base (codex)"
        elif ! cmp -s "$f" "$CDX_S/$base/SKILL.md" && ! is_bridge "$CDX_S/$base/SKILL.md" "$f" "$base"; then say "DRIFT skill      : $base (codex)"; drift=1; fi
      done
      for d in "$CDX_S"/*/; do
        [ -e "$d" ] || continue; base="$(basename "$d")"
        [ -e "$STORE_S/$base.md" ] || { say "activation-only skill: $base (codex, not tracked!)"; drift=1; }
      done
    fi
    # A skill with no front-matter copies and activates fine and is NEVER LISTED as a command:
    # it fails by being absent, which is the hardest failure to notice. Agents always had it;
    # skills did not, and nothing checked. Checking it is what makes the rule happen.
    for f in "$STORE_S"/*.md "$STORE_A"/*.md; do
      [ -e "$f" ] || continue
      case "$(basename "$f")" in README.md|patterns.md|workflows.md|prompts.md) continue ;; esac
      head -n1 "$f" | grep -q '^---$' || { say "no front-matter (will not be listed as a command): $f"; drift=1; }
    done
    [ "$drift" -eq 0 ] && say "✓ store and activation are in sync" || say "→ fix with: $0 activate | harvest, and add front-matter where reported"
    exit "$drift"
    ;;
  list)
    printf '%-28s %-8s %-8s %-8s %s\n' NAME BASE STORE CLAUDE CODEX
    # NOTE: `ls dirA dirB` prints a "dirA:" section header per directory, and those headers used to
    # end up in this list as if they were entries (two rows of absolute paths). With a single
    # directory ls prints no header, which is why it stayed invisible until a run had both.
    # One directory per call, always.
    ls1() { for d in "$@"; do [ -d "$d" ] && ls -1 "$d" 2>/dev/null; done; }
    seed_names=""; [ -n "$SEED" ] && seed_names="$(ls1 "$SEED/agents" "$SEED/skills" | sed 's/\.md$//')"
    all="$( { ls1 "$STORE_A" "$STORE_S" | sed 's/\.md$//'
              ls1 "$ACT_A" | sed 's/\.md$//'
              ls1 "$ACT_S"
              ls1 "$CDX_A" | sed 's/\.toml$//'
              ls1 "$CDX_S"
              printf '%s\n' "$seed_names"; } | grep -v '^README$' | grep -v '^$' | grep -v ':$' | sort -u )"
    for n in $all; do
      b=" "; s=" "; a=" "; c=" "
      printf '%s\n' "$seed_names" | grep -qx "$n" && b="yes"
      { [ -e "$STORE_A/$n.md" ] || [ -e "$STORE_S/$n.md" ]; } && s="yes"
      { [ -e "$ACT_A/$n.md" ] || [ -e "$ACT_S/$n/SKILL.md" ]; } && a="yes"
      { [ -e "$CDX_A/$n.toml" ] || [ -e "$CDX_S/$n/SKILL.md" ]; } && c="yes"
      printf '%-28s %-8s %-8s %-8s %s\n' "$n" "$b" "$s" "$a" "$c"
    done
    ;;
esac
