#!/usr/bin/env bash
# Test suite for lib/git-utils.sh — worktree_clean_dry_run() / branch_cleanup_dry_run()
# Phase 0 of docs/specs/ (see ORCHESTRATE-repo-triage.md) — `dev/git` Operation 5
# and Operation 4's dry-run / structured-output contract.
# Run from project root: bash tests/test_git_dryrun.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GIT_UTILS="${SCRIPT_DIR}/../lib/git-utils.sh"

T_RED='\033[0;31m'
T_GREEN='\033[0;32m'
T_BLUE='\033[0;34m'
T_BOLD='\033[1m'
T_NC='\033[0m'

TOTAL=0; PASS=0; FAIL=0
declare -a FAILED_NAMES=()
declare -a CLEANUP_DIRS=()

cleanup() {
    for dir in "${CLEANUP_DIRS[@]}"; do
        [[ -d "$dir" ]] && rm -rf "$dir"
    done
}
trap cleanup EXIT

# One unique root per run, created in the parent shell: make_tmpdir runs in a
# $(...) subshell, so appending to CLEANUP_DIRS there never reaches the EXIT trap.
RUN_TMP=$(mktemp -d "${TMPDIR:-/tmp}/git-dryrun-test-run.XXXXXX")
CLEANUP_DIRS+=("$RUN_TMP")

make_tmpdir() {
    local dir
    dir=$(mktemp -d "${RUN_TMP}/d.XXXXXX")
    CLEANUP_DIRS+=("$dir")
    echo "$dir"
}

run_test() {
    local name="$1" expected="$2" actual="$3"
    TOTAL=$((TOTAL + 1))
    if [[ "$actual" == "$expected" ]]; then
        PASS=$((PASS + 1))
        echo -e "  ${T_GREEN}PASS${T_NC}  $name"
    else
        FAIL=$((FAIL + 1))
        FAILED_NAMES+=("$name")
        echo -e "  ${T_RED}FAIL${T_NC}  $name  (expected='$expected', got='$actual')"
    fi
}

assert_true() {
    local name="$1" cond="$2"
    TOTAL=$((TOTAL + 1))
    if [[ "$cond" == "1" ]]; then
        PASS=$((PASS + 1))
        echo -e "  ${T_GREEN}PASS${T_NC}  $name"
    else
        FAIL=$((FAIL + 1))
        FAILED_NAMES+=("$name")
        echo -e "  ${T_RED}FAIL${T_NC}  $name"
    fi
}

# ============================================================================
# Pre-flight
# ============================================================================

if [[ ! -f "$GIT_UTILS" ]]; then
    echo -e "${T_RED}ERROR${T_NC}: $GIT_UTILS not found"
    exit 1
fi

# shellcheck source=../lib/git-utils.sh
source "$GIT_UTILS"

if ! command -v jq >/dev/null 2>&1; then
    echo -e "${T_RED}ERROR${T_NC}: jq is required for this test suite"
    exit 1
fi

make_repo() {
    local repo
    repo=$(make_tmpdir)
    (
        cd "$repo"
        git init -b main --quiet
        git config user.email "test@test.com"
        git config user.name "Test User"
        echo "# README" > README.md
        git add README.md
        git commit -m "Initial commit" --quiet
        git branch dev
    )
    echo "$repo"
}

add_commit() {
    local repo="$1" msg="$2" file="${3:-file.txt}"
    echo "$msg" >> "${repo}/${file}"
    git -C "$repo" add "$file"
    git -C "$repo" commit -m "$msg" --quiet
}

# ============================================================================
# Group 1: branch_cleanup_dry_run — squash-merged branch, no mutation
# ============================================================================

echo -e "${T_BLUE}--- Group 1: branch_cleanup_dry_run (squash-merged) ---${T_NC}"

REPO1=$(make_repo)
git -C "$REPO1" checkout dev --quiet
git -C "$REPO1" checkout -b "feature/sq-test" --quiet
add_commit "$REPO1" "feat: feature work" "feature.txt"
git -C "$REPO1" checkout dev --quiet
git -C "$REPO1" merge --squash "feature/sq-test" --quiet
git -C "$REPO1" commit -m "squash: feature work" --quiet

BRANCHES_BEFORE=$(git -C "$REPO1" branch --format='%(refname:short)' | sort)
OUT1=$(cd "$REPO1" && branch_cleanup_dry_run dev)
BRANCHES_AFTER=$(git -C "$REPO1" branch --format='%(refname:short)' | sort)

run_test "branch_cleanup_zero_mutation" "$BRANCHES_BEFORE" "$BRANCHES_AFTER"

LINE1=$(echo "$OUT1" | grep '"feature/sq-test"')
run_test "branch_cleanup_emits_squash_candidate" "1" "$( [[ -n "$LINE1" ]] && echo 1 || echo 0)"

MERGE_EVIDENCE=$(echo "$LINE1" | jq -r '.merge_evidence')
run_test "branch_cleanup_merge_evidence_squash" "squash-merged" "$MERGE_EVIDENCE"

SCOPED_DIFF=$(echo "$LINE1" | jq -r '.scoped_diff_result')
run_test "branch_cleanup_scoped_diff_clean" "clean" "$SCOPED_DIFF"

# finding 2: the collector records the inspected tip so a delete can be bound to it.
run_test "branch_cleanup_records_tip" "$(git -C "$REPO1" rev-parse feature/sq-test)" "$(echo "$LINE1" | jq -r '.tip')"

KEYS=$(echo "$LINE1" | jq -S -c 'keys')
run_test "branch_cleanup_output_shape" '["ancestor_result","branch","merge_evidence","owner_hint","pr_head_match","pr_merge_in_base","pr_open","pr_state","remote_copy","scoped_diff_result","tip","upstream_status","worktree_status"]' "$KEYS"

# ============================================================================
# Group 2: branch_cleanup_dry_run — active/unmerged branch NOT flagged
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 2: branch_cleanup_dry_run (active branch) ---${T_NC}"

REPO2=$(make_repo)
git -C "$REPO2" checkout dev --quiet
git -C "$REPO2" checkout -b "feature/active" --quiet
add_commit "$REPO2" "feat: still in progress" "wip.txt"
git -C "$REPO2" checkout dev --quiet

OUT2=$(cd "$REPO2" && branch_cleanup_dry_run dev)
LINE2=$(echo "$OUT2" | grep '"feature/active"')
MERGE_EVIDENCE2=$(echo "$LINE2" | jq -r '.merge_evidence')
run_test "branch_cleanup_active_branch_not_merged" "not-merged" "$MERGE_EVIDENCE2"

# ============================================================================
# Group 3: worktree_clean_dry_run — squash-merged worktree, no mutation
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 3: worktree_clean_dry_run (squash-merged worktree) ---${T_NC}"

REPO3=$(make_repo)
git -C "$REPO3" checkout dev --quiet
git -C "$REPO3" checkout -b "feature/wt-sq" --quiet
add_commit "$REPO3" "feat: worktree feature" "wtfeature.txt"
git -C "$REPO3" checkout dev --quiet

