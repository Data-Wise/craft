#!/bin/bash
# lib/git-utils.sh — Shared git utility functions for craft hooks
# Sourced by branch-guard.sh and other scripts, and into the user's own shell, so it
# must work in bash 3.2 and in zsh. zsh differs in four ways that matter here: `status`
# is read-only, a bare `local x` inside a loop prints the old value of x, an unquoted
# $var is not split into words, and traps on RETURN do not exist. Requires git.

# is_squash_merged <base> <branch>
# Returns "SAFE" if all commits in <branch> are already in <base> (squash-merged).
# Returns "NOT_MERGED" if branch has unmerged work relative to base.
# Returns "UNKNOWN" if git commands fail (not a git repo, invalid refs, etc.).
#
# Detection strategy (two-pass):
#   1. git cherry (fast path): exact patch-ID match, reliable for single-commit squashes.
#      A cherry match only proves the patch was applied to base at some point; a later
#      revert removes the work while the match stays. So a match is confirmed against the
#      current base tree: merging <branch> into <base> must change nothing
#      (git merge-tree --write-tree, git >= 2.38). A conflict (base edited the same
#      lines afterwards) reads NOT_MERGED, the safe direction; a git that cannot run
#      the check, or unrelated histories, read UNKNOWN.
#   2. tree fallback: if cherry says NOT_MERGED, compare the ids of the tip trees, never the
#      text of `git diff`, which diff settings and attributes can leave empty. When a
#      multi-commit squash is performed, both tips have identical content even though
#      cherry can't see it. Conservative: if base has advanced past the squash,
#      the trees diverge and this correctly returns NOT_MERGED (safe false-negative).
# normalize_merge_evidence <is_squash_merged-result>
# Maps is_squash_merged()'s SAFE/NOT_MERGED/UNKNOWN vocabulary to the
# squash-merged/not-merged/unknown strings both dry-run previews emit.
# Single source of truth so the two previews can't drift on this mapping.
normalize_merge_evidence() {
  case "$1" in
    SAFE) echo "squash-merged" ;;
    NOT_MERGED) echo "not-merged" ;;
    *) echo "unknown" ;;
  esac
}

is_squash_merged() {
  local base="${1:-dev}"
  local branch="${2:-}"
  [[ -z "$branch" ]] && branch=$(git branch --show-current 2>/dev/null) || true
  [[ -z "$branch" ]] && echo "UNKNOWN" && return
  # Validate both refs exist (catches non-git-repo, nonexistent branches, etc.)
  git rev-parse "$base" "$branch" &>/dev/null || { echo "UNKNOWN"; return; }
  local cherry_out
  cherry_out=$(git cherry "$base" "$branch" 2>/dev/null) || { echo "UNKNOWN"; return; }
  # Pure-bash match, no pipe: `echo | grep -q` takes SIGPIPE once grep matches early,
  # which under pipefail flips a large unmerged result to a false SAFE (#375).
  if [[ "$cherry_out" != "+"* && "$cherry_out" != *$'\n+'* ]]; then
    local merged_tree rc base_tree
    merged_tree=$(git merge-tree --write-tree "$base" "$branch" 2>/dev/null) && rc=0 || rc=$?
    if [[ "$rc" == "1" ]]; then echo "NOT_MERGED"; return; fi
    [[ "$rc" == "0" ]] || { echo "UNKNOWN"; return; }
    base_tree=$(git rev-parse "${base}^{tree}" 2>/dev/null) || { echo "UNKNOWN"; return; }
    if [[ "${merged_tree%%$'\n'*}" == "$base_tree" ]]; then
      echo "SAFE"
    else
      echo "NOT_MERGED"
    fi
    return
  fi
  # Fallback: tree comparison handles multi-commit squash merges.
  case "$(_tree_diff "$base" "$branch")" in
    clean) echo "SAFE" ;;
    has-diff) echo "NOT_MERGED" ;;
    *) echo "UNKNOWN" ;;
  esac
}

