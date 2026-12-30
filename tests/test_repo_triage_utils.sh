#!/usr/bin/env bash
# Test suite for lib/repo-triage-utils.sh — merge_candidates() / bucket_candidates()
# Phase 3.1 / 4.1 of ORCHESTRATE-repo-triage.md.
# Run from project root: bash tests/test_repo_triage_utils.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB_FILE="${SCRIPT_DIR}/../lib/repo-triage-utils.sh"

T_RED='\033[0;31m'
T_GREEN='\033[0;32m'
T_BLUE='\033[0;34m'
T_BOLD='\033[1m'
T_NC='\033[0m'

TOTAL=0; PASS=0; FAIL=0
declare -a FAILED_NAMES=()
declare -a CLEANUP_FILES=()

cleanup() {
    for f in "${CLEANUP_FILES[@]}"; do
        [[ -f "$f" ]] && rm -f "$f"
    done
}
trap cleanup EXIT

make_tmpfile() {
    local f
    f=$(mktemp "${TMPDIR:-/tmp}/repo-triage-test.XXXXXX")
    CLEANUP_FILES+=("$f")
    echo "$f"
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

if [[ ! -f "$LIB_FILE" ]]; then
    echo -e "${T_RED}ERROR${T_NC}: $LIB_FILE not found"
    exit 1
fi

# shellcheck source=../lib/repo-triage-utils.sh
source "$LIB_FILE"

if ! command -v jq >/dev/null 2>&1; then
    echo -e "${T_RED}ERROR${T_NC}: jq is required for this test suite"
    exit 1
fi

# ============================================================================
# Group 1: merge_candidates — coupled branch+worktree pair
# ============================================================================

echo -e "${T_BLUE}--- Group 1: merge_candidates (coupled pair) ---${T_NC}"

BF=$(make_tmpfile)
WF=$(make_tmpfile)
cat > "$BF" <<'EOF'
{"branch":"feature/a","merge_evidence":"squash-merged","ancestor_result":"ancestor","pr_state":"merged","scoped_diff_result":"clean"}
EOF
cat > "$WF" <<'EOF'
{"path":"/wt/a","branch":"feature/a","is_merged_evidence":"squash-merged","lock_status":"unlocked"}
EOF

OUT=$(merge_candidates "$BF" "$WF")
LINE_COUNT=$(echo "$OUT" | wc -l | tr -d ' ')
run_test "coupled_pair_emits_one_item" "1" "$LINE_COUNT"

TYPE=$(echo "$OUT" | jq -r '.type')
run_test "coupled_pair_type" "branch+worktree" "$TYPE"

PATH_FIELD=$(echo "$OUT" | jq -r '.path')
run_test "coupled_pair_carries_worktree_path" "/wt/a" "$PATH_FIELD"

# ============================================================================
# Group 2: merge_candidates — no coupling (branch-only, worktree-only)
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 2: merge_candidates (no coupling) ---${T_NC}"

BF2=$(make_tmpfile)
WF2=$(make_tmpfile)
cat > "$BF2" <<'EOF'
{"branch":"feature/b","merge_evidence":"not-merged","ancestor_result":"not-ancestor","pr_state":"unknown","scoped_diff_result":"has-diff"}
EOF
cat > "$WF2" <<'EOF'
{"path":"/wt/c","branch":"feature/c","is_merged_evidence":"merged","lock_status":"unlocked"}
EOF

OUT2=$(merge_candidates "$BF2" "$WF2")
BRANCH_ONLY=$(echo "$OUT2" | jq -c 'select(.type == "branch")')
WT_ONLY=$(echo "$OUT2" | jq -c 'select(.type == "worktree")')

run_test "branch_only_present" "1" "$( [[ -n "$BRANCH_ONLY" ]] && echo 1 || echo 0)"
run_test "worktree_only_present" "1" "$( [[ -n "$WT_ONLY" ]] && echo 1 || echo 0)"

# ============================================================================
# Group 3: merge_candidates — dedup (no double-counting a coupled branch)
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 3: merge_candidates (dedup) ---${T_NC}"

BF3=$(make_tmpfile)
WF3=$(make_tmpfile)
cat > "$BF3" <<'EOF'
{"branch":"feature/dup","merge_evidence":"squash-merged","ancestor_result":"ancestor","pr_state":"merged","scoped_diff_result":"clean"}
EOF
cat > "$WF3" <<'EOF'
{"path":"/wt/dup","branch":"feature/dup","is_merged_evidence":"squash-merged","lock_status":"unlocked"}
EOF

OUT3=$(merge_candidates "$BF3" "$WF3")
DUP_COUNT=$(echo "$OUT3" | jq -r '.branch' | grep -c "feature/dup")
run_test "coupled_branch_appears_exactly_once" "1" "$DUP_COUNT"

# ============================================================================
# Group 4: merge_candidates — empty inputs (missing files) don't error
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 4: merge_candidates (empty inputs) ---${T_NC}"

OUT4=$(merge_candidates /nonexistent/branches.jsonl /nonexistent/worktrees.jsonl 2>&1)
run_test "missing_files_produce_no_output" "" "$OUT4"

# ============================================================================
# Group 5: bucket_candidates
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 5: bucket_candidates ---${T_NC}"

BUCKET_OUT=$(printf '%s\n' \
  '{"status":"unclear","evidence":[],"reasoning":"x"}' \
  '{"status":"valid","evidence":[],"reasoning":"y"}' \
  '{"status":"moot","evidence":[],"reasoning":"z"}' \
  | bucket_candidates)

UNCLEAR_BUCKET=$(echo "$BUCKET_OUT" | jq -c 'select(.status == "unclear") | .bucket' | tr -d '"')
run_test "unclear_is_grill_ready" "grill-ready" "$UNCLEAR_BUCKET"

# ============================================================================
# Group 6: merge_candidates preserves every collector field (GRILL decision 10)
# The join used to rebuild each object from four named fields, silently dropping
# anything the collector added later.
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 6: merge_candidates preserves new evidence fields ---${T_NC}"

NEW_FIELDS='"pr_open":"no","pr_head_match":"match","pr_merge_in_base":"yes","upstream_status":"ahead","worktree_status":"live","owner_hint":"tool","remote_copy":"yes"'
BF6=$(make_tmpfile)
WF6=$(make_tmpfile)
cat > "$BF6" <<EOF
{"branch":"feature/coupled","merge_evidence":"not-merged","ancestor_result":"not-ancestor","pr_state":"merged","scoped_diff_result":"has-diff",${NEW_FIELDS}}
{"branch":"feature/solo","merge_evidence":"not-merged","ancestor_result":"not-ancestor","pr_state":"merged","scoped_diff_result":"has-diff",${NEW_FIELDS}}
EOF
cat > "$WF6" <<'EOF'
{"path":"/wt/coupled","branch":"feature/coupled","is_merged_evidence":"not-merged","lock_status":"unlocked"}
EOF
OUT6=$(merge_candidates "$BF6" "$WF6")
for key in pr_open pr_head_match pr_merge_in_base upstream_status worktree_status owner_hint remote_copy; do
    EXPECTED=$(echo "{${NEW_FIELDS}}" | jq -r --arg k "$key" '.[$k]')
    GOT_C=$(echo "$OUT6" | jq -r --arg k "$key" 'select(.branch == "feature/coupled") | .[$k]')
    GOT_S=$(echo "$OUT6" | jq -r --arg k "$key" 'select(.branch == "feature/solo") | .[$k]')
    run_test "join_keeps_${key}_coupled" "$EXPECTED" "$GOT_C"
    run_test "join_keeps_${key}_solo"    "$EXPECTED" "$GOT_S"
done
# The worktree fields must still be merged onto the coupled item, and the type kept.
run_test "join_coupled_type_and_path" "branch+worktree|/wt/coupled" \
    "$(echo "$OUT6" | jq -r 'select(.branch == "feature/coupled") | [.type, .path] | join("|")')"
run_test "join_solo_type" "branch" "$(echo "$OUT6" | jq -r 'select(.branch == "feature/solo") | .type')"

VALID_BUCKET=$(echo "$BUCKET_OUT" | jq -c 'select(.status == "valid") | .bucket' | tr -d '"')
run_test "valid_is_plan_ready" "plan-ready" "$VALID_BUCKET"

MOOT_BUCKET=$(echo "$BUCKET_OUT" | jq -c 'select(.status == "moot") | .bucket' | tr -d '"')
run_test "moot_falls_back_to_defer" "defer" "$MOOT_BUCKET"

# ============================================================================
# Group 7: verdict_candidates — GRILL decisions 1, 6, 7, 8, 13, 14, 15
# Pure jq over the evidence fields; no git, no network. Base fixture is an
# unmerged, pushed, non-tool branch (verdict KEEP); each case overrides fields.
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 7: verdict_candidates ---${T_NC}"

TIP_FIXTURE=1111111111111111111111111111111111111111
BASE_EV='{"type":"branch","branch":"feature/t","merge_evidence":"not-merged","ancestor_result":"not-ancestor","pr_state":"unknown","pr_open":"no","pr_head_match":"none","pr_merge_in_base":"na","upstream_status":"present","remote_copy":"yes","worktree_status":"none","owner_hint":"none","scoped_diff_result":"has-diff","tip":"1111111111111111111111111111111111111111"}'

verdict_of() { # <jq filter producing the object under test> -> "VERDICT"
    echo "$BASE_EV" | jq -c "$1" | verdict_candidates | jq -r '.verdict'
}
v() { verdict_of ". + $1"; }   # v '{"k":"v"}' -> verdict with those overrides

# --- one happy path per verdict ---
run_test "base_unmerged_pushed_is_keep"        "KEEP"               "$(verdict_of '.')"
run_test "ancestor_is_delete_safe"             "DELETE-SAFE"        "$(v '{"ancestor_result":"ancestor","merge_evidence":"merged"}')"
run_test "no_upstream_unmerged_is_backup"      "BACKUP-THEN-DECIDE" "$(v '{"upstream_status":"none","remote_copy":"no"}')"
run_test "live_worktree_is_keep"               "KEEP"               "$(v '{"worktree_status":"live"}')"

# Merged PR whose head equals the tip, merge commit in base, content proven.
PR_OK='{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged","upstream_status":"none"}'
run_test "merged_pr_with_content_proof_delete_safe" "DELETE-SAFE"   "$(v "$PR_OK")"

# --- decision 7: a reverted PR (PR evidence but content not in base) is never DELETE-SAFE ---
REVERTED='{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"not-merged","upstream_status":"none","remote_copy":"no"}'
run_test "reverted_pr_no_remote_is_backup"     "BACKUP-THEN-DECIDE" "$(v "$REVERTED")"
run_test "reverted_pr_ahead_is_backup"         "BACKUP-THEN-DECIDE" "$(v '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"not-merged","upstream_status":"ahead","remote_copy":"no"}')"
# ... unless a durable remote ref holds the tip (decision 7's second proof).
# ... a remote-tracking ref is cached state: it can outlive a deleted remote branch, so it never
# authorizes a delete. The branch is kept and the user decides.
run_test "reverted_pr_remote_tracking_ref_is_keep_not_delete" "KEEP"    "$(v '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"not-merged","upstream_status":"none","remote_copy":"yes"}')"
run_test "reverted_pr_remote_ref_evidence_never_offers_delete" "0" \
    "$(echo "$BASE_EV" | jq -c '. + {"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"not-merged","upstream_status":"none","remote_copy":"yes"}' | verdict_candidates | verdict_command_blocks | grep -c 'update-ref')"