WT_DIR=$(make_tmpdir)
rmdir "$WT_DIR" 2>/dev/null || true
git -C "$REPO3" worktree add "$WT_DIR" "feature/wt-sq" --quiet
WT_DIR_RESOLVED=$(cd "$(dirname "$WT_DIR")" && pwd -P)/$(basename "$WT_DIR")

git -C "$REPO3" merge --squash "feature/wt-sq" --quiet
git -C "$REPO3" commit -m "squash: worktree feature" --quiet

WORKTREES_BEFORE=$(git -C "$REPO3" worktree list --porcelain)
OUT3=$(cd "$REPO3" && worktree_clean_dry_run dev)
WORKTREES_AFTER=$(git -C "$REPO3" worktree list --porcelain)

run_test "worktree_clean_zero_mutation" "$WORKTREES_BEFORE" "$WORKTREES_AFTER"

LINE3=$(echo "$OUT3" | grep '"feature/wt-sq"')
run_test "worktree_clean_emits_squash_candidate" "1" "$( [[ -n "$LINE3" ]] && echo 1 || echo 0)"

WT_EVIDENCE=$(echo "$LINE3" | jq -r '.is_merged_evidence')
run_test "worktree_clean_evidence_squash" "squash-merged" "$WT_EVIDENCE"

WT_PATH=$(echo "$LINE3" | jq -r '.path')
run_test "worktree_clean_path_matches" "$WT_DIR_RESOLVED" "$WT_PATH"

WT_KEYS=$(echo "$LINE3" | jq -S -c 'keys')
run_test "worktree_clean_output_shape" '["branch","is_merged_evidence","lock_status","path"]' "$WT_KEYS"

# Main worktree is never emitted as a candidate
MAIN_LINE=$(echo "$OUT3" | grep -c "\"$REPO3\"" || true)
run_test "worktree_clean_excludes_main_worktree" "0" "$MAIN_LINE"

# ============================================================================
# Group 4: Non-goal — neither function calls a mutating git subcommand
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 4: Non-goal (never mutates) ---${T_NC}"

MUTATING_CALLS=$(grep -nE 'git (branch -D|branch -d|worktree remove|worktree prune)' "$GIT_UTILS" | grep -vE '^[0-9]+:[[:space:]]*#' || true)
assert_true "git_utils_never_calls_mutating_commands" "$( [[ -z "$MUTATING_CALLS" ]] && echo 1 || echo 0)"

# ============================================================================
# Shims: fake `gh` (canned PR JSON / forced failure) and a `git` wrapper that
# can force `merge-base --is-ancestor` to a chosen exit code. Both sit first on
# PATH only inside the subshells below, so the groups above are untouched.
# (GRILL-branch-triage-verdicts decisions 9, 11, 13.)
# ============================================================================

REAL_GIT=$(command -v git)
SHIM_DIR=$(make_tmpdir)
cat > "${SHIM_DIR}/gh" <<'SHIM'
#!/usr/bin/env bash
if [[ -n "${GH_SHIM_FAIL:-}" ]]; then echo "gh: simulated failure" >&2; exit 1; fi
cat "${GH_SHIM_JSON:?GH_SHIM_JSON unset}"
SHIM
cat > "${SHIM_DIR}/git" <<SHIM
#!/usr/bin/env bash
if [[ -n "\${GIT_SHIM_ANCESTOR_RC:-}" && "\$1" == "merge-base" && "\$2" == "--is-ancestor" ]]; then
  exit "\$GIT_SHIM_ANCESTOR_RC"
fi
# Fail only the upstream query (branch enumeration also uses for-each-ref).
if [[ -n "\${GIT_SHIM_UPSTREAM_FAIL:-}" && "\$1" == "for-each-ref" && "\$*" == *"upstream"* ]]; then exit 1; fi
if [[ -n "\${GIT_SHIM_WORKTREE_FAIL:-}" && "\$1" == "worktree" && "\$2" == "list" ]]; then exit 1; fi
if [[ -n "\${GIT_SHIM_REMOTE_FAIL:-}" && "\$1" == "for-each-ref" && "\$*" == *"--contains"* ]]; then exit 1; fi
exec "${REAL_GIT}" "\$@"
SHIM
chmod +x "${SHIM_DIR}/gh" "${SHIM_DIR}/git"

# branch_json <repo> <branch> [ENV=VAL ...] -> the branch's JSONL line, shims on PATH.
branch_json() {
    local repo="$1" branch="$2"; shift 2
    (cd "$repo" && env PATH="${SHIM_DIR}:${PATH}" "$@" bash -c \
        'source "$0"; branch_cleanup_dry_run dev' "$GIT_UTILS") | grep "\"${branch}\""
}

# pr_entry <number> <state> <headRefOid> <mergeOid|null> <isCrossRepository>
pr_entry() {
    jq -cn --argjson n "$1" --arg s "$2" --arg h "$3" --arg m "$4" --argjson x "$5" \
        '{number:$n, state:$s, headRefOid:$h, isCrossRepository:$x,
          mergeCommit:(if $m == "null" then null else {oid:$m} end)}'
}

# pr_file: slurp PR entries from stdin into a JSON array file. Fails the whole run
# if the result is not a flat array of objects, so a malformed fixture cannot
# silently satisfy an assertion (GRILL decision 13).
pr_file() {
    local f; f=$(make_tmpdir)/prs.json
    jq -cs '.' > "$f"
    if ! jq -e 'type == "array" and all(.[]; type == "object")' "$f" >/dev/null 2>&1; then
        echo "FIXTURE ERROR: invalid PR JSON in $f" >&2
        # pr_file runs inside $(...); `exit` would only end that subshell, so
        # signal the main script ($$ is the parent shell's PID) to abort the run.
        kill -TERM $$
        exit 2
    fi
    echo "$f"
}

# Fixture: feature/p1 has tip T (not an ancestor of dev); dev holds squash commit S.
REPO5=$(make_repo)
git -C "$REPO5" checkout dev --quiet
git -C "$REPO5" checkout -b "feature/p1" --quiet
add_commit "$REPO5" "feat: p1 work" "p1.txt"
TIP5=$(git -C "$REPO5" rev-parse feature/p1)
git -C "$REPO5" checkout dev --quiet
git -C "$REPO5" merge --squash "feature/p1" --quiet
git -C "$REPO5" commit -m "squash: p1" --quiet
SQUASH5=$(git -C "$REPO5" rev-parse dev)
OTHER5=$(git -C "$REPO5" rev-parse main)

# ============================================================================
# Group 5: ancestor_result — exit 1 is "not-ancestor", other failures are "unknown"
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 5: ancestor_result exit-code mapping (decision 9) ---${T_NC}"

anc() { branch_json "$REPO5" "feature/p1" GH_SHIM_FAIL=1 "$@" | jq -r '.ancestor_result'; }
run_test "ancestry_rc0_is_ancestor"        "ancestor"     "$(anc GIT_SHIM_ANCESTOR_RC=0)"
run_test "ancestry_rc1_is_not_ancestor"    "not-ancestor" "$(anc GIT_SHIM_ANCESTOR_RC=1)"
run_test "ancestry_rc128_is_unknown"       "unknown"      "$(anc GIT_SHIM_ANCESTOR_RC=128)"
run_test "ancestry_rc129_is_unknown"       "unknown"      "$(anc GIT_SHIM_ANCESTOR_RC=129)"

