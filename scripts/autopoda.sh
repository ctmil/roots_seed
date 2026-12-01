#!/usr/bin/env bash
# autopoda.sh — AUTOPODA (cladoptosis): the natural shedding of a Tree's old branches.
#
#   Roots > Forest > Grove > Tree > Trunk / Branch > Leaf
#
# leaf-fall.sh one level up. A tree drops, on its own, the branches that no longer produce: they DRY,
# they are PRUNED and they FALL without wounding the TRUNK; what they left stays as a RING in the memory.
#
#   bud → alive → FRUITED / POLLINATED (its work is in the trunk) → DRY → PRUNE (worktree remove) → FALL (local ref) → ring
#
# A branch is DRY (its worktree is pruned) when ALL six hold:
#   1 fruited or pollinated  its tip is an ancestor of origin/<trunk> (fruited), or `git cherry` finds every patch
#                            already in the trunk (pollinated: cherry-pick/squash). Always after a fetch.
#   2 no light               no commit and no reflog ENTRY in the worktree for ≥ PRUNE_DAYS. Never file mtimes:
#                            `git status` rewrites the index, and logs/HEAD gets touched without a new entry.
#   3 clean                  `git status` empty; ignored files only regenerable ones (__pycache__/, *.pyc).
#   4 no owner               no work claim (<CLAIM_DIR>/*.claim) names it.
#   5 free                   no process has its cwd inside the worktree.
#   6 not trunk              deploy branches (TRUNK list) are the trunk: they never dry.
# A pruned branch FALLS (its LOCAL ref is deleted) when it is also ≥ FALL_DAYS without light and the remote has
# the SAME tip (pushed first if not). The remote branch stays as the memory of the code (0 local bytes).
# Each prune/fall leaves a RING line in <FOREST>/.roots/journal/autopoda.log (versioned), plus a summary with GB.
#
# Usage:  autopoda.sh status <tree>            # what is dry / prunable (touches nothing)
#         autopoda.sh prune  <tree> [--apply]  # prune dry worktrees (dry-run without --apply)
#         autopoda.sh fall   <tree> [--apply]  # drop local refs of old, pruned branches
# <tree> = the Tree's folder at the root of the Forest, holding its .bare (bare+worktrees pattern).
#
# Config (env):
#   FOREST       root of the workspace          (default: $CLAUDE_PROJECT_DIR, else $PWD)
#   CLAIM_DIR    work-claim folder              (default: $FOREST/.claims — same as work-claim.sh)
#   PRUNE_DAYS   days without light to prune    (default 14 — reversible: the branch stays in the bare)
#   FALL_DAYS    days without light to fall     (default 90)
#   TRUNK        deploy branches, space-separated (default "main master 16.0 17.0 18.0 19.0 20.0 lab devel")
#   FALL_GLOB    which local refs may fall      (default 'refs/heads/claude/*' — task branches only)
#   ONLY=<branch> (fall) one single branch: verify one case before the batch.
# Daily cron example (one line per Tree):
#   23 4 * * * cd <FOREST> && for t in <tree>; do scripts/autopoda.sh prune $t --apply; scripts/autopoda.sh fall $t --apply; done >> .roots/workbench/autopoda-cron.log 2>&1
set -uo pipefail
FOREST="${FOREST:-${CLAUDE_PROJECT_DIR:-$PWD}}"
CLAIM_DIR="${CLAIM_DIR:-$FOREST/.claims}"
RING=$FOREST/.roots/journal/autopoda.log
PRUNE_DAYS=${PRUNE_DAYS:-14}; FALL_DAYS=${FALL_DAYS:-90}
TRUNK=${TRUNK:-${DEPLOY:-"main master 16.0 17.0 18.0 19.0 20.0 lab devel"}}
FALL_GLOB=${FALL_GLOB:-'refs/heads/claude/*'}
cmd=${1:-status}; tree=${2:-}; apply=0; [ "${3:-}" = "--apply" ] && apply=1
[ -n "$tree" ] || { sed -n '2,38p' "$0"; exit 2; }
T=$FOREST/$tree; B=$T/.bare; [ -d "$B" ] || { echo "no $B (FOREST=$FOREST)"; exit 2; }
G="git --git-dir=$B"
now=$(date +%s); stamp=$(date -u +%Y-%m-%dT%H:%MZ)
is_trunk(){ local b=${1#refs/heads/}; for d in $TRUNK; do [ "$b" = "$d" ] && return 0; done; return 1; }
# criterion 1: FRUITED = its commits are in the trunk (merge/ff); POLLINATED = its CONTENT reached the trunk
# by cherry-pick/squash (`git cherry` leaves no "+" patch). Either one counts.
fruited(){ local d c; for d in $TRUNK; do $G rev-parse -q --verify "origin/$d" >/dev/null || continue
    $G merge-base --is-ancestor "$1" "origin/$d" 2>/dev/null && { echo "$d (fruited)"; return 0; }; done
  for d in $TRUNK; do $G rev-parse -q --verify "origin/$d" >/dev/null || continue
    c=$($G cherry "origin/$d" "$1" 2>/dev/null) || continue; [ -n "$c" ] && ! grep -q '^+' <<<"$c" && { echo "$d (pollinated)"; return 0; }; done
  return 1; }
age_days(){ echo $(( (now - $1) / 86400 )); }
ring(){ mkdir -p "$(dirname "$RING")"; echo "$stamp · $tree · $*" >> "$RING"; }
cwd_inside(){ local w=$1 p; for p in /proc/[0-9]*/cwd; do [[ "$(readlink "$p" 2>/dev/null)" == "$w"* ]] && return 0; done; return 1; }
claimed(){ grep -lsF -- "${1#refs/heads/}" "$CLAIM_DIR"/*.claim 2>/dev/null | head -1; }

if [ "$cmd" = status ] || [ "$cmd" = prune ]; then
  $G fetch -q origin 2>/dev/null || echo "⚠ fetch failed: origin/* may be stale (this only prunes less, never more)"
  n=0; mb=0; skip=0
  while read -r w br; do
    [ -n "$br" ] || continue; name=$(basename "$w")
    is_trunk "$br" && continue                                            # 6 not trunk
    why=""
    d=$(fruited "$br") || why="neither fruited nor pollinated"           # 1
    if [ -z "$why" ]; then                                                # 2 no light
      ct=$($G log -1 --format=%ct "$br")
      it=$(git -C "$w" reflog -1 --date=unix --format=%gd 2>/dev/null | grep -oE "[0-9]{9,}" || echo "$ct"); [ -n "$it" ] || it=$ct
      [ "$it" -gt "$ct" ] && last=$it || last=$ct; age=$(age_days "$last")
      [ "$age" -ge "$PRUNE_DAYS" ] || why="alive (${age} d)"
    fi
    [ -z "$why" ] && [ -n "$(git -C "$w" status --porcelain 2>/dev/null)" ] && why="uncommitted changes"                 # 3
    [ -z "$why" ] && git -C "$w" status --porcelain --ignored 2>/dev/null | grep '^!!' | grep -qvE '__pycache__/$|\.pyc$' && why="non-regenerable ignored files"
    [ -z "$why" ] && c=$(claimed "$br") && [ -n "$c" ] && why="claim $(basename "$c")"                                 # 4
    [ -z "$why" ] && cwd_inside "$w" && why="a process has its cwd inside"                                           # 5
    if [ -n "$why" ]; then skip=$((skip+1)); [ "$cmd" = status ] && printf '  · %-40s %s\n' "$name" "$why"; continue; fi
    s=$(du -sm "$w" 2>/dev/null | cut -f1); n=$((n+1)); mb=$((mb+s))
    tip=$($G rev-parse --short "$br")
    if [ "$cmd" = prune ] && [ $apply = 1 ]; then
      if $G worktree remove "$w" 2>/dev/null || $G worktree remove --force "$w"; then
        ring "PRUNE · ${br#refs/heads/} · $tip · in $d · ${age}d · $(awk "BEGIN{printf \"%.2f\", $s/1024}") G · worktree $name"
        echo "  ✂ $name (${age}d, ${s} M)"
      else echo "  ✗ could not prune $name"; mb=$((mb-s)); n=$((n-1)); fi
    else printf '  ✂? %-40s %4sd  %5s M  (in %s)\n' "$name" "$age" "$s" "$d"; fi
  done < <($G worktree list --porcelain | awk '/^worktree/{w=$2} /^branch/{print w, $2}')
  gb=$(awk "BEGIN{printf \"%.1f\", $mb/1024}")
  if [ "$cmd" = prune ] && [ $apply = 1 ]; then $G worktree prune; ring "SUMMARY PRUNE · $n worktrees · $gb G recovered"; echo "PRUNED: $n · $gb G recovered · rings in $RING"
  else echo "DRY (prunable): $n · $gb G · staying: $skip  [dry-run: add --apply]"; fi
  exit 0
fi

if [ "$cmd" = fall ]; then
  $G fetch -q origin || { echo "⛔ fetch failed: no verified remote, no fall"; exit 1; }
  inwt=$($G worktree list --porcelain | awk '/^branch/{print $2}')
  n=0
  for br in $($G for-each-ref --format='%(refname)' "$FALL_GLOB"); do
    grep -qxF "$br" <<<"$inwt" && continue                               # still has a worktree: prune first
    is_trunk "$br" && continue
    [ -n "${ONLY:-}" ] && [ "${br#refs/heads/}" != "$ONLY" ] && continue
    d=$(fruited "$br") || continue
    age=$(age_days "$($G log -1 --format=%ct "$br")"); [ "$age" -ge "$FALL_DAYS" ] || continue
    b=${br#refs/heads/}; tip=$($G rev-parse "$br")
    rtip=$($G ls-remote origin "$br" | cut -f1)
    if [ "$rtip" != "$tip" ]; then                                        # no remote branch, no fall: push first
      if [ $apply = 1 ]; then $G push -q origin "$b:$b" || { echo "  ✗ push $b failed: it does not fall"; continue; }
      else echo "  ↑ $b needs a push before falling"; fi
    fi
    n=$((n+1))
    if [ $apply = 1 ]; then $G branch -D "$b" >/dev/null && ring "FALL · $b · ${tip:0:9} · in $d · ${age}d · 0 G (ref; stays on the remote)" && echo "  🍂 $b"
    else echo "  🍂? $b (${age}d, in $d)"; fi
  done
  [ $apply = 1 ] && ring "SUMMARY FALL · $n branches"; echo "FALLEN: $n $([ $apply = 1 ] || echo '[dry-run]')"
  exit 0
fi
echo "unknown command: $cmd"; exit 2