# PR merged into a non-base branch: the merge commit is not in base.
run_test "pr_merged_elsewhere_not_delete_safe" "BACKUP-THEN-DECIDE" "$(v '{"pr_head_match":"match","pr_merge_in_base":"no","merge_evidence":"squash-merged","upstream_status":"none","remote_copy":"no"}')"
run_test "pr_head_mismatch_not_delete_safe"    "BACKUP-THEN-DECIDE" "$(v '{"pr_head_match":"mismatch","merge_evidence":"squash-merged","upstream_status":"none","remote_copy":"no"}')"
# Planted control: a branch one commit off base has no PR and is not an ancestor.
run_test "one_commit_off_branch_not_delete_safe" "BACKUP-THEN-DECIDE" "$(v '{"upstream_status":"none","remote_copy":"no","merge_evidence":"not-merged","pr_head_match":"none"}')"
# Squash evidence alone (no PR) is not enough under decision 2.
run_test "squash_evidence_without_pr_not_delete_safe" "BACKUP-THEN-DECIDE" "$(v '{"merge_evidence":"squash-merged","upstream_status":"none","remote_copy":"no"}')"

# --- precedence pairs (decision 14: UNKNOWN > KEEP > DELETE-SAFE > BACKUP > KEEP) ---
ANC='"ancestor_result":"ancestor","merge_evidence":"merged"'
# Override objects are built in plain assignments: macOS bash 3.2 brace-expands
# "{${VAR},\"k\":\"v\"}" when it appears inside $(...), mangling the jq filter.
OV_LIVE="{${ANC},\"worktree_status\":\"live\"}"
OV_OPEN="{${ANC},\"pr_open\":\"yes\"}"
OV_NOUP="{${ANC},\"upstream_status\":\"none\"}"
OV_WUNK="{${ANC},\"worktree_status\":\"unknown\"}"
run_test "live_worktree_beats_delete_safe"     "KEEP"               "$(v "$OV_LIVE")"
run_test "open_pr_beats_delete_safe"           "KEEP"               "$(v "$OV_OPEN")"
run_test "delete_safe_beats_backup"            "DELETE-SAFE"        "$(v "$OV_NOUP")"
run_test "backup_beats_tool_keep"              "BACKUP-THEN-DECIDE" "$(v '{"upstream_status":"none","remote_copy":"no","owner_hint":"tool"}')"
# decision 17: a positive protective fact (live worktree) wins over an unrelated unknown,
# and an unknown that the delete decision depends on (worktree_status) beats DELETE-SAFE.
run_test "live_worktree_beats_unrelated_unknown" "KEEP"             "$(v '{"worktree_status":"live","pr_open":"unknown"}')"
run_test "unknown_beats_delete_safe"           "UNKNOWN"            "$(v "$OV_WUNK")"
run_test "open_pr_beats_backup"                "KEEP"               "$(v '{"pr_open":"yes","upstream_status":"none","remote_copy":"no"}')"