# ============================================================================
# Group 6: PR evidence — pr_open / pr_head_match / pr_merge_in_base (decisions 8, 11)
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 6: PR evidence fields (decisions 8, 11) ---${T_NC}"

# pr_ev <json-file|FAIL> -> "open|head_match|merge_in_base"
pr_ev() {
    local src="$1" line
    if [[ "$src" == "FAIL" ]]; then
        line=$(branch_json "$REPO5" "feature/p1" GH_SHIM_FAIL=1)
    else
        line=$(branch_json "$REPO5" "feature/p1" GH_SHIM_JSON="$src")
    fi
    echo "$line" | jq -r '[.pr_open, .pr_head_match, .pr_merge_in_base] | join("|")'
}

F=$(pr_entry 1 MERGED "$TIP5" "$SQUASH5" false | pr_file)
run_test "pr_match_head_and_merge_in_base"   "no|match|yes"      "$(pr_ev "$F")"

F=$(pr_entry 1 MERGED "$OTHER5" "$SQUASH5" false | pr_file)
run_test "pr_head_mismatch"                  "no|mismatch|na"    "$(pr_ev "$F")"

# Planted control: an empty PR head must never match (empty-operand guard).
F=$(pr_entry 1 MERGED "" "$SQUASH5" false | pr_file)
run_test "pr_empty_head_never_matches"       "no|mismatch|na"    "$(pr_ev "$F")"

F=$(printf '' | pr_file)
run_test "pr_none_found"                     "no|none|na"        "$(pr_ev "$F")"

F=$( { pr_entry 1 MERGED "$TIP5" "$SQUASH5" false; pr_entry 2 OPEN "$TIP5" null false; } | pr_file)
run_test "pr_open_and_merged_collision"      "yes|match|yes"     "$(pr_ev "$F")"

# Fork PR with the same branch name and tip is ignored entirely.
F=$(pr_entry 1 MERGED "$TIP5" "$SQUASH5" true | pr_file)
run_test "pr_fork_head_ignored"              "no|none|na"        "$(pr_ev "$F")"

# PR merged into some other branch: head matches but the merge commit is not in base.
F=$(pr_entry 1 MERGED "$TIP5" "$TIP5" false | pr_file)
run_test "pr_merge_commit_not_in_base"       "no|match|no"       "$(pr_ev "$F")"

# Merge commit object absent locally (shallow/unfetched): unknown, never "no".
F=$(pr_entry 1 MERGED "$TIP5" "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa" false | pr_file)
run_test "pr_missing_merge_object_unknown"   "no|match|unknown"  "$(pr_ev "$F")"

F=$(pr_entry 1 MERGED "$TIP5" null false | pr_file)
run_test "pr_null_merge_commit_unknown"      "no|match|unknown"  "$(pr_ev "$F")"

# Planted control: a failed lookup must read unknown, never "none".
run_test "pr_gh_failure_is_unknown"          "unknown|unknown|unknown" "$(pr_ev FAIL)"

# A result list as long as the request limit may be truncated: unknown.
F=$(for i in $(seq 1 100); do pr_entry "$i" CLOSED "$OTHER5" null false; done | pr_file)
run_test "pr_result_at_limit_is_unknown"     "unknown|unknown|unknown" "$(pr_ev "$F")"

# ============================================================================
# Group 7: Collector never mutates — git spy rejects mutating subcommands
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 7: git spy (decision 13) ---${T_NC}"

SPY_DIR=$(make_tmpdir)
SPY_LOG="${SPY_DIR}/calls.log"
cat > "${SPY_DIR}/git" <<SHIM
#!/usr/bin/env bash
echo "\$*" >> "${SPY_LOG}"
case "\$1" in
  branch) for a in "\$@"; do [[ "\$a" == "-d" || "\$a" == "-D" || "\$a" == "--delete" || "\$a" == "-m" || "\$a" == "-M" ]] && { echo "SPY: mutating \$*" >&2; exit 99; }; done ;;
  worktree) [[ "\$2" == "remove" || "\$2" == "prune" || "\$2" == "add" || "\$2" == "move" ]] && { echo "SPY: mutating \$*" >&2; exit 99; } ;;
  update-ref|checkout|switch|reset|commit|push|merge|rebase|gc|prune) echo "SPY: mutating \$*" >&2; exit 99 ;;
esac
exec "${REAL_GIT}" "\$@"
SHIM
chmod +x "${SPY_DIR}/git"
F=$(pr_entry 1 MERGED "$TIP5" "$SQUASH5" false | pr_file)
(cd "$REPO5" && env PATH="${SPY_DIR}:${SHIM_DIR}:${PATH}" GH_SHIM_JSON="$F" bash -c \
    'source "$0"; branch_cleanup_dry_run dev; worktree_clean_dry_run dev' "$GIT_UTILS" >/dev/null 2>"${SPY_DIR}/stderr.log")
SPY_HITS=$(grep -c 'SPY: mutating' "${SPY_DIR}/stderr.log" || true)
SPY_CALLS=$(wc -l < "$SPY_LOG" | tr -d ' ')
run_test "spy_no_mutating_git_calls"         "0" "$SPY_HITS"
# Guard: the spy must actually have seen git run, or a silent pass proves nothing.
assert_true "spy_observed_git_calls"         "$( [[ "$SPY_CALLS" -gt 0 ]] && echo 1 || echo 0)"

# ============================================================================
# Group 8: upstream_status / worktree_status / owner_hint (decisions 8, 15)
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 8: upstream, worktree and owner evidence ---${T_NC}"

REPO8=$(make_repo)
BARE8=$(make_tmpdir)
git -C "$BARE8" init --bare -q
git -C "$REPO8" remote add origin "$BARE8"
git -C "$REPO8" push -q origin main dev

mkbranch8() { # <name>: new branch off dev with one commit, back on dev
    git -C "$REPO8" checkout -q -b "$1" dev
    add_commit "$REPO8" "work on $1" "${1//\//_}.txt"
    git -C "$REPO8" checkout -q dev
}
push8() { git -C "$REPO8" push -q -u origin "$1" 2>/dev/null; }

mkbranch8 feature/nopush
mkbranch8 feature/pushed;  push8 feature/pushed
mkbranch8 feature/ahead;   push8 feature/ahead
git -C "$REPO8" checkout -q feature/ahead
add_commit "$REPO8" "unpushed follow-up" "ahead_extra.txt"
git -C "$REPO8" checkout -q dev
mkbranch8 feature/gone;    push8 feature/gone
git -C "$REPO8" push -q origin --delete feature/gone 2>/dev/null
git -C "$REPO8" fetch -q --prune origin

# remote_copy fixtures (decision 16): a same-named remote branch with no upstream
# configured (the gh-pages case), and a tip held under a different remote name while
# the configured upstream is something else (the codex/release-4-8-1 case).
mkbranch8 feature/samename; git -C "$REPO8" push -q origin feature/samename 2>/dev/null
mkbranch8 feature/othername
git -C "$REPO8" branch -q --set-upstream-to=origin/dev feature/othername
git -C "$REPO8" push -q origin feature/othername:refs/heads/mirror/othername 2>/dev/null
git -C "$REPO8" fetch -q origin