# _tree_diff <commit> <commit>
# "clean" if both commits hold the same files, "has-diff" if not, "unknown" if either
# cannot be read.
_tree_diff() {
  local a b
  [[ -n "${1:-}" && -n "${2:-}" ]] || { echo "unknown"; return; } # "^{tree}" alone means nothing
  a=$(git rev-parse --verify --quiet "${1}^{tree}" 2>/dev/null) || { echo "unknown"; return; }
  b=$(git rev-parse --verify --quiet "${2}^{tree}" 2>/dev/null) || { echo "unknown"; return; }
  [[ -n "$a" && -n "$b" ]] || { echo "unknown"; return; }
  if [[ "$a" == "$b" ]]; then echo "clean"; else echo "has-diff"; fi
}

# _base_ref <base>
# Prints the full ref of the branch that <base> names, or nothing. It tries the exact refs
# itself, because git's own lookup prefers a tag to a branch with the same name, and gives
# up on `dev` when some branch is called refs/heads/dev.
_base_ref() {
  local ref=""
  case "$1" in
    refs/*) ref="$1" ;;
    heads/* | remotes/*) ref="refs/$1" ;;
  esac
  if [[ -z "$ref" ]] || ! git show-ref --verify --quiet "$ref" 2>/dev/null; then
    if git show-ref --verify --quiet "refs/heads/$1" 2>/dev/null; then
      ref="refs/heads/$1"
    elif git show-ref --verify --quiet "refs/remotes/$1" 2>/dev/null; then
      ref="refs/remotes/$1"
    else # HEAD, @{upstream}, a remote's name; a range or `dev^!` can print one side only
      [[ "$1" != *..* && "$1" != *^* ]] || return 1
      ref=$(git rev-parse --symbolic-full-name "$1" 2>/dev/null) || return 1
      [[ "$ref" == refs/* && "$ref" != *$'\n'* ]] || return 1
    fi
  fi
  git symbolic-ref --quiet "$ref" 2>/dev/null || printf '%s\n' "$ref" # an alias: its target
}

# _landed_evidence <ancestry-state> <base-commit> <tip>
# Prints merged, squash-merged, not-merged or unknown. Takes object ids, not names: a tag
# with a branch's name, or a branch named like an object id, would be read as something
# else. An empty id is "unknown", because is_squash_merged replaces it with a default.
_landed_evidence() {
  if [[ "$1" == "ancestor" ]]; then
    echo "merged"
  elif [[ -n "$2" && -n "$3" ]]; then
    normalize_merge_evidence "$(is_squash_merged "$2" "$3")"
  else
    echo "unknown"
  fi
}

# worktree_clean_dry_run [base]
# Collection-only preview for `dev/git` Operation 5's `clean` sub-action.
# Emits one JSON object per line (JSONL) — never mutates, never removes a
# worktree, never runs `git worktree remove`/`prune`.
#
# Output contract (repo-triage GRILL Decision 13's join key is `branch`):
#   {"path": <worktree path>, "branch": <branch name>,
#    "is_merged_evidence": "merged"|"squash-merged"|"not-merged"|"unknown",
#    "lock_status": "locked"|"unlocked"}
#
# Skips the main worktree (the one `git worktree list` reports first) and
# any detached-HEAD worktree (no branch to join on).
worktree_clean_dry_run() {
  local base="${1:-dev}"
  local main_worktree
  main_worktree=$(git worktree list --porcelain 2>/dev/null | awk '/^worktree /{print substr($0, 10); exit}')
  local base_ref base_commit
  base_ref=$(_base_ref "$base") || base_ref=""
  base_commit=$(git rev-parse --verify --quiet "${base_ref:-$base}^{commit}" 2>/dev/null) || base_commit=""

  local evidence tip
  git worktree list --porcelain 2>/dev/null | awk '
    function emit() { if (path != "" && branch != "") print branch"\t"locked"\t"path }
    /^worktree / { emit(); path=substr($0, 10); branch=""; locked="unlocked" }
    /^branch /   { b=$2; sub("refs/heads/","",b); branch=b }
    /^locked/    { locked="locked" }
    END          { emit() }
  ' | while IFS=$'\t' read -r wbranch wlocked wpath; do # path last: it may hold a tab
    [[ "$wpath" == "$main_worktree" ]] && continue

    tip=$(git rev-parse --verify --quiet "refs/heads/${wbranch}^{commit}" 2>/dev/null) || tip=""
    evidence=$(_landed_evidence "$(_ancestry_state "$tip" "$base_commit")" "$base_commit" "$tip")

    jq -cn --arg path "$wpath" --arg branch "$wbranch" \
      --arg ev "$evidence" --arg lock "$wlocked" \
      '{path: $path, branch: $branch, is_merged_evidence: $ev, lock_status: $lock}'
  done
}

# _ancestry_state <commit> <ref>
# Maps `git merge-base --is-ancestor` to a three-way answer: exit 0 =
# "ancestor", exit 1 = "not-ancestor", any other exit (fatal error, missing or
# unfetched object, shallow clone) = "unknown". Collapsing the failure case into
# "not-ancestor" would turn "could not check" into a confident negative.
_ancestry_state() {
  [[ -n "${1:-}" && -n "${2:-}" ]] || { echo "unknown"; return; }
  local rc=0
  git merge-base --is-ancestor "$1" "$2" 2>/dev/null || rc=$? # a bare "no" would end a `set -e` shell
  case $rc in
    0) echo "ancestor" ;;
    1) echo "not-ancestor" ;;
    *) echo "unknown" ;;
  esac
}

# _upstream_status <branch>
# "none"    — no upstream configured, the upstream branch is gone (deleted), or the
#             upstream is a local branch, which is no copy on a remote.
# "ahead"   — an upstream exists but the local tip is not on it (unpushed commits).
# "present" — an upstream exists and already holds the local tip.
# "unknown" — the query failed. "none" and "ahead" both mean the tip's only copy
# is local; "present" is the only state that means a remote has it.
_upstream_status() {
  local info up track
  info=$(git for-each-ref --format='%(upstream)|%(upstream:track)' "refs/heads/${1}" 2>/dev/null) \
    || { echo "unknown"; return; }
  [[ -n "$info" ]] || { echo "unknown"; return; }
  up="${info%%|*}"
  track="${info#*|}"
  if [[ "$up" != refs/remotes/* || "$track" == *gone* ]]; then
    echo "none"
  elif [[ "$track" == *ahead* ]]; then
    echo "ahead"
  else
    echo "present"
  fi
}

# _remote_copy <tip-sha>
# "yes" if any remote-tracking ref contains the tip (so a copy exists on a
# remote, under any branch name, whether or not an upstream is configured);
# "no" if none does; "unknown" if the tip is empty or the query fails. Remote-
# tracking refs are only as fresh as the last fetch: a branch deleted on the
# remote since then still reads "yes".
_remote_copy() {
  [[ -n "${1:-}" ]] || { echo "unknown"; return; }
  local refs
  refs=$(git for-each-ref --format='%(refname)' --contains "$1" refs/remotes 2>/dev/null) \
    || { echo "unknown"; return; }
  if [[ -n "$refs" ]]; then echo "yes"; else echo "no"; fi
}

# _branches_in_progress
# Prints the branches that a rebase or bisect in any worktree will still write to, one
# per line, as refs/heads/<name> (rebase) or <name> (bisect). During either one HEAD is
# detached, so `git worktree list` does not name the branch. Fails if the state cannot
# be read. The delete line printed by verdict_command_blocks (lib/repo-triage-utils.sh)
# reads the same files: keep the two lists equal. `-H` follows a .git that is a symlink.
_branches_in_progress() {
  local common
  common=$(git rev-parse --git-common-dir 2>/dev/null) || return 1
  [[ -d "$common" ]] || return 1
  find -H "$common" -maxdepth 4 \( -path '*/rebase-*/head-name' -o -path '*/rebase-merge/update-refs' \
    -o -name BISECT_START \) -type f -exec awk 1 {} + 2>/dev/null
}