# --- finding 2: a delete is bound to the tip that was inspected ---
run_test "delete_safe_without_tip_is_unknown"      "UNKNOWN" "$(verdict_of ". + {${ANC}} | del(.tip)")"
OV_TIPUNK="{${ANC},\"tip\":\"unknown\"}"   # plain assignments: bash 3.2 brace-expands these inside $(...)
OV_TIPSHORT="{${ANC},\"tip\":\"abc\"}"
run_test "delete_safe_with_unknown_tip_is_unknown" "UNKNOWN" "$(v "$OV_TIPUNK")"
run_test "delete_safe_with_short_tip_is_unknown"   "UNKNOWN" "$(v "$OV_TIPSHORT")"
run_test "no_tip_evidence_says_so"                 "1" \
    "$(echo "$BASE_EV" | jq -c ". + {${ANC}} | del(.tip)" | verdict_candidates | jq -r '.evidence' | grep -c 'no tip recorded')"
# A missing tip must not change verdicts that never offer a delete.
run_test "keep_without_tip_stays_keep"             "KEEP"               "$(verdict_of 'del(.tip)')"
run_test "backup_without_tip_stays_backup"         "BACKUP-THEN-DECIDE" "$(verdict_of 'del(.tip) | . + {"upstream_status":"none","remote_copy":"no"}')"

# --- the two KEEP flavors are told apart by evidence ---
run_test "tool_keep_evidence" "tool-owned" \
    "$(echo "$BASE_EV" | jq -c '. + {"owner_hint":"tool"}' | verdict_candidates | jq -r '.evidence | if test("tool-owned") then "tool-owned" else . end')"
run_test "pushed_keep_evidence" "unmerged, pushed" \
    "$(echo "$BASE_EV" | verdict_candidates | jq -r '.evidence')"

# remote_copy (decision 16): a remote-tracking ref holds the tip although no upstream
# is configured (the gh-pages case found by the live run) => not a backup candidate.
run_test "remote_copy_without_upstream_is_keep" "KEEP" "$(v '{"upstream_status":"none","remote_copy":"yes"}')"
run_test "remote_copy_keep_evidence_says_last_fetch" "1" \
    "$(echo "$BASE_EV" | jq -c '. + {"upstream_status":"none","remote_copy":"yes"}' | verdict_candidates | jq -r '.evidence' | grep -c 'as of last fetch')"
run_test "ahead_but_remote_copy_elsewhere_is_keep" "KEEP" "$(v '{"upstream_status":"ahead","remote_copy":"yes"}')"

# --- decision 8: unknown, absent, empty and off-enum evidence => UNKNOWN, never a delete ---
for key in merge_evidence ancestor_result pr_open pr_head_match pr_merge_in_base upstream_status worktree_status owner_hint remote_copy; do
    run_test "absent_${key}_is_unknown"   "UNKNOWN" "$(verdict_of "del(.$key)")"
    run_test "empty_${key}_is_unknown"    "UNKNOWN" "$(verdict_of ". + {\"$key\":\"\"}")"
    run_test "offenum_${key}_is_unknown"  "UNKNOWN" "$(verdict_of ". + {\"$key\":\"bogus\"}")"
done
# --- decision 17: UNKNOWN only when an unknown field affects the decision ---
GH_DOWN='"pr_open":"unknown","pr_head_match":"unknown","pr_merge_in_base":"unknown"'
OFF_ANC="{${ANC},${GH_DOWN}}"
OFF_UNPUSHED="{${GH_DOWN},\"upstream_status\":\"none\",\"remote_copy\":\"no\"}"
OFF_PUSHED="{${GH_DOWN}}"
OFF_LIVE="{${GH_DOWN},\"worktree_status\":\"live\"}"
run_test "gh_down_ancestor_branch_still_delete_safe"   "DELETE-SAFE"        "$(v "$OFF_ANC")"
run_test "gh_down_ancestor_evidence_notes_pr_check"    "1" \
    "$(echo "$BASE_EV" | jq -c ". + $OFF_ANC" | verdict_candidates | jq -r '.evidence' | grep -c 'open-PR check unavailable')"
run_test "gh_down_unpushed_unmerged_is_backup"         "BACKUP-THEN-DECIDE" "$(v "$OFF_UNPUSHED")"
# With the content unproven (not-merged) no PR fact can make this deletable, so the failed PR lookups
# no longer matter and the pushed branch is simply kept (a remote ref used to leave the outcome open).
run_test "gh_down_pushed_unmerged_is_keep"             "KEEP"               "$(v "$OFF_PUSHED")"
OFF_PUSHED_SQ="{${GH_DOWN},\"merge_evidence\":\"squash-merged\"}"
run_test "gh_down_pushed_squash_evidence_stays_unknown" "UNKNOWN"           "$(v "$OFF_PUSHED_SQ")"
run_test "gh_down_live_worktree_is_keep"               "KEEP"               "$(v "$OFF_LIVE")"
# Fields the delete/backup decision depends on still force UNKNOWN.
run_test "ancestor_unknown_is_unknown"                 "UNKNOWN"            "$(v '{"ancestor_result":"unknown"}')"
run_test "upstream_unknown_unlanded_is_unknown"        "UNKNOWN"            "$(v '{"upstream_status":"unknown","remote_copy":"no"}')"
run_test "remote_copy_unknown_unpushed_is_unknown"     "UNKNOWN"            "$(v '{"upstream_status":"none","remote_copy":"unknown"}')"
run_test "pr_path_unknown_merge_in_base_is_unknown"    "UNKNOWN"            "$(v '{"pr_head_match":"match","pr_merge_in_base":"unknown","merge_evidence":"squash-merged"}')"
# Content not proven: the unknown merge-in-base cannot change the outcome, so it does not force UNKNOWN.
run_test "pr_unknown_merge_in_base_without_content_proof_is_keep" "KEEP"    "$(v '{"pr_head_match":"match","pr_merge_in_base":"unknown"}')"
run_test "pr_path_unknown_pr_open_is_unknown"          "UNKNOWN" \
    "$(v '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged","pr_open":"unknown"}')"
# Fields that do not affect the outcome must not force UNKNOWN.
run_test "owner_hint_unknown_is_keep"                  "KEEP"               "$(v '{"owner_hint":"unknown"}')"
run_test "unrelated_pr_fields_unknown_is_keep"         "KEEP"               "$(v '{"pr_open":"unknown","merge_evidence":"unknown"}')"
run_test "unknown_evidence_lists_failed_fields" "lookup failed: ancestor_result" \
    "$(echo "$BASE_EV" | jq -c '. + {"ancestor_result":"unknown"}' | verdict_candidates | jq -r '.evidence')"
# A DELETE-SAFE-looking branch with one field missing must not be DELETE-SAFE.
run_test "ancestor_with_absent_pr_open_is_unknown" "UNKNOWN" "$(verdict_of ". + {${ANC}} | del(.pr_open)")"
# Worktree-only items carry no branch evidence.
run_test "worktree_only_item_is_unknown" "UNKNOWN" \
    "$(echo '{"type":"worktree","branch":"feature/w","path":"/wt/w","is_merged_evidence":"merged","lock_status":"unlocked"}' | verdict_candidates | jq -r '.verdict')"