# Worktrees: one live, one whose directory was deleted (a stale record).
WT8_LIVE=$(make_tmpdir); rmdir "$WT8_LIVE"
git -C "$REPO8" worktree add -q "$WT8_LIVE" -b feature/wt-live dev
WT8_STALE=$(make_tmpdir); rmdir "$WT8_STALE"
git -C "$REPO8" worktree add -q "$WT8_STALE" -b feature/wt-stale dev
rm -rf "$WT8_STALE"

# owner_hint branches
for b in codex/x dependabot/y bot/w; do git -C "$REPO8" branch "$b" dev; done

field8() { # <branch> <field> [ENV=VAL ...]
    local br="$1" fld="$2"; shift 2
    branch_json "$REPO8" "$br" GH_SHIM_FAIL=1 "$@" | jq -r --arg f "$fld" '.[$f]'
}

run_test "upstream_none_when_not_pushed"      "none"    "$(field8 feature/nopush upstream_status)"
run_test "upstream_present_when_pushed"       "present" "$(field8 feature/pushed upstream_status)"
run_test "upstream_ahead_when_unpushed_tip"   "ahead"   "$(field8 feature/ahead upstream_status)"
run_test "upstream_none_when_remote_gone"     "none"    "$(field8 feature/gone upstream_status)"
run_test "upstream_unknown_when_query_fails"  "unknown" "$(field8 feature/pushed upstream_status GIT_SHIM_UPSTREAM_FAIL=1)"

run_test "remote_copy_no_when_not_pushed"        "no"      "$(field8 feature/nopush remote_copy)"
run_test "remote_copy_yes_when_pushed"           "yes"     "$(field8 feature/pushed remote_copy)"
run_test "remote_copy_no_when_tip_unpushed"      "no"      "$(field8 feature/ahead remote_copy)"
run_test "remote_copy_no_when_remote_gone"       "no"      "$(field8 feature/gone remote_copy)"
run_test "remote_copy_yes_without_upstream"      "yes"     "$(field8 feature/samename remote_copy)"
run_test "samename_upstream_still_none"          "none"    "$(field8 feature/samename upstream_status)"
run_test "remote_copy_yes_under_other_name"      "yes"     "$(field8 feature/othername remote_copy)"
run_test "othername_upstream_reads_ahead"        "ahead"   "$(field8 feature/othername upstream_status)"
run_test "remote_copy_unknown_when_query_fails"  "unknown" "$(field8 feature/pushed remote_copy GIT_SHIM_REMOTE_FAIL=1)"

run_test "worktree_live_when_checked_out"     "live"    "$(field8 feature/wt-live worktree_status)"
run_test "worktree_none_when_not_checked_out" "none"    "$(field8 feature/nopush worktree_status)"
run_test "worktree_none_when_dir_deleted"     "none"    "$(field8 feature/wt-stale worktree_status)"
run_test "worktree_unknown_when_list_fails"   "unknown" "$(field8 feature/wt-live worktree_status GIT_SHIM_WORKTREE_FAIL=1)"

run_test "owner_tool_codex_prefix"            "tool"    "$(field8 codex/x owner_hint)"
run_test "owner_tool_dependabot_prefix"       "tool"    "$(field8 dependabot/y owner_hint)"
run_test "owner_none_for_feature_prefix"      "none"    "$(field8 feature/nopush owner_hint)"
run_test "owner_custom_prefix_list_hit"       "tool"    "$(field8 bot/w owner_hint CRAFT_TRIAGE_TOOL_PREFIXES='bot/')"
run_test "owner_custom_prefix_list_replaces_default" "none" "$(field8 codex/x owner_hint CRAFT_TRIAGE_TOOL_PREFIXES='bot/')"

# Decision 8: no field is ever an empty string, on any branch, in any state.
ALL8=$( (cd "$REPO8" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 bash -c \
    'source "$0"; branch_cleanup_dry_run dev' "$GIT_UTILS") )
EMPTY8=$(echo "$ALL8" | jq -c 'select([.[]] | any(. == "" or . == null))' | wc -l | tr -d ' ')
run_test "no_empty_or_null_fields_any_branch" "0" "$EMPTY8"
assert_true "group8_emitted_all_fixture_branches" \
    "$( [[ "$(echo "$ALL8" | grep -c .)" -ge 9 ]] && echo 1 || echo 0)"

# ============================================================================
# Group: is_squash_merged under pipefail with a large `git cherry` output (#375)
# `echo "$big" | grep -q` is killed by SIGPIPE once grep -q matches early, so
# the pipeline fails under pipefail and a branch with unmerged commits reads SAFE.
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group: is_squash_merged pipefail (#375) ---${T_NC}"

# Defined outside $(...): bash 3.2 mis-parses `case` patterns inside command substitution.
sq375_run() {
    set -o pipefail
    source "$GIT_UTILS"
    git() {
        case "$1" in
            rev-parse) echo "id-${!#}" ;;
            merge-tree) echo 'id-dev^{tree}' ;; # reading the cherry output wrong gives SAFE
            cherry) awk 'BEGIN{for(i=0;i<20000;i++) printf "+ %040d\n", i}' ;;
            *) return 0 ;;
        esac
    }
    local i
    for i in 1 2 3 4 5 6 7 8 9 10; do is_squash_merged dev feature/x; done | sort -u | tr '\n' ' '
}
SQ375=$(sq375_run)
run_test "is_squash_merged_large_unmerged_never_safe" "NOT_MERGED " "$SQ375"

# ============================================================================
# Group: branch names are matched literally, not as regular expressions (review finding)
# A merged `release-1` must not make an unmerged `release.1` read as merged.
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group: exact branch-name matching ---${T_NC}"

REPO_RX=$(make_repo)
git -C "$REPO_RX" checkout -q dev
git -C "$REPO_RX" checkout -q -b release.1
add_commit "$REPO_RX" "feat: only on release.1" "dot.txt"
git -C "$REPO_RX" checkout -q dev
git -C "$REPO_RX" checkout -q -b release-1
add_commit "$REPO_RX" "feat: merged release-1" "dash.txt"
git -C "$REPO_RX" checkout -q dev
git -C "$REPO_RX" merge --no-ff -q -m "merge release-1" release-1 >/dev/null 2>&1
git -C "$REPO_RX" checkout -q main
OUT_RX=$(cd "$REPO_RX" && branch_cleanup_dry_run dev)
run_test "regex_control_release_dash_1_is_merged" "merged" \
    "$(echo "$OUT_RX" | jq -r 'select(.branch == "release-1") | .merge_evidence')"
run_test "release_dot_1_is_not_merged_by_regex_collision" "not-merged" \
    "$(echo "$OUT_RX" | jq -r 'select(.branch == "release.1") | .merge_evidence')"

git -C "$REPO_RX" worktree add -q "${REPO_RX}-wt" release.1 >/dev/null 2>&1
WT_OUT_RX=$(cd "$REPO_RX" && worktree_clean_dry_run dev)
run_test "worktree_release_dot_1_is_not_merged_by_regex_collision" "not-merged" \
    "$(echo "$WT_OUT_RX" | jq -r 'select(.branch == "release.1") | .is_merged_evidence')"