# _worktree_status <branch>
# "live" if the branch is in use: checked out in a worktree whose directory still
# exists, or being rebased or bisected in one (see _branches_in_progress). "none"
# otherwise (a record whose directory was deleted is stale, not live); "unknown" if
# either lookup fails and the other did not find the branch. Directory existence is
# tested directly rather than via the `prunable` annotation, which older git
# versions do not emit. Names are compared without regard to case: on a
# case-insensitive disk `Topic` and `topic` are one branch, and elsewhere a false
# "live" only keeps a branch.
_worktree_status() {
  local listing paths busy hit wpath
  listing=$(git worktree list --porcelain 2>/dev/null) || { echo "unknown"; return; }
  paths=$(awk -v want="branch refs/heads/$1" '
    /^worktree / { p = substr($0, 10) }
    tolower($0) == tolower(want) { print p }' <<<"$listing" 2>/dev/null) || { echo "unknown"; return; }
  while IFS= read -r wpath; do
    if [[ -n "$wpath" && -d "$wpath" ]]; then echo "live"; return; fi
  done <<<"$paths"
  busy=$(_branches_in_progress) || { echo "unknown"; return; }
  hit=$(awk -v want="$1" '
    { line = $0; sub(/^refs\/heads\//, "", line) }
    tolower(line) == tolower(want) { print }' <<<"$busy" 2>/dev/null) || { echo "unknown"; return; }
  if [[ -n "$hit" ]]; then echo "live"; else echo "none"; fi
}

# _owner_hint <branch>
# "tool" when the branch name starts with a prefix in CRAFT_TRIAGE_TOOL_PREFIXES
# (space-separated; default "codex/ dependabot/"; set but empty disables the
# hint), else "none". Advisory only: unlisted tool prefixes read "none".
_owner_hint() {
  local prefix rest="${CRAFT_TRIAGE_TOOL_PREFIXES-codex/ dependabot/} "
  [[ -n "${1:-}" ]] || { echo "unknown"; return; }
  while [[ -n "$rest" ]]; do
    prefix="${rest%% *}"
    rest="${rest#* }"
    if [[ -n "$prefix" && "$1" == "$prefix"* ]]; then echo "tool"; return; fi
  done
  echo "none"
}

# Largest PR list requested per branch. A result this long may be truncated, so what is
# missing from it proves nothing; an open PR that is in it still counts.
_PR_LOOKUP_LIMIT=100

# _pr_evidence <branch> <tip-sha> <base>
# Echoes four space-separated words: pr_state pr_open pr_head_match pr_merge_in_base.
# One `gh` call covers open and merged PRs. Fork PRs (isCrossRepository) are
# ignored: a same-named branch in a fork says nothing about this branch.
# Any lookup failure or a non-array reply yields "unknown" for all four, never
# "none"/"no". So does a list at the request limit, except that pr_open is "yes" when
# the list shows a same-repo open PR.
_pr_evidence() {
  local branch="$1" tip="$2" base="$3"
  local unknown="unknown unknown unknown unknown"
  command -v gh >/dev/null 2>&1 || { echo "$unknown"; return; }
  [[ -n "$tip" ]] || { echo "$unknown"; return; }

  local prs count
  prs=$(gh pr list --head "$branch" --state all --limit "$_PR_LOOKUP_LIMIT" \
    --json number,state,headRefOid,mergeCommit,isCrossRepository 2>/dev/null) || { echo "$unknown"; return; }
  count=$(jq -e 'if type == "array" then length else error("not an array") end' <<<"$prs" 2>/dev/null) \
    || { echo "$unknown"; return; }
  if (( count >= _PR_LOOKUP_LIMIT )); then
    if jq -e 'any(.[]; .state == "OPEN" and ((.isCrossRepository // false) | not))' <<<"$prs" >/dev/null 2>&1; then
      echo "unknown yes unknown unknown"
    else
      echo "$unknown"
    fi
    return
  fi

  # `|` is a non-whitespace separator, so empty fields survive `read`. A merged
  # PR with no merge commit is encoded "-" so the oid list is never empty.
  local fields state open head_match oids
  fields=$(jq -r --arg tip "$tip" '
    (map(select((.isCrossRepository // false) | not))) as $same
    | ($same | map(select(.state == "MERGED"))) as $merged
    | ($merged | map(select(.headRefOid == $tip))) as $hit
    | [ (if any(.[]; .state == "MERGED") then "merged" else "unknown" end),
        (if any($same[]; .state == "OPEN") then "yes" else "no" end),
        (if ($hit | length) > 0 then "match"
         elif ($merged | length) > 0 then "mismatch" else "none" end),
        ($hit | map(.mergeCommit.oid // "-") | join(",")) ]
    | join("|")' <<<"$prs" 2>/dev/null) || { echo "$unknown"; return; }
  IFS='|' read -r state open head_match oids <<<"$fields"

  # For a head match, is the PR's merge commit actually reachable from base?
  # yes if any matching PR's merge commit is; unknown if one could not be
  # checked; otherwise no. "na" when there is no head match.
  local merge_in_base="na"
  if [[ "$head_match" == "match" ]]; then
    merge_in_base="no"
    local oid st saw_unknown=0 rest="${oids},"
    while [[ -n "$rest" ]]; do
      oid="${rest%%,*}"
      rest="${rest#*,}"
      [[ -n "$oid" ]] || continue
      if [[ "$oid" == "-" ]]; then saw_unknown=1; continue; fi
      st=$(_ancestry_state "$oid" "$base")
      case "$st" in
        ancestor) merge_in_base="yes"; break ;;
        unknown) saw_unknown=1 ;;
      esac
    done
    if [[ "$merge_in_base" != "yes" && "$saw_unknown" == "1" ]]; then
      merge_in_base="unknown"
    fi
  fi
  echo "$state $open $head_match $merge_in_base"
}

# branch_cleanup_dry_run [base]
# Collection-only preview for `dev/git` Operation 4's branch-cleanup step.
# Emits one JSON object per line (JSONL) — never mutates, never runs
# `git branch -D`/`-d`. Evidence only: it emits no verdict.
#
# Output contract (every field is always present; no empty strings):
#   {"branch": <name>, "tip": <full object id of the inspected tip, or "unknown">,
#    "merge_evidence": "merged"|"squash-merged"|"not-merged"|"unknown",
#    "ancestor_result": "ancestor"|"not-ancestor"|"unknown" ("unknown" on any
#    `merge-base --is-ancestor` exit other than 0/1),
#    "pr_state": "merged"|"unknown" (best-effort; "unknown" when `gh` is unavailable,
#    fails, or no merged PR is found),
#    "pr_open": "yes"|"no"|"unknown" (a same-repo open PR exists for the branch),
#    "pr_head_match": "match"|"mismatch"|"none"|"unknown" (a same-repo merged PR's
#    headRefOid equals the branch tip / merged PRs exist but none match / no merged
#    PR / lookup failed or may be truncated),
#    "pr_merge_in_base": "yes"|"no"|"na"|"unknown" (for a head match, the PR's merge
#    commit is reachable from base; "na" without a head match),
#    "upstream_status": "none"|"ahead"|"present"|"unknown" (see _upstream_status;
#    "ahead" = upstream exists but the tip is unpushed),
#    "remote_copy": "yes"|"no"|"unknown" (some remote-tracking ref contains the tip,
#    under any name; as of the last fetch),
#    "worktree_status": "live"|"none"|"unknown" (checked out, being rebased or
#    being bisected in a worktree; see _worktree_status),
#    "owner_hint": "tool"|"none"|"unknown" (branch-name prefix list, advisory),
#    "scoped_diff_result": "clean"|"has-diff"|"unknown"
#    (see _tree_diff; "unknown" when a commit cannot be read — e.g. a broken ref —
#    never treated as equivalent to a clean diff)}
#
# Skips the base branch (also when base is given as an alias or a remote-tracking name),
# the long-lived branches `main`, `master`, `dev`, `develop` and `draft` (with base `main`, a
# released `dev` is fully merged), the current branch, and aliases (symbolic refs such as `develop` ->
# `dev`): an alias has no commits of its own, and deleting through one would delete the
# branch it points to.
#
# <base> must name a branch. For a commit, a tag or an expression such as `dev~0` or a range it prints
# nothing, says why on stderr and returns 1: it could not tell which branch is the base,
# and would list that branch itself as landed. A base that does not exist reads "unknown".
branch_cleanup_dry_run() {
  local base="${1:-dev}"
  local current
  current=$(git branch --show-current 2>/dev/null)

  local merge_evidence ancestor_result tip pr_state pr_open pr_head_match pr_merge_in_base
  local scoped_diff_result upstream_status worktree_status owner_hint remote_copy
  local ref_line branch base_ref base_commit base_name local_names remote remote_prefix
  # The local branch that base really names: `develop` -> dev, `origin/dev` -> dev.
  base_ref=$(_base_ref "$base") || base_ref=""
  base_commit=$(git rev-parse --verify --quiet "${base_ref:-$base}^{commit}" 2>/dev/null) || base_commit=""
  case "$base_ref" in
    refs/heads/*) base_name="${base_ref#refs/heads/}" ;;
    refs/remotes/*/*)
      base_name="${base_ref#refs/remotes/}"
      remote_prefix="${base_name%%/*}"
      while IFS= read -r remote; do # a remote name may contain a slash: the longest one wins
        [[ "$base_name" == "$remote"/* && ${#remote} -gt ${#remote_prefix} ]] && remote_prefix="$remote"
      done <<<"$(git remote 2>/dev/null)"
      base_name="${base_name#"$remote_prefix"/}"
      ;;
    *)
      if [[ -n "$base_commit" ]] || ! git check-ref-format "refs/heads/$base" 2>/dev/null; then
        printf '%s\n' "branch_cleanup_dry_run: $base is not a branch, so nothing was checked. Give a branch name such as dev or origin/dev." >&2
        return 1
      fi
      base_name="$base"
      ;;
  esac
  # On a Mac, DEV also opens the branch dev. Only without an exact match, or a different
  # branch (dev and Dev) would be hidden.
  # Full names: the short name of a branch that shares its name with a tag is heads/<name>.
  local_names=$(git for-each-ref --format='%(refname)' refs/heads/ 2>/dev/null | sed 's|^refs/heads/||') || local_names=""
  if ! grep -Fxq -- "$base_name" <<<"$local_names"; then
    base_name=$(grep -Fix -- "$base_name" <<<"$local_names") || base_name=""
    base_name="${base_name%%$'\n'*}"
  fi
  git for-each-ref --format='%(symref)|%(refname)' refs/heads/ 2>/dev/null | while IFS= read -r ref_line; do
    [[ "$ref_line" == "|"* ]] || continue # an alias: the symref target comes first
    branch="${ref_line#|refs/heads/}"
    case "$branch" in main | master | dev | develop | draft) continue ;; esac
    [[ "$branch" == "$base_name" || "$branch" == "$current" ]] && continue

    # Read the tip once and judge that commit: every field then describes the same tip.
    tip=$(git rev-parse --verify --quiet "refs/heads/${branch}^{commit}" 2>/dev/null) || tip=""
    ancestor_result=$(_ancestry_state "$tip" "$base_commit")
    merge_evidence=$(_landed_evidence "$ancestor_result" "$base_commit" "$tip")
    read -r pr_state pr_open pr_head_match pr_merge_in_base <<<"$(_pr_evidence "$branch" "$tip" "$base_commit")"

    scoped_diff_result=$(_tree_diff "$base_commit" "$tip")
    remote_copy=$(_remote_copy "$tip")
    upstream_status=$(_upstream_status "$branch")
    worktree_status=$(_worktree_status "$branch")
    owner_hint=$(_owner_hint "$branch")

    jq -cn --arg branch "$branch" --arg me "$merge_evidence" --arg ar "$ancestor_result" \
      --arg ps "$pr_state" --arg po "$pr_open" --arg phm "$pr_head_match" \
      --arg pmb "$pr_merge_in_base" --arg us "$upstream_status" \
      --arg ws "$worktree_status" --arg oh "$owner_hint" --arg rc "$remote_copy" \
      --arg sd "$scoped_diff_result" --arg tp "${tip:-unknown}" \
      '{branch: $branch, tip: $tp, merge_evidence: $me, ancestor_result: $ar, pr_state: $ps,
        pr_open: $po, pr_head_match: $phm, pr_merge_in_base: $pmb,
        upstream_status: $us, remote_copy: $rc, worktree_status: $ws, owner_hint: $oh,
        scoped_diff_result: $sd}'
  done
}