# --- passthrough and shape ---
SHAPE=$(echo "$BASE_EV" | verdict_candidates | jq -c '[.branch, .type, .pr_open, (.evidence | type), (.evidence | length > 0)]')
run_test "output_keeps_input_fields_and_adds_evidence" '["feature/t","branch","no","string",true]' "$SHAPE"

# --- exhaustive safety invariants over every valid evidence combination ---
# all_combos: one JSON object per valid combination of the evidence enums (the
# cartesian product), shared by the verdict and command-block invariant tests.
all_combos() {
    jq -cn '
        def vals: {merge_evidence:["merged","squash-merged","not-merged","unknown"],
                   ancestor_result:["ancestor","not-ancestor","unknown"],
                   pr_open:["yes","no","unknown"],
                   pr_head_match:["match","mismatch","none","unknown"],
                   pr_merge_in_base:["yes","no","na","unknown"],
                   upstream_status:["none","ahead","present","unknown"],
                   worktree_status:["live","none","unknown"],
                   owner_hint:["tool","none","unknown"],
                   remote_copy:["yes","no","unknown"]};
        [vals | to_entries[] | .key as $k | .value | map({($k): .})]
        | reduce .[] as $set ([{}]; [ .[] as $acc | $set[] | $acc + . ])
        | to_entries[] | .key as $i | .value + {type:"branch", branch:("b" + ($i | tostring)), tip:"1111111111111111111111111111111111111111"}'
}
EXPECTED_COMBOS=$(( 4 * 3 * 3 * 4 * 4 * 4 * 3 * 3 * 3 ))   # product of the enum sizes in all_combos
INV=$(all_combos \
  | verdict_candidates \
  | jq -rs '
    def fields: ["merge_evidence","ancestor_result","pr_open","pr_head_match","pr_merge_in_base","upstream_status","worktree_status","owner_hint","remote_copy"];
    def any_unknown: . as $o | any(fields[]; $o[.] == "unknown");
    # Restated delete rule (decisions 7, 14, 17): the worktree is definitely free, no open PR,
    # and either the tip is an ancestor or the PR path is fully known and proven.
    def deletable: .worktree_status == "none" and .pr_open != "yes"
        and ( .ancestor_result == "ancestor"
              or ( .pr_head_match == "match" and .pr_merge_in_base == "yes" and .pr_open == "no"
                   and (.merge_evidence | IN("squash-merged","merged")) ) );
    { total: length,
      delete_safe_without_proof: [ .[] | select(.verdict == "DELETE-SAFE") | select((deletable) | not) ] | length,
      missed_delete_safe:        [ .[] | select(deletable and .verdict != "DELETE-SAFE") ] | length,
      unknown_without_reason:    [ .[] | select(.verdict == "UNKNOWN" and (any_unknown | not)) ] | length,
      live_or_open_deleted:      [ .[] | select((.worktree_status == "live" or .pr_open == "yes") and .verdict == "DELETE-SAFE") ] | length,
      bad_verdict:               [ .[] | select(.verdict | IN("DELETE-SAFE","BACKUP-THEN-DECIDE","KEEP","UNKNOWN") | not) ] | length,
      empty_evidence:            [ .[] | select((.evidence | type) != "string" or (.evidence | length) == 0) ] | length,
      backup_bad:                [ .[] | select(.verdict == "BACKUP-THEN-DECIDE"
                                      and ((.upstream_status | IN("none","ahead") | not) or .remote_copy != "no")) ] | length
    } | [.total, .delete_safe_without_proof, .missed_delete_safe, .unknown_without_reason, .live_or_open_deleted, .bad_verdict, .empty_evidence, .backup_bad] | join("|")')
run_test "invariants_total_combos_and_zero_violations" "${EXPECTED_COMBOS}|0|0|0|0|0|0|0" "$INV"

# ============================================================================
# Group 8: verdict_command_blocks — one block per verdict class (decision 6, issue
# increment 4). Report only: only DELETE-SAFE gets a delete command, only
# BACKUP-THEN-DECIDE gets a push, and nothing ever deletes a remote branch.
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 8: verdict_command_blocks ---${T_NC}"

mk_item() { # <branch> <overrides-json> -> one evidence JSON line
    echo "$BASE_EV" | jq -c --arg b "$1" --argjson ov "$2" '. + {branch: $b} + $ov'
}
ITEMS8=$( {
    mk_item "feature/a" '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
    mk_item "feature/b" '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged"}'
    mk_item "feature/c" '{"upstream_status":"none","remote_copy":"no"}'
    mk_item "feature/d" '{"upstream_status":"ahead","remote_copy":"no"}'
    mk_item "feature/e" '{"worktree_status":"live"}'
    mk_item "feature/f" '{"ancestor_result":"unknown"}'
    mk_item "feature/g" '{}'
} | verdict_candidates )
BLOCKS8=$(echo "$ITEMS8" | verdict_command_blocks)

# A delete line is a worktree check plus one `git update-ref --no-deref -d <ref> <tip>`; reduce it to the ref to compare.
CMDS8=$(echo "$BLOCKS8" | grep -E 'git (update-ref|push) ' | sed -E "s/^.*git update-ref --no-deref -d '([^']*)'.*$/delete \1/" | tr '\n' '|')
run_test "blocks_emit_exactly_the_expected_commands" \
    "delete refs/heads/feature/a|delete refs/heads/feature/b|git push -u origin 'refs/heads/feature/c:refs/heads/feature/c'|git push origin 'refs/heads/feature/d:refs/heads/feature/d'|" "$CMDS8"
for hdr in "DELETE-SAFE (2)" "BACKUP-THEN-DECIDE (2)" "KEEP (2)" "UNKNOWN (1)"; do
    run_test "blocks_header_${hdr%% *}" "1" "$(echo "$BLOCKS8" | grep -cF "$hdr" | tr -d ' ')"
done
# KEEP and UNKNOWN branches are listed with evidence but never get a command.
run_test "keep_and_unknown_get_no_command" "0" \
    "$(echo "$BLOCKS8" | grep -E 'git (update-ref|push) ' | grep -cE "feature/(e|f|g)" | tr -d ' ')"
run_test "unknown_block_says_no_command_offered" "1" \
    "$(echo "$BLOCKS8" | grep -c 'no command is offered' | tr -d ' ')"
run_test "listing_cites_evidence" "1" \
    "$(echo "$BLOCKS8" | grep 'feature/e' | grep -c 'live worktree' | tr -d ' ')"
run_test "no_remote_delete_ever" "0" "$(echo "$BLOCKS8" | grep -cE -- '--delete|push [^ ]+ :' | tr -d ' ')"
run_test "empty_input_prints_nothing" "" "$(printf '' | verdict_command_blocks)"
run_test "all_keep_input_has_no_git_lines" "0" \
    "$( { mk_item feature/x '{}'; mk_item feature/y '{"worktree_status":"live"}'; } | verdict_candidates | verdict_command_blocks | grep -cE 'git (update-ref|push) ' | tr -d ' ')"

# --- 4.9.0 release review: the whole report is pasted, not only its command lines ---
# A name may hold shell syntax. An interactive zsh reads `#` as a word and runs what follows a
# `;`, so a comment sign alone protects only bash. `zsh -c` would hide that: feed the prompt.
PASTE_DIR=$(mktemp -d "${TMPDIR:-/tmp}/rt-paste.XXXXXX"); CLEANUP_FILES+=("$PASTE_DIR/.keep")
git init -q "$PASTE_DIR"
PASTE_REPORT=$( {
    mk_item 'x;echo>ran-a;#' '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
    mk_item 'x;echo>ran-b;#' '{"upstream_status":"none","remote_copy":"no"}'
    mk_item 'x;echo>ran-c;#' '{}'
    mk_item 'x$(echo>ran-d)' '{"ancestor_result":"unknown"}'
    mk_item "x'y;echo>ran-e;#" '{}'
} | verdict_candidates | verdict_command_blocks)
paste10() { # <shell> <text> -> files that the pasted text made
    (cd "$PASTE_DIR" && printf '%s\n' "$2" | env HISTFILE=/dev/null HOME="$PASTE_DIR" $1) >/dev/null 2>&1
    (cd "$PASTE_DIR" && ls | grep '^ran-' | tr '\n' ' ')
    find "$PASTE_DIR" -maxdepth 1 -name 'ran-*' -exec rm -f {} +
}
PASTE_SHELLS=("/bin/bash --norc -i"); command -v zsh >/dev/null 2>&1 && PASTE_SHELLS+=("zsh -fi")
for sh in "${PASTE_SHELLS[@]}"; do
    run_test "control_pasted_text_is_run_${sh%% *}" "ran-a " "$(paste10 "$sh" 'x;echo>ran-a;#')"
    run_test "pasted_report_runs_no_name_${sh%% *}" "" "$(paste10 "$sh" "$PASTE_REPORT")"
done
run_test "description_lines_are_comments" "0" \
    "$(echo "$PASTE_REPORT" | grep -vE '^(#|$|\( u=|git push )' | wc -l | tr -d ' ')"
# Checked on the text as well, because a machine without zsh skips the zsh paste above.
run_test "description_lines_quote_the_name" "1" "$(echo "$PASTE_REPORT" | grep -cF "# 'x;echo>ran-c;#'    " | tr -d ' ')"
run_test "description_lines_hold_no_bare_name" "0" "$(echo "$PASTE_REPORT" | grep -cE '^# x' | tr -d ' ')"
# The fixed evidence texts too: zsh would run the words after a `;` in them.
PLAIN10=$( {
    mk_item feature/k '{"upstream_status":"none","remote_copy":"yes"}'
    mk_item feature/l '{"upstream_status":"none","remote_copy":"no","pr_head_match":"match","pr_merge_in_base":"no"}'
} | verdict_candidates | verdict_command_blocks)
run_test "control_evidence_texts_are_shown" "2" "$(echo "$PLAIN10" | grep -cE 'remote-tracking ref holds|merged PR found' | tr -d ' ')"
run_test "comment_lines_hold_no_semicolon" "0" "$(echo "$PLAIN10" | grep '^#' | grep -c ';' | tr -d ' ')"

# --- finding 2: the printed delete only runs while the branch still points at the inspected tip ---
GUARD_LINE=$(echo "$ITEMS8" | verdict_command_blocks | grep "update-ref --no-deref -d 'refs/heads/feature/a'")
run_test "delete_line_names_the_inspected_tip"   "1" "$(echo "$GUARD_LINE" | grep -cF " ${TIP_FIXTURE}")"
# The tip check and the delete are one git operation (update-ref compares under the ref lock),
# so no separate check-then-act remains for a concurrent update to slip between.
run_test "delete_line_has_no_separate_tip_check" "0" "$(echo "$GUARD_LINE" | grep -cE 'rev-parse[^)]*(refs/heads|feature)' | tr -d ' ')"
run_test "delete_line_refuses_checked_out_branch" "1" "$(echo "$GUARD_LINE" | grep -c 'git worktree list')"

# Executed against a real repository: the guard must delete at the inspected tip and refuse once the tip moved.
GUARD_REPO=$(mktemp -d "${TMPDIR:-/tmp}/rt-guard.XXXXXX"); CLEANUP_FILES+=("$GUARD_REPO/.keep")
(
    cd "$GUARD_REPO" && git init -q -b dev && git config user.email t@t && git config user.name T
    echo a > a && git add a && git commit -q -m one
    git branch feature/g
) >/dev/null 2>&1
G_TIP=$(git -C "$GUARD_REPO" rev-parse feature/g)
guard_cmd() { # <tip> -> the printed delete line for feature/g bound to that tip
    mk_item feature/g '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged"}' \
        | jq -c --arg t "$1" '. + {tip: $t}' | verdict_candidates | verdict_command_blocks | grep 'git update-ref --no-deref -d '
}
# Tip moved after the scan: the old command must not delete the new commit.
git -C "$GUARD_REPO" checkout -q feature/g
( cd "$GUARD_REPO" && echo b >> a && git commit -q -am two )
git -C "$GUARD_REPO" checkout -q dev
( cd "$GUARD_REPO" && eval "$(guard_cmd "$G_TIP")" ) >/dev/null 2>&1
run_test "guarded_delete_refuses_after_tip_moved" "1" \
    "$(git -C "$GUARD_REPO" rev-parse --verify -q refs/heads/feature/g >/dev/null && echo 1 || echo 0)"
# Positive control: at the inspected tip the same command deletes.
G_TIP2=$(git -C "$GUARD_REPO" rev-parse feature/g)
( cd "$GUARD_REPO" && eval "$(guard_cmd "$G_TIP2")" ) >/dev/null 2>&1
run_test "guarded_delete_runs_at_inspected_tip" "0" \
    "$(git -C "$GUARD_REPO" rev-parse --verify -q refs/heads/feature/g >/dev/null && echo 1 || echo 0)"

# Concurrent update between the tip check and the delete: a shim advances the branch the moment
# the delete command starts. git's own compare-and-delete must refuse, leaving the new commit.
git -C "$GUARD_REPO" branch feature/r
R_TIP=$(git -C "$GUARD_REPO" rev-parse feature/r)
REAL_GIT=$(command -v git)
SHIM_DIR=$(mktemp -d "${TMPDIR:-/tmp}/rt-shim.XXXXXX"); CLEANUP_FILES+=("$SHIM_DIR/git")
cat > "$SHIM_DIR/git" <<SHIM
#!/bin/bash
if [[ "\$1" == update-ref && "\$2" == --no-deref && "\$3" == -d ]]; then
    : > "$SHIM_DIR/fired"
    c=\$("$REAL_GIT" commit-tree -p "$R_TIP" -m raced "$R_TIP^{tree}")
    "$REAL_GIT" update-ref refs/heads/feature/r "\$c"
fi
exec "$REAL_GIT" "\$@"
SHIM
chmod +x "$SHIM_DIR/git"
RACE_LINE=$(mk_item feature/r '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged"}' \
    | jq -c --arg t "$R_TIP" '. + {tip: $t}' | verdict_candidates | verdict_command_blocks | grep 'git update-ref --no-deref -d ')
( cd "$GUARD_REPO" && PATH="$SHIM_DIR:$PATH" eval "$RACE_LINE" ) >/dev/null 2>&1
run_test "race_shim_fired" "yes" "$([[ -e "$SHIM_DIR/fired" ]] && echo yes || echo no)"
run_test "delete_refuses_when_tip_moves_during_the_delete" "1" \
    "$(git -C "$GUARD_REPO" rev-parse --verify -q refs/heads/feature/r >/dev/null && echo 1 || echo 0)"
run_test "raced_commit_is_not_lost" "1" \
    "$([[ "$(git -C "$GUARD_REPO" rev-parse feature/r)" != "$R_TIP" ]] && echo 1 || echo 0)"

# A branch checked out in a worktree is never deleted, even at the inspected tip (what git branch -D enforced).
git -C "$GUARD_REPO" branch feature/w
W_TIP=$(git -C "$GUARD_REPO" rev-parse feature/w)
WT_DIR=$(mktemp -d "${TMPDIR:-/tmp}/rt-wt.XXXXXX"); CLEANUP_FILES+=("$WT_DIR/.keep")
git -C "$GUARD_REPO" worktree add -q "$WT_DIR/wt" feature/w >/dev/null 2>&1
W_LINE=$(mk_item feature/w '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged"}' \
    | jq -c --arg t "$W_TIP" '. + {tip: $t}' | verdict_candidates | verdict_command_blocks | grep 'git update-ref --no-deref -d ')
( cd "$GUARD_REPO" && eval "$W_LINE" ) >/dev/null 2>&1
run_test "delete_refuses_a_branch_checked_out_in_a_worktree" "1" \
    "$(git -C "$GUARD_REPO" rev-parse --verify -q refs/heads/feature/w >/dev/null && echo 1 || echo 0)"

# The branch's own config section goes with it, as it did with git branch -D.
git -C "$GUARD_REPO" branch feature/c
git -C "$GUARD_REPO" config branch.feature/c.remote origin
C_TIP=$(git -C "$GUARD_REPO" rev-parse feature/c)
C_LINE=$(mk_item feature/c '{"pr_head_match":"match","pr_merge_in_base":"yes","merge_evidence":"squash-merged"}' \
    | jq -c --arg t "$C_TIP" '. + {tip: $t}' | verdict_candidates | verdict_command_blocks | grep 'git update-ref --no-deref -d ')
( cd "$GUARD_REPO" && eval "$C_LINE" ) >/dev/null 2>&1
run_test "delete_removes_the_branch_config_section" "" \
    "$(git -C "$GUARD_REPO" config --get-regexp '^branch\.feature/c\.' 2>/dev/null)"
run_test "delete_removed_the_branch_itself" "0" \
    "$(git -C "$GUARD_REPO" rev-parse --verify -q refs/heads/feature/c >/dev/null && echo 1 || echo 0)"

# --- 4.9.0 release review: the printed line itself, run the ways a user would run it ---
# <shell args> are the shells a line can be pasted into; pipefail is on in many scripts and rc files.
RUNNERS=("/bin/bash" "/bin/bash -o pipefail")
if command -v zsh >/dev/null 2>&1; then RUNNERS+=("zsh -f" "zsh -f -o pipefail"); else echo "  (zsh not installed: zsh checks skipped)"; fi

REVIEW_REPO=$(mktemp -d "${TMPDIR:-/tmp}/rt-review.XXXXXX"); CLEANUP_FILES+=("$REVIEW_REPO/.keep")
REVIEW_WT=$(mktemp -d "${TMPDIR:-/tmp}/rt-review-wt.XXXXXX"); CLEANUP_FILES+=("$REVIEW_WT/.keep")
(
    cd "$REVIEW_REPO" && git init -q -b dev && git config user.email t@t && git config user.name T
    echo a > a && git add a && git commit -q -m one && git commit -q --allow-empty -m two
    git checkout -q -b feature/lower && echo lower > a && git commit -q -am lower
    git checkout -q -b feature/upper && echo upper > b && git add b && git commit -q -m upper
    git checkout -q dev && echo dev > a && git commit -q -am dev-side
    git branch feature/bisected; git branch feature/target
    git symbolic-ref refs/heads/alias refs/heads/feature/target
    git worktree add -q "$REVIEW_WT/rebase dir" feature/upper
    git -C "$REVIEW_WT/rebase dir" rebase --update-refs dev
    git worktree add -q "$REVIEW_WT/bisect" feature/bisected
    git -C "$REVIEW_WT/bisect" bisect start; git -C "$REVIEW_WT/bisect" checkout -q --detach
    git worktree add -q "$REVIEW_WT/used" -b feature/used
) >/dev/null 2>&1
review_line() { # <branch> [tip] -> the printed delete line, as if the scan had judged it safe
    local tip="${2:-$(git -C "$REVIEW_REPO" rev-parse "refs/heads/$1")}"
    jq -cn --arg b "$1" --arg t "$tip" '{branch: $b, verdict: "DELETE-SAFE", tip: $t, evidence: "x"}' \
        | verdict_command_blocks | grep 'git update-ref --no-deref -d '
}
after_line() { # <runner> <branch to look at> <line> [PATH prefix] -> kept | deleted
    (cd "$REVIEW_REPO" && PATH="${4:+$4:}$PATH" $1 -c "$3") >/dev/null 2>&1
    git -C "$REVIEW_REPO" rev-parse --verify -q "refs/heads/$2" >/dev/null && echo kept || echo deleted
}
LIST_SHIM=$(mktemp -d "${TMPDIR:-/tmp}/rt-shim.XXXXXX"); CLEANUP_FILES+=("$LIST_SHIM/git")
cat > "$LIST_SHIM/git" <<SHIM
#!/bin/bash
if [[ "\$1" == worktree ]]; then exit 1; fi
exec "$REAL_GIT" "\$@"
SHIM
# A long listing whose first entry is the branch: an early-exiting reader leaves the writer
# with SIGPIPE, which pipefail turns into "not found".
LONG_SHIM=$(mktemp -d "${TMPDIR:-/tmp}/rt-shim.XXXXXX"); CLEANUP_FILES+=("$LONG_SHIM/git")
cat > "$LONG_SHIM/git" <<SHIM
#!/bin/bash
if [[ "\$1" == worktree ]]; then
    printf 'worktree /w/used\nHEAD 0\nbranch refs/heads/feature/idle\n\n'
    for ((i = 0; i < 5000; i++)); do printf 'worktree /w/%s\nHEAD 0\nbranch refs/heads/other/%s\n\n' "\$i" "\$i"; done
    exit 0
fi
exec "$REAL_GIT" "\$@"
SHIM
FAIL_SHIM=$(mktemp -d "${TMPDIR:-/tmp}/rt-shim.XXXXXX"); CLEANUP_FILES+=("$FAIL_SHIM/grep" "$FAIL_SHIM/find")
printf '#!/bin/bash\nexit 2\n' > "$FAIL_SHIM/grep"
FIND_SHIM=$(mktemp -d "${TMPDIR:-/tmp}/rt-shim.XXXXXX"); CLEANUP_FILES+=("$FIND_SHIM/find")
printf '#!/bin/bash\nexit 1\n' > "$FIND_SHIM/find"
chmod +x "$LIST_SHIM/git" "$LONG_SHIM/git" "$FAIL_SHIM/grep" "$FIND_SHIM/find"

LINK_REPO=$(mktemp -d "${TMPDIR:-/tmp}/rt-link.XXXXXX"); CLEANUP_FILES+=("$LINK_REPO/.git")
ln -s "$REVIEW_REPO/.git" "$LINK_REPO/.git"
run_test "review_fixture_busy_branches_are_not_checked_out" "0" \
    "$(git -C "$REVIEW_REPO" worktree list --porcelain | grep -cE 'refs/heads/feature/(upper|lower|bisected)$' | tr -d ' ')"
for runner in "${RUNNERS[@]}"; do
    tag=$(echo "$runner" | tr -c 'a-z\n' '_')
    git -C "$REVIEW_REPO" branch -f feature/idle dev >/dev/null 2>&1
    IDLE=$(review_line feature/idle)
    run_test "line_keeps_checked_out_${tag}"       "kept" "$(after_line "$runner" feature/used "$(review_line feature/used)")"
    run_test "line_keeps_rebased_${tag}"           "kept" "$(after_line "$runner" feature/upper "$(review_line feature/upper)")"
    run_test "line_keeps_update_refs_${tag}"       "kept" "$(after_line "$runner" feature/lower "$(review_line feature/lower)")"
    run_test "line_keeps_bisected_${tag}"          "kept" "$(after_line "$runner" feature/bisected "$(review_line feature/bisected)")"
    run_test "line_keeps_with_symlinked_git_${tag}" "kept" "$( (cd "$LINK_REPO" && $runner -c "$(review_line feature/bisected)") >/dev/null 2>&1
        git -C "$REVIEW_REPO" rev-parse -q --verify refs/heads/feature/bisected >/dev/null && echo kept || echo deleted)"
    run_test "line_keeps_when_list_fails_${tag}"   "kept" "$(after_line "$runner" feature/idle "$IDLE" "$LIST_SHIM")"
    run_test "line_keeps_when_find_fails_${tag}"   "kept" "$(after_line "$runner" feature/idle "$IDLE" "$FIND_SHIM")"
    run_test "line_keeps_when_grep_fails_${tag}"   "kept" "$(after_line "$runner" feature/idle "$IDLE" "$FAIL_SHIM")"
    run_test "line_keeps_with_long_listing_${tag}" "kept" "$(after_line "$runner" feature/idle "$IDLE" "$LONG_SHIM")"
    # The other spelling of a checked-out branch: the ref is made here so that Linux has it too.
    git -C "$REVIEW_REPO" rev-parse -q --verify refs/heads/feature/USED >/dev/null \
        || git -C "$REVIEW_REPO" update-ref refs/heads/feature/USED dev
    run_test "line_keeps_case_variant_${tag}"      "kept" "$(after_line "$runner" feature/USED "$(review_line feature/USED)")"
    run_test "line_keeps_moved_tip_${tag}"         "kept" \
        "$(after_line "$runner" feature/idle "$(review_line feature/idle "$(git -C "$REVIEW_REPO" rev-parse dev~1)")")"
    # Positive control: the same line, with nothing in the way, deletes.
    run_test "line_deletes_idle_branch_${tag}"     "deleted" "$(after_line "$runner" feature/idle "$IDLE")"
    git -C "$REVIEW_REPO" symbolic-ref refs/heads/alias refs/heads/feature/target
    run_test "line_on_alias_keeps_its_target_${tag}" "kept" "$(after_line "$runner" feature/target "$(review_line alias)")"