rm -rf "${REPO_RX}-wt"

# ============================================================================
# Group 9: 4.9.0 release review — alias branches, operations in progress, case
# variants, local upstreams, and the same output from zsh as from bash
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 9: release review findings ---${T_NC}"

REPO9=$(make_repo)
git -C "$REPO9" branch master dev
git -C "$REPO9" symbolic-ref refs/heads/develop refs/heads/dev
for b in feature/tracks-local tool-x codex/y 'pipe|name|'; do git -C "$REPO9" branch -q "$b" dev; done
git -C "$REPO9" branch -q --set-upstream-to=dev feature/tracks-local

# A stack of two branches that conflicts with dev, so a rebase stops half way.
git -C "$REPO9" checkout -q -b feature/lower dev
echo lower > "$REPO9/conflict.txt"; git -C "$REPO9" add conflict.txt; git -C "$REPO9" commit -q -m lower
git -C "$REPO9" checkout -q -b feature/upper
add_commit "$REPO9" "upper" "upper.txt"
git -C "$REPO9" checkout -q dev
echo dev > "$REPO9/conflict.txt"; git -C "$REPO9" add conflict.txt; git -C "$REPO9" commit -q -m dev-side
git -C "$REPO9" branch feature/bisected dev
git -C "$REPO9" branch feature/idle dev
WT9_REBASE="${RUN_TMP}/wt9 rebase"; WT9_BISECT="${RUN_TMP}/wt9-bisect"
git -C "$REPO9" worktree add -q "$WT9_REBASE" feature/upper
git -C "$WT9_REBASE" rebase -q --update-refs dev >/dev/null 2>&1
git -C "$REPO9" worktree add -q "$WT9_BISECT" feature/bisected
git -C "$WT9_BISECT" bisect start >/dev/null 2>&1
git -C "$WT9_BISECT" bisect bad HEAD >/dev/null 2>&1
git -C "$WT9_BISECT" bisect good HEAD~1 >/dev/null 2>&1
git -C "$WT9_BISECT" checkout -q --detach 2>/dev/null

OUT9=$( (cd "$REPO9" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 bash -c \
    'source "$1"; branch_cleanup_dry_run dev' _ "$GIT_UTILS") )
f9() { echo "$OUT9" | jq -r --arg b "$1" --arg f "$2" 'select(.branch == $b) | .[$f]'; }

run_test "alias_branch_is_not_a_candidate"       "" "$(f9 develop branch)"
run_test "master_is_not_a_candidate"             "" "$(f9 master branch)"
run_test "branch_name_with_pipes_is_read_whole" "pipe|name|" "$(f9 "pipe|name|" branch)"
# Fixture controls: both operations really are in progress and neither branch is checked out.
run_test "fixture_no_worktree_lists_the_busy_branches" "0" \
    "$(git -C "$REPO9" worktree list --porcelain | grep -cE 'refs/heads/feature/(upper|lower|bisected)$' | tr -d ' ')"
run_test "worktree_live_while_branch_is_rebased"      "live" "$(f9 feature/upper worktree_status)"
run_test "worktree_live_while_rebase_updates_the_ref" "live" "$(f9 feature/lower worktree_status)"
run_test "worktree_live_while_branch_is_bisected"     "live" "$(f9 feature/bisected worktree_status)"
run_test "worktree_none_for_an_idle_branch"           "none" "$(f9 feature/idle worktree_status)"
run_test "upstream_none_when_it_tracks_a_local_branch" "none" "$(f9 feature/tracks-local upstream_status)"

# On a case-insensitive disk `git worktree add <dir> Feature/Case` checks out feature/case
# under the other spelling. Feed that listing directly, so the test also runs on Linux.
WT9_CASE=$(make_tmpdir)
CASE_SHIM=$(make_tmpdir)
cat > "$CASE_SHIM/git" <<SHIM
#!/bin/bash
if [[ "\$1" == worktree && "\$2" == list ]]; then
    printf 'worktree %s\nHEAD 0\nbranch refs/heads/Feature/Idle\n\n' "$WT9_CASE"; exit 0
fi
exec "$(command -v git)" "\$@"
SHIM
chmod +x "$CASE_SHIM/git"
run_test "worktree_live_for_a_case_variant" "live" \
    "$(cd "$REPO9" && PATH="$CASE_SHIM:$PATH" bash -c 'source "$1"; _worktree_status feature/idle' _ "$GIT_UTILS")"

FIND_SHIM=$(make_tmpdir); printf '#!/bin/bash\nexit 1\n' > "$FIND_SHIM/find"; chmod +x "$FIND_SHIM/find"
run_test "worktree_unknown_when_operations_cannot_be_read" "unknown" \
    "$(cd "$REPO9" && PATH="$FIND_SHIM:$PATH" bash -c 'source "$1"; _worktree_status feature/idle' _ "$GIT_UTILS")"
AWK_SHIM=$(make_tmpdir); printf '#!/bin/bash\nexit 2\n' > "$AWK_SHIM/awk"; chmod +x "$AWK_SHIM/awk"
run_test "worktree_unknown_when_the_listing_cannot_be_searched" "unknown" \
    "$(cd "$REPO9" && PATH="$AWK_SHIM:$PATH" bash -c 'source "$1"; _worktree_status dev' _ "$GIT_UTILS")"
run_test "worktree_live_wins_when_operations_cannot_be_read" "live" \
    "$(cd "$REPO9" && PATH="$FIND_SHIM:$PATH" bash -c 'source "$1"; _worktree_status dev' _ "$GIT_UTILS")"

# git accepts a .git that is a symlink to the real folder; `find` does not follow one by itself.
LINK9="${RUN_TMP}/link9"; mkdir -p "$LINK9"; ln -s "$(git -C "$WT9_BISECT" rev-parse --path-format=absolute --git-common-dir)" "$LINK9/.git"
run_test "worktree_live_when_dot_git_is_a_symlink" "live" \
    "$(cd "$LINK9" && bash -c 'source "$1"; _worktree_status feature/bisected' _ "$GIT_UTILS")"

# The base itself is never a candidate, whatever name it is given by. trunk must not be the
# current branch here, and must not be called dev, because those are skipped anyway.
BASE9=$(make_repo)
git -C "$BASE9" branch -m dev trunk
git -C "$BASE9" symbolic-ref refs/heads/mainline refs/heads/trunk
git -C "$BASE9" update-ref refs/remotes/origin/trunk trunk
git -C "$BASE9" branch feature/landed trunk
git -C "$BASE9" checkout -q -b feature/now
for base9 in trunk mainline origin/trunk refs/heads/trunk refs/heads/mainline; do
    run_test "base_is_not_a_candidate_as_${base9}" "feature/landed" \
        "$(cd "$BASE9" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 bash -c 'source "$1"; branch_cleanup_dry_run "$2"' _ "$GIT_UTILS" "$base9" | jq -r .branch | tr '\n' ' ' | sed 's/ $//')"