done

# Pasted at a bash prompt, `!!` or `!1` inside double quotes becomes an old command, even
# within single quotes there. The in-use check must still see the real branch name.
git -C "$REVIEW_REPO" worktree add -q "$REVIEW_WT/bang" -b 'wip!!' dev >/dev/null 2>&1
git -C "$REVIEW_REPO" branch 'idle!!' dev >/dev/null 2>&1
at_prompt() { # <branch> <line> -> kept | deleted, entered after another command
    (cd "$REVIEW_REPO" && printf 'set -o history\nset -H\necho before\n%s\n' "$2" | /bin/bash --norc) >/dev/null 2>&1
    git -C "$REVIEW_REPO" rev-parse --verify -q "refs/heads/$1" >/dev/null && echo kept || echo deleted
}
# Newer bash leaves single quotes inside `"$(...)"` alone; 3.2 (macOS) does not.
if [[ "$(/bin/bash -c 'echo "${BASH_VERSINFO[0]}"')" == 3 ]]; then
    run_test "prompt_fixture_expands_history" "before xecho before" \
        "$(printf 'set -o history\nset -H\necho before\necho "$(echo '"'x!!'"')"\n' | /bin/bash --norc 2>/dev/null | tr '\n' ' ' | sed 's/ $//')"
fi
run_test "prompt_keeps_checked_out_bang_branch" "kept" "$(at_prompt 'wip!!' "$(review_line 'wip!!')")"
run_test "prompt_deletes_idle_bang_branch" "deleted" "$(at_prompt 'idle!!' "$(review_line 'idle!!')")"