done
# On a Mac TRUNK and trunk are one branch; on Linux TRUNK is a second one, so trunk is listed.
git -C "$BASE9" update-ref refs/heads/TRUNK trunk
other_case=$(git -C "$BASE9" for-each-ref --format='%(refname:short)' refs/heads/ | grep -x trunk)
[[ $(git -C "$BASE9" for-each-ref --format='%(refname:short)' refs/heads/ | grep -icx trunk) -gt 1 ]] || other_case=""
run_test "base_is_not_a_candidate_in_other_case" "$other_case" \
    "$(cd "$BASE9" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 bash -c 'source "$1"; branch_cleanup_dry_run TRUNK' _ "$GIT_UTILS" | jq -r 'select(.branch | ascii_downcase == "trunk") | .branch')"

[[ -z "$other_case" ]] || git -C "$BASE9" update-ref -d refs/heads/TRUNK

# A different branch whose name differs from the base only in case is listed, not hidden.
# Only a case-sensitive ref store can hold both, so this needs reftable on a Mac.
CASE9="${RUN_TMP}/case9"
if git init -q -b dev --ref-format=reftable "$CASE9" 2>/dev/null || git init -q -b dev "$CASE9"; then
    c9() { git -C "$CASE9" -c user.name=t -c user.email=t@example.com "$@"; }
    c9 commit -q --allow-empty -m x
    other9=$(c9 commit-tree -p dev -m unique "$(c9 rev-parse 'dev^{tree}')")
    c9 update-ref refs/heads/Dev "$other9"
    if [[ "$(c9 rev-parse refs/heads/dev)" != "$other9" ]]; then
        run_test "case_variant_of_base_is_listed" "Dev" \
            "$(cd "$CASE9" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 bash -c 'source "$1"; branch_cleanup_dry_run dev' _ "$GIT_UTILS" | jq -r .branch)"
    fi
fi

# A remote name may contain a slash.
git -C "$BASE9" remote add team/up "$RUN_TMP/none"
git -C "$BASE9" update-ref refs/remotes/team/up/trunk trunk
git -C "$BASE9" branch up/trunk trunk
run_test "base_on_a_remote_with_a_slash" "feature/landed up/trunk" \
    "$(cd "$BASE9" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 bash -c 'source "$1"; branch_cleanup_dry_run team/up/trunk' _ "$GIT_UTILS" | jq -r .branch | tr '\n' ' ' | sed 's/ $//')"

TAB9="${RUN_TMP}/tab"$'\t'"9"; mkdir -p "$TAB9"
git -C "$TAB9" init -q -b dev
git -C "$TAB9" -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m x
git -C "$TAB9" worktree add -q "${TAB9} tree" -b feature/tab
run_test "worktree_path_with_a_tab" "feature/tab unlocked" \
    "$(cd "$TAB9" && bash -c 'source "$1"; worktree_clean_dry_run dev' _ "$GIT_UTILS" | jq -r '"\(.branch) \(.lock_status)"')"

# Worktree paths with spaces are whole, and a detached worktree is not a branch.
SPACE9="${RUN_TMP}/main 9"; mkdir -p "$SPACE9"
git -C "$SPACE9" init -q -b dev
git -C "$SPACE9" -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m x
git -C "$SPACE9" worktree add -q "${RUN_TMP}/main 9 tree" -b feature/space
git -C "$SPACE9" worktree add -q --detach "${RUN_TMP}/detached9"
run_test "worktree_paths_with_spaces_are_whole" "feature/space main 9 tree" \
    "$(cd "$SPACE9" && bash -c 'source "$1"; worktree_clean_dry_run dev' _ "$GIT_UTILS" | jq -r '"\(.branch) \(.path | sub(".*/"; ""))"')"

# In zsh, errexit stays on inside $(...): a "no" from git must not end the scan early.
if command -v zsh >/dev/null 2>&1; then
    git -C "$BASE9" branch feature/a-unmerged "$(git -C "$BASE9" -c user.name=t -c user.email=t@example.com commit-tree -p trunk -m u "$(git -C "$BASE9" rev-parse 'trunk^{tree}')")"
    for base9 in trunk origin/trunk team/up/trunk; do
        run_test "zsh_errexit_lists_every_branch_${base9}" "feature/a-unmerged feature/landed up/trunk" \
            "$(cd "$BASE9" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_FAIL=1 zsh -fec 'source "$1"; branch_cleanup_dry_run "$2"' _ "$GIT_UTILS" "$base9" | jq -r .branch | tr '\n' ' ' | sed 's/ $//')"
    done
fi

# The library is sourced into the user's shell, and on a Mac that is zsh.
SHELLS9="bash"
if command -v zsh >/dev/null 2>&1; then SHELLS9="bash zsh"; else echo "  (zsh not installed: zsh checks skipped)"; fi
hint9() { # <shell> <branch> [ENV=VAL]
    local sh="$1" br="$2"; shift 2
    env -u CRAFT_TRIAGE_TOOL_PREFIXES "$@" "$sh" -c 'source "$1"; _owner_hint "$2"' _ "$GIT_UTILS" "$br" 2>&1
}
for sh in $SHELLS9; do
    run_test "owner_default_first_prefix_${sh}"  "tool" "$(hint9 "$sh" codex/y)"
    run_test "owner_default_second_prefix_${sh}" "tool" "$(hint9 "$sh" dependabot/z)"
    run_test "owner_default_other_name_${sh}"    "none" "$(hint9 "$sh" feature/a)"
    run_test "owner_empty_list_disables_${sh}"   "none" "$(hint9 "$sh" codex/y CRAFT_TRIAGE_TOOL_PREFIXES=)"
    run_test "owner_single_prefix_${sh}"         "tool" "$(hint9 "$sh" bot/a CRAFT_TRIAGE_TOOL_PREFIXES=bot/)"
    run_test "owner_extra_spaces_match_${sh}"    "tool" "$(hint9 "$sh" bot/a 'CRAFT_TRIAGE_TOOL_PREFIXES=  ci/  bot/ ')"
    run_test "owner_extra_spaces_no_match_${sh}" "none" "$(hint9 "$sh" feature/a 'CRAFT_TRIAGE_TOOL_PREFIXES=  ci/  bot/ ')"
done

if [[ "$SHELLS9" == *zsh* ]]; then
    # Two merged PRs for one tip: the first merge commit is not in dev, the second is, so the
    # list of merge commits has to be walked past its first entry.
    TIP9=$(git -C "$REPO9" rev-parse feature/idle)
    NOT_IN_DEV9=$(git -C "$REPO9" rev-parse feature/upper)
    PR_SHIM9=$(make_tmpdir)
    cat > "$PR_SHIM9/gh" <<SHIM