# The file helpers run in the user's shell as well: zsh has no RETURN trap.
if command -v zsh >/dev/null 2>&1; then
    ZB=$(make_tmpfile); ZW=$(make_tmpfile)
    { mk_item feature/a '{}'; mk_item feature/b '{}'; } | jq -c 'del(.type)' > "$ZB"
    echo '{"path":"/w/a","branch":"feature/a","is_merged_evidence":"merged","lock_status":"unlocked"}' > "$ZW"
    LIB_RT="${SCRIPT_DIR}/../lib/repo-triage-utils.sh"
    for args in "merge_candidates $ZB $ZW" "merge_candidates $ZB /nonexistent" "revalidate_verdicts $ZB $ZB" "revalidate_verdicts /nonexistent $ZB"; do
        want=$(bash -c "source '$LIB_RT'; $args" 2>&1)
        run_test "zsh_equals_bash_${args%% *}_$([[ "$args" == *nonexistent* ]] && echo missing_file || echo both_files)" \
            "$want" "$(zsh -f -c "source '$LIB_RT'; $args" 2>&1)"
    done
fi

# --- finding 1: a backup command must never be read as a force push ---
# Git accepts a branch named +topic, and `git push origin +topic` means "force-push topic".
PUSH_ROOT=$(mktemp -d "${TMPDIR:-/tmp}/rt-push.XXXXXX"); CLEANUP_FILES+=("$PUSH_ROOT/.keep")
git init -q --bare "$PUSH_ROOT/remote.git"
(
    cd "$PUSH_ROOT" && git init -q -b dev work && cd work && git config user.email t@t && git config user.name T
    echo base > f && git add f && git commit -q -m base
    git remote add origin "$PUSH_ROOT/remote.git"
    git checkout -q -b x && echo remote-only >> f && git commit -q -am remote-side
    git push -q origin x:topic && git checkout -q dev && git branch -q -D x
    git branch topic && git checkout -q topic && echo local >> f && git commit -q -am local-topic
    git checkout -q dev && git branch '+topic' && git checkout -q '+topic' && echo plus >> f && git commit -q -am plus-topic
    git checkout -q dev
) >/dev/null 2>&1
REMOTE_TOPIC_BEFORE=$(git -C "$PUSH_ROOT/remote.git" rev-parse refs/heads/topic)
P_LINE=$(mk_item '+topic' '{"upstream_status":"none","remote_copy":"no"}' | verdict_candidates | verdict_command_blocks | grep 'git push ')
( cd "$PUSH_ROOT/work" && eval "$P_LINE" ) >/dev/null 2>&1
run_test "backup_push_does_not_overwrite_the_other_branch" "$REMOTE_TOPIC_BEFORE" \
    "$(git -C "$PUSH_ROOT/remote.git" rev-parse refs/heads/topic)"