#!/bin/bash
echo '[{"number":1,"state":"MERGED","headRefOid":"$TIP9","mergeCommit":{"oid":"$NOT_IN_DEV9"},"isCrossRepository":false},{"number":2,"state":"MERGED","headRefOid":"$TIP9","mergeCommit":{"oid":"$TIP9"},"isCrossRepository":false}]'
SHIM
    chmod +x "$PR_SHIM9/gh"
    run9() { (cd "$REPO9" && env PATH="${PR_SHIM9}:${PATH}" "$1" -c 'source "$1"; "$2" dev' _ "$GIT_UTILS" "$2" 2>&1); }
    BASH9=$(run9 bash branch_cleanup_dry_run)
    run_test "zsh_parity_fixture_walks_the_merge_commits" "yes" \
        "$(echo "$BASH9" | jq -r 'select(.branch == "feature/idle") | .pr_merge_in_base')"
    run_test "zsh_branch_output_equals_bash"   "$BASH9" "$(run9 zsh branch_cleanup_dry_run)"
    git -C "$REPO9" worktree add -q "${RUN_TMP}/wt9-a" feature/idle
    git -C "$REPO9" worktree add -q "${RUN_TMP}/wt9-b" tool-x
    WBASH9=$(run9 bash worktree_clean_dry_run)
    assert_ge2=$(echo "$WBASH9" | jq -s 'length >= 2' 2>/dev/null)
    run_test "zsh_parity_fixture_has_two_worktrees" "true" "$assert_ge2"
    run_test "zsh_worktree_output_equals_bash" "$WBASH9" "$(run9 zsh worktree_clean_dry_run)"
fi

# ============================================================================
# Group 10: 4.9.0 release review — names that git reads as something else, and a cut PR list
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 10: base and branch names, PR limit (4.9.0 release review) ---${T_NC}"

EMPTY_PRS10=$(make_tmpdir)/none.json; echo '[]' > "$EMPTY_PRS10"
scan10() { # <shell> <repo> <function> <base> -> its JSON lines; no PR exists
    (cd "$2" && env PATH="${SHIM_DIR}:${PATH}" GH_SHIM_JSON="$EMPTY_PRS10" "$1" -c \
        'source "$1"; "$2" "$3"' _ "$GIT_UTILS" "$3" "$4")
}
names10() { jq -r .branch | tr '\n' ' ' | sed 's/ $//'; }
field10() { jq -r --arg b "$1" --arg f "$2" 'select(.branch == $b) | .[$f]'; }

# dev is one commit behind origin/dev, and neither is checked out.
BASE10=$(make_repo)
git -C "$BASE10" checkout -q dev
git -C "$BASE10" branch feature/landed10
git -C "$BASE10" checkout -q -b feature/now10
add_commit "$BASE10" "ahead on the remote" "ahead10.txt"
git -C "$BASE10" update-ref refs/remotes/origin/dev HEAD
AHEAD10=$(git -C "$BASE10" rev-parse HEAD)

# A tag has the name of the base, and points at a commit the base does not have.
TAG10=$(make_repo)
git -C "$TAG10" checkout -q dev
git -C "$TAG10" branch feature/landed10
git -C "$TAG10" checkout -q -b feature/now10
add_commit "$TAG10" "unmerged" "unmerged10.txt"
git -C "$TAG10" branch feature/unmerged10
git -C "$TAG10" tag dev
git -C "$TAG10" branch v1 dev~0 2>/dev/null
git -C "$TAG10" tag v1 refs/heads/main

# A branch named like the object id of a commit that is in dev; its own work is not merged.
HEX10=$(make_repo)
git -C "$HEX10" checkout -q dev
HEXNAME10=$(git -C "$HEX10" rev-parse HEAD)
git -C "$HEX10" checkout -q -b tmp10
add_commit "$HEX10" "only copy" "only10.txt"
ONLY10=$(git -C "$HEX10" rev-parse HEAD)
git -C "$HEX10" update-ref "refs/heads/${HEXNAME10}" "$ONLY10"
git -C "$HEX10" checkout -q --detach
WT10_HEX="${RUN_TMP}/wt10-hex"
git -C "$HEX10" worktree add -q --detach "$WT10_HEX" "$ONLY10"
git -C "$WT10_HEX" symbolic-ref HEAD "refs/heads/${HEXNAME10}"

# Branches called heads/dev and refs/heads/dev, and a tag called origin/dev: each holds a
# commit that dev lacks (the tag: dev itself), and none of them is the base that is asked for.
ODD10=$(make_repo)
git -C "$ODD10" checkout -q dev
git -C "$ODD10" branch feature/landed10
git -C "$ODD10" update-ref refs/remotes/origin/dev HEAD
git -C "$ODD10" checkout -q -b feature/now10
add_commit "$ODD10" "unmerged" "unmerged10.txt"
git -C "$ODD10" branch feature/unmerged10
git -C "$ODD10" update-ref refs/heads/heads/dev HEAD
git -C "$ODD10" update-ref refs/heads/refs/heads/dev HEAD
git -C "$ODD10" update-ref refs/tags/origin/dev refs/heads/dev

git -C "$TAG10" worktree add -q "${RUN_TMP}/tag10 tree" feature/unmerged10
for sh in $SHELLS9; do
    # A base that is a commit and not a branch: which branch must be left out is unknown.
    for base10 in 'dev~0' 'origin/dev~0' "$AHEAD10"; do
        label10="${base10//[^a-z0-9]/_}"; [[ "$base10" == "$AHEAD10" ]] && label10="object_id"
        rc10=0; out10=$(scan10 "$sh" "$BASE10" branch_cleanup_dry_run "$base10" 2>/dev/null) || rc10=$?
        run_test "base_not_a_branch_lists_nothing_${label10}_${sh}" "" "$(echo "$out10" | names10)"
        run_test "base_not_a_branch_fails_${label10}_${sh}" "1" "$rc10"
        run_test "base_not_a_branch_says_why_${label10}_${sh}" "1" \
            "$(scan10 "$sh" "$BASE10" branch_cleanup_dry_run "$base10" 2>&1 >/dev/null | grep -c 'is not a branch' | tr -d ' ')"
    done
    run_test "control_remote_base_lists_only_the_landed_branch_${sh}" "feature/landed10" \
        "$(scan10 "$sh" "$BASE10" branch_cleanup_dry_run origin/dev | names10)"
    # A base that does not exist at all keeps its old answer: listed, and nothing is known.
    run_test "missing_base_reads_unknown_${sh}" "unknown unknown unknown" \
        "$(scan10 "$sh" "$BASE10" branch_cleanup_dry_run no-such-base \
            | jq -r 'select(.branch == "feature/landed10") | "\(.merge_evidence) \(.ancestor_result) \(.scoped_diff_result)"')"

    # A range is no base either, also when one side of it is a branch.
    for base10 in 'dev~1..dev' 'dev..dev' 'feature/landed10..dev' 'dev^!'; do
        rc10=0; out10=$(scan10 "$sh" "$BASE10" branch_cleanup_dry_run "$base10" 2>/dev/null) || rc10=$?
        run_test "range_as_base_is_refused_${base10//[^a-z0-9]/_}_${sh}" "1:" "${rc10}:${out10}"
    done
    # Names that git reads as dev or origin/dev, next to refs that only look like them.
    for base10 in dev heads/dev refs/heads/dev origin/dev refs/remotes/origin/dev; do
        ODDOUT10=$(scan10 "$sh" "$ODD10" branch_cleanup_dry_run "$base10" 2>/dev/null)
        run_test "odd_refs_do_not_replace_the_base_${base10//[^a-z0-9]/_}_${sh}" "ancestor not-ancestor" \
            "$(echo "$ODDOUT10" | field10 feature/landed10 ancestor_result) $(echo "$ODDOUT10" | field10 feature/unmerged10 ancestor_result)"
        run_test "odd_refs_keep_the_base_out_${base10//[^a-z0-9]/_}_${sh}" "" "$(echo "$ODDOUT10" | field10 dev branch)"
    done

    TAGOUT10=$(scan10 "$sh" "$TAG10" branch_cleanup_dry_run dev 2>/dev/null)
    run_test "tag_named_as_base_does_not_replace_it_${sh}" "not-ancestor not-merged has-diff" \
        "$(echo "$TAGOUT10" | jq -r 'select(.branch == "feature/unmerged10") | "\(.ancestor_result) \(.merge_evidence) \(.scoped_diff_result)"')"
    run_test "tag_named_as_base_keeps_base_out_${sh}" "0" "$(echo "$TAGOUT10" | jq -r .branch | grep -cE '^(heads/)?dev$' | tr -d ' ')"
    run_test "branch_with_the_name_of_a_tag_is_read_${sh}" "$(git -C "$TAG10" rev-parse refs/heads/v1) not-ancestor" \
        "$(echo "$TAGOUT10" | jq -r 'select(.branch == "v1") | "\(.tip) \(.ancestor_result)"')"

    run_test "worktree_tag_named_as_base_does_not_replace_it_${sh}" "not-merged" \
        "$(scan10 "$sh" "$TAG10" worktree_clean_dry_run dev 2>/dev/null | field10 feature/unmerged10 is_merged_evidence)"

    HEXOUT10=$(scan10 "$sh" "$HEX10" branch_cleanup_dry_run dev 2>/dev/null)
    run_test "branch_named_as_object_id_is_judged_by_its_tip_${sh}" "$ONLY10 not-ancestor not-merged has-diff" \
        "$(echo "$HEXOUT10" | jq -r --arg b "$HEXNAME10" 'select(.branch == $b) | "\(.tip) \(.ancestor_result) \(.merge_evidence) \(.scoped_diff_result)"')"
    run_test "worktree_branch_named_as_object_id_${sh}" "not-merged" \
        "$(scan10 "$sh" "$HEX10" worktree_clean_dry_run dev 2>/dev/null | field10 "$HEXNAME10" is_merged_evidence)"
done

# A merged branch that a worktree has checked out reads "merged", not "squash-merged".
git -C "$BASE10" worktree add -q "${RUN_TMP}/wt10-landed" feature/landed10
run_test "merged_branch_in_a_worktree_reads_merged" "merged merged" \
    "$(scan10 bash "$BASE10" branch_cleanup_dry_run dev | field10 feature/landed10 merge_evidence) $(scan10 bash "$BASE10" worktree_clean_dry_run dev | field10 feature/landed10 is_merged_evidence)"

# At the limit the list may be cut, but an open PR that is in it is still an open PR.
prs10() { # <isCrossRepository of the open one>
    { pr_entry 1 OPEN "$TIP5" null "$1"; for i in $(seq 2 100); do pr_entry "$i" CLOSED "$OTHER5" null false; done; } | pr_file
}
run_test "pr_limit_keeps_a_visible_open_pr"  "yes|unknown|unknown"     "$(pr_ev "$(prs10 false)")"
run_test "pr_limit_ignores_an_open_fork_pr"  "unknown|unknown|unknown" "$(pr_ev "$(prs10 true)")"

# Group 11: 4.9.0 release review — long-lived branches, and content compared as trees
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 11: long-lived branches, diff settings (4.9.0 release review) ---${T_NC}"

# dev, develop and draft are fully merged into main: the state right after a release.
LONG11=$(make_repo)
git -C "$LONG11" checkout -q dev
add_commit "$LONG11" "released" "released11.txt"
git -C "$LONG11" checkout -q main
git -C "$LONG11" merge -q --no-ff -m "Release" dev
for b in develop draft devel feature/landed11; do git -C "$LONG11" branch "$b" dev; done

# feature/reverted11: two commits, squash-merged into dev, then reverted there. The work is
# on this branch only. Each repo has one setting that makes `git diff` print nothing.
make_reverted11() { # -> repo path
    local r; r=$(make_repo)
    git -C "$r" checkout -q -b feature/reverted11 dev
    add_commit "$r" "part 1" "one11.lock"
    add_commit "$r" "part 2" "two11.lock"
    git -C "$r" checkout -q dev
    git -C "$r" merge -q --squash feature/reverted11 >/dev/null
    git -C "$r" commit -q -m "feat: squashed"
    git -C "$r" revert --no-edit HEAD >/dev/null
    echo "$r"
}
EXT11=$(make_reverted11); git -C "$EXT11" config diff.external true
REL11=$(make_reverted11); git -C "$REL11" config diff.relative true; mkdir -p "$REL11/sub"
ATTR11=$(make_reverted11); git -C "$ATTR11" config diff.nodiff.command true
echo '*.lock diff=nodiff' > "$ATTR11/.git/info/attributes"

for sh in $SHELLS9; do
    run_test "long_lived_branches_are_never_listed_${sh}" "devel feature/landed11" \
        "$(scan10 "$sh" "$LONG11" branch_cleanup_dry_run main | names10)"
    for case11 in "external:$EXT11" "relative:$REL11/sub" "attribute:$ATTR11"; do
        dir11="${case11#*:}"
        run_test "control_git_diff_prints_nothing_${case11%%:*}_${sh}" "" \
            "$(cd "$dir11" && git diff dev..feature/reverted11 2>/dev/null)"
        run_test "diff_settings_do_not_hide_reverted_work_${case11%%:*}_${sh}" "not-merged has-diff" \
            "$(scan10 "$sh" "$dir11" branch_cleanup_dry_run dev \
                | jq -r 'select(.branch == "feature/reverted11") | "\(.merge_evidence) \(.scoped_diff_result)"')"
    done
    # A squash that is still in the base reads as before, also with such a setting.
    git -C "$EXT11" branch -f still11 dev~1
    run_test "control_squash_still_in_base_is_found_${sh}" "squash-merged clean" \
        "$(scan10 "$sh" "$EXT11" branch_cleanup_dry_run still11 \
            | jq -r 'select(.branch == "feature/reverted11") | "\(.merge_evidence) \(.scoped_diff_result)"')"
done

# ============================================================================
# Summary
# ============================================================================

echo ""
echo -e "${T_BOLD}===============================${T_NC}"
echo -e "${T_BOLD}  git-dryrun Test Summary${T_NC}"
echo -e "${T_BOLD}===============================${T_NC}"
echo ""
echo -e "  Total:  ${T_BOLD}$TOTAL${T_NC}"
echo -e "  Passed: ${T_GREEN}$PASS${T_NC}"
echo -e "  Failed: ${T_RED}$FAIL${T_NC}"
echo ""

if [[ $FAIL -gt 0 ]]; then
    echo -e "${T_RED}Failed tests:${T_NC}"
    for name in "${FAILED_NAMES[@]}"; do
        echo -e "  ${T_RED}-${T_NC} $name"
    done
    echo -e "${T_RED}RESULT: FAIL${T_NC}"
    exit 1
else
    echo -e "${T_GREEN}RESULT: ALL TESTS PASSED${T_NC}"
    exit 0
fi