run_test "backup_push_creates_the_named_branch" "$(git -C "$PUSH_ROOT/work" rev-parse refs/heads/+topic)" \
    "$(git -C "$PUSH_ROOT/remote.git" rev-parse 'refs/heads/+topic' 2>/dev/null)"

# Shell-safety: branch names with quotes, spaces and command substitution stay one
# literal word. Round-trip each quoted token through eval printf to prove it.
for name in "feat/it's x" 'feat/$(echo PWNED)' 'feat/`id`' 'feat/a;b'; do
    LINE=$( { mk_item "$name" '{"ancestor_result":"ancestor","merge_evidence":"merged"}'; } | verdict_candidates | verdict_command_blocks | grep 'git update-ref --no-deref -d ')
    TOKEN=${LINE##*git update-ref --no-deref -d }; TOKEN=${TOKEN%% ${TIP_FIXTURE}*}
    run_test "quoting_roundtrip_${name//[^a-z]/_}" "refs/heads/$name" "$(eval "printf '%s' $TOKEN")"
done

# Exhaustive: delete commands appear exactly once per DELETE-SAFE item, never otherwise.
ALLV=$(mktemp "${TMPDIR:-/tmp}/rt-all.XXXXXX"); CLEANUP_FILES+=("$ALLV")
all_combos \
  | verdict_candidates > "$ALLV"
DEL_ITEMS=$(jq -c 'select(.verdict == "DELETE-SAFE")' "$ALLV" | wc -l | tr -d ' ')
DEL_CMDS=$(verdict_command_blocks < "$ALLV" | grep -cE 'git update-ref --no-deref -d ' | tr -d ' ')
run_test "delete_commands_equal_delete_safe_items" "$DEL_ITEMS" "$DEL_CMDS"
run_test "exhaustive_set_has_delete_safe_items" "1" "$( [[ "$DEL_ITEMS" -gt 0 ]] && echo 1 || echo 0)"
run_test "exhaustive_never_remote_delete" "0" "$(verdict_command_blocks < "$ALLV" | grep -cE -- '--delete|push [^ ]+ :' | tr -d ' ')"

# ============================================================================
# Group 9: revalidate_verdicts — evidence can change between scan and action
# (decision 12). Any change downgrades the branch to UNKNOWN; nothing is carried
# over on trust.
# ============================================================================

echo ""
echo -e "${T_BLUE}--- Group 9: revalidate_verdicts ---${T_NC}"

OLD9=$(make_tmpfile); NEW9=$(make_tmpfile)
{ mk_item "feature/same"    '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
  mk_item "feature/changed" '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
  mk_item "feature/gone"    '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
} | verdict_candidates > "$OLD9"
{ mk_item "feature/same"    '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
  mk_item "feature/changed" '{"ancestor_result":"ancestor","merge_evidence":"merged","worktree_status":"live"}'
  mk_item "feature/new"     '{"ancestor_result":"ancestor","merge_evidence":"merged"}'
} | verdict_candidates > "$NEW9"
OUT9=$(revalidate_verdicts "$OLD9" "$NEW9")
r9() { echo "$OUT9" | jq -r --arg b "$1" 'select(.branch == $b) | .verdict'; }
e9() { echo "$OUT9" | jq -r --arg b "$1" 'select(.branch == $b) | .evidence'; }
run_test "reval_unchanged_keeps_verdict"        "DELETE-SAFE" "$(r9 feature/same)"
run_test "reval_changed_field_downgrades"       "UNKNOWN"     "$(r9 feature/changed)"
run_test "reval_changed_evidence_names_field"   "changed since scan: worktree_status" "$(e9 feature/changed)"
run_test "reval_vanished_branch_is_unknown"     "UNKNOWN"     "$(r9 feature/gone)"
run_test "reval_vanished_evidence"              "no longer present" "$(e9 feature/gone)"
run_test "reval_new_branch_is_unknown"          "UNKNOWN"     "$(r9 feature/new)"
run_test "reval_new_branch_evidence"            "appeared after scan" "$(e9 feature/new)"
# Planted control: a branch that was DELETE-SAFE and whose upstream changed must not stay so.
{ mk_item "feature/up" '{"ancestor_result":"ancestor","merge_evidence":"merged","upstream_status":"present"}'; } | verdict_candidates > "$OLD9"
{ mk_item "feature/up" '{"ancestor_result":"ancestor","merge_evidence":"merged","upstream_status":"ahead"}'; } | verdict_candidates > "$NEW9"
run_test "reval_planted_control_upstream_change" "UNKNOWN" "$(revalidate_verdicts "$OLD9" "$NEW9" | jq -r '.verdict')"
# A remote copy that disappears between scans (remote_copy yes -> no) must not carry over.
{ mk_item "feature/rc" '{"ancestor_result":"ancestor","merge_evidence":"merged","remote_copy":"yes"}'; } | verdict_candidates > "$OLD9"
{ mk_item "feature/rc" '{"ancestor_result":"ancestor","merge_evidence":"merged","remote_copy":"no"}'; } | verdict_candidates > "$NEW9"
run_test "reval_remote_copy_change_downgrades" "changed since scan: remote_copy" \
    "$(revalidate_verdicts "$OLD9" "$NEW9" | jq -r '.evidence')"
# finding 2: a moved tip between scans is a changed evidence field, even when every categorical field is equal.
{ mk_item "feature/tip" '{"ancestor_result":"ancestor","merge_evidence":"merged"}'; } | verdict_candidates > "$OLD9"
{ mk_item "feature/tip" '{"ancestor_result":"ancestor","merge_evidence":"merged","tip":"2222222222222222222222222222222222222222"}'; } | verdict_candidates > "$NEW9"
run_test "reval_tip_change_downgrades" "changed since scan: tip" \
    "$(revalidate_verdicts "$OLD9" "$NEW9" | jq -r '.evidence')"
# Nothing to compare against: never carry a verdict over on trust.
run_test "reval_missing_old_file_all_unknown"   "UNKNOWN" \
    "$(revalidate_verdicts /nonexistent/old.jsonl "$NEW9" | jq -r '.verdict')"
run_test "reval_empty_both_prints_nothing"      "" "$(revalidate_verdicts /nonexistent/a /nonexistent/b)"

# ============================================================================
# Summary
# ============================================================================

echo ""
echo -e "${T_BOLD}===============================${T_NC}"
echo -e "${T_BOLD}  repo-triage-utils Test Summary${T_NC}"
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
