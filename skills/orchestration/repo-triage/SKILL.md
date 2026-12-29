---
name: repo-triage
description: This skill should be used when the user asks to "triage the repo", "clean up open issues and stale branches", "what needs attention in this repo", or wants a batch pass over open GitHub issues plus stale worktrees/branches, grounded against current repo state, with confirmed (never automatic) deletion/closure and the remainder sorted into grill-ready/plan-ready/defer buckets.
category: orchestration
---

# Repo Triage Skill

Batch-grounds open GitHub issues and stale worktrees/branches against current
repo state, offers confirmed deletion/closure of what's superseded, and
groups everything else into grill-ready / plan-ready / defer buckets. A thin
orchestrator over three existing pieces — it contributes no parallel
classification or merge-detection logic of its own beyond the join/bucket
step (Phase 3/4).

## Boundary with Adjacent Skills

| Skill / Operation | Owns | repo-triage's relationship |
|---|---|---|
| `commands/git/issue-check.md` (`classify_issue()`) | Single-issue premise verdict (valid/moot/unclear) | Runtime-extracted and reused verbatim via `utils/repo_triage_classify.py` — never reimplemented. See "Source identity" below. |
| `dev/git` Operation 4 (Branch Cleanup) | Detecting locally-merged/squash-merged branches | Called via `branch_cleanup_dry_run()` (`lib/git-utils.sh`) — collection only, no deletion. |
| `dev/git` Operation 5 (Worktree Management, `clean`) | Detecting stale/merged worktrees | Called via `worktree_clean_dry_run()` (`lib/git-utils.sh`) — collection only, no removal. |
| `skills/workflow/grill/SKILL.md` | Interrogating a genuinely unresolved, load-bearing design question | repo-triage's `grill-ready` bucket reuses grill's own self-definition ("load-bearing branch") as the membership test — never a separate taxonomy. |

This skill never deletes a branch, removes a worktree, or closes an issue on
its own initiative — every mutation requires an explicit confirm captured in
the same run (see Confirm UX below).

## Procedure

The commands below run in the repo being triaged, and craft's own files are called by their full
path. Three values to settle first, and use in every step:

- `<dir>`: a new folder from `mktemp -d`, so that two runs never mix their files.
- `<base>`: the repo's integration branch, the branch its feature branches merge into
  (often `dev`, otherwise `main`). It must be a branch name (`dev`, `origin/dev`), never a
  commit, a tag or an expression such as `dev~0`.
- `<owner/name>`: from `gh repo view --json nameWithOwner -q .nameWithOwner`. If that fails or
  prints nothing, skip the issue steps and say so. Never run them with an empty name.

### Step 1 — Issue triage (no pre-filter, no concurrency cap)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/utils/repo_triage_classify.py" "<owner/name>" > "<dir>/issues.json"
```

This loops over every open issue from `gh issue list`, classifying each with
the SAME `classify_issue()` that `commands/git/issue-check.md` and
`tests/test_issue_check_unit.py` use — extracted at runtime from that file's
fenced ```python block, never copied. `tests/test_repo_triage_classify_unit.py`
asserts source identity between the two loaders as a standing regression
guard: if repo-triage ever grows a parallel classifier, that test fails.

A `gh issue view`/classification failure on one issue is skipped and
recorded in the `errors` array of the JSON output — it never aborts the
whole run. Surface these in the final report (Step 4). An entry with
`"number": null` means that the repo's file list could not be read: issues that
cite a command then read `unclear`, never `valid`.

If the command exits non-zero, no issue was checked (`gh` is missing, or the issue
list could not be read). Report the reason, which is on stderr and in `.fatal` of
`<dir>/issues.json`, and skip the issue steps. Never report this as "no open issues".

### Step 2 — Worktree/branch triage (sequenced)

Call Operation 5 **before** Operation 4 — this ordering closes the exact
silent-skip gap where `gh pr merge --delete-branch` fails on a
worktree-locked branch with no clear error:

```bash
bash -c 'source "$1/lib/git-utils.sh" &&
  worktree_clean_dry_run "$2" > "$3/worktrees.jsonl" &&   # FIRST
  branch_cleanup_dry_run "$2" > "$3/branches.jsonl"       # SECOND
' _ "${CLAUDE_PLUGIN_ROOT}" "<base>" "<dir>"
```

If this command fails, report the reason it prints and skip the branch steps: an empty
`branches.jsonl` then means "not checked", never "nothing to clean up".

Both are collection-only (no `git worktree remove`, no `git branch -D`).
Never listed as branches: `<base>`, `main`, `master`, `dev`, `develop`, `draft`, the current branch, and a name
that is only an alias (a symbolic ref) of another branch.
`branch_cleanup_dry_run` emits evidence only — merge evidence plus typed PR,
ancestry, upstream, worktree and owner fields, plus the inspected `tip` object id (`pr_open`, `pr_head_match`,
`pr_merge_in_base`, `upstream_status`, `remote_copy`, `worktree_status`, `owner_hint`; the full
enum list is in its header comment in `lib/git-utils.sh`). Apply the same
skip-and-continue discipline as Step 1 to any per-item collection error: a
failed lookup (e.g. `gh pr list`) reads `unknown` in the affected fields — never
`none`/`no` — and that branch's verdict becomes `UNKNOWN` when the outcome depends on the failed field; it is not dropped.
A PR list of 100 or more may be cut off, so its PR fields read `unknown`, except that an open PR
it does show still reads `pr_open: yes` and keeps the branch.

### Step 3 — Merge + confirm UX

```bash
bash -c 'set -o pipefail; source "$1/lib/repo-triage-utils.sh" &&
  merge_candidates "$2/branches.jsonl" "$2/worktrees.jsonl" | verdict_candidates > "$2/verdicts.jsonl"
' _ "${CLAUDE_PLUGIN_ROOT}" "<dir>"
```

Joins Step 2's two streams on `branch` (the required join key both
`lib/git-utils.sh` functions emit) so a branch that is also checked out in a
worktree renders as **one** candidate — never two independent opt-outs.
Unmatched branches (`type: "branch"`) and unmatched worktrees
(`type: "worktree"`) pass through unchanged, and every collector field passes
through the join. `merge_candidates()` itself does **not** filter by evidence
strength — it is a pure join. `verdict_candidates()` then adds a report-only
`verdict` and `evidence` string to each item (rules and precedence are in its
header comment, from `docs/specs/GRILL-branch-triage-verdicts-2026-10-31.md`):

| Verdict | Meaning |
|---|---|
| `DELETE-SAFE` | Landed: the tip is an ancestor of base, or a merged PR's head equals the tip, its merge commit is in base, and the content is still present. PR evidence alone is not enough (a reverted PR has it too), and a squash-merge match counts only while merging the branch into base still changes nothing. A remote-tracking ref is cached state and never counts as content proof: a reverted PR whose tip still has one reads `KEEP`. A `DELETE-SAFE` item also needs the recorded `tip`; the printed delete is one `git update-ref --no-deref -d` with that tip (git refuses if the branch moved, even a moment earlier), behind a check that no worktree has the branch checked out or is rebasing or bisecting it. If that check cannot run, nothing is deleted. |
| `BACKUP-THEN-DECIDE` | Not landed and the tip exists only locally: `upstream_status` is none or ahead AND no remote-tracking ref holds the tip (`remote_copy` no, as of the last fetch). |
| `KEEP` | A live worktree (also one that is rebasing or bisecting the branch), an open PR, a tool-owned branch not verified landed, or unmerged but pushed. |
| `UNKNOWN` | A field is absent or invalid, or a lookup the outcome depends on failed (e.g. `gh` down on a branch that might be landed). A lookup that does not affect the outcome does not force it: an ancestor branch stays `DELETE-SAFE`, a live worktree stays `KEEP`. Never offers a delete. |

**Revalidate before presenting.** Evidence can change between the scan and the
action (a worktree appears, a PR opens, a tip moves). Re-run Step 2 and the
pipeline above with a second new folder as `<rescan dir>`, then compare:

```bash
bash -c 'source "$1/lib/repo-triage-utils.sh" &&
  revalidate_verdicts "$2/verdicts.jsonl" "$3/verdicts.jsonl" > "$2/verdicts-final.jsonl"
' _ "${CLAUDE_PLUGIN_ROOT}" "<dir>" "<rescan dir>"
```

Any branch whose evidence changed, appeared, or vanished reads `UNKNOWN`.
Present and act only on the revalidated output.

**Before building the deletion candidate list**, only `verdict: "DELETE-SAFE"`
items are eligible for the batch-confirm below. This is stricter than
`dev/git` Operation 4's `merge_evidence` rule: a squash-merged branch with no
PR evidence is no longer offered for deletion. `BACKUP-THEN-DECIDE`, `KEEP` and
`UNKNOWN` items are never offered for deletion; list them in the report, and
route unresolved issues to Step 4's bucketing as before.

Print the per-verdict report (one block per class, commands only for
`DELETE-SAFE` and `BACKUP-THEN-DECIDE`, remote deletes never printed):

```bash
bash -c 'source "$1/lib/repo-triage-utils.sh" && verdict_command_blocks < "$2/verdicts-final.jsonl"
' _ "${CLAUDE_PLUGIN_ROOT}" "<dir>"
```

**Confirm UX** — group the *eligible* `DELETE-SAFE` candidates by source (issues / branches /
worktrees), sort each group by evidence strength (an `ancestor_result: "ancestor"`
item ranks above a PR-evidence one), and present via `AskUserQuestion`:

- Max 4 options per call (harness limit — same pattern as
  `skills/code/SKILL.md` Step 4). If more than 4 candidates exist, present
  the top 4 highest-confidence items and chain additional `AskUserQuestion`
  calls for the remainder — never truncate silently.
- Each option's description cites the evidence: issue items show
  `classify_issue()`'s `reasoning` string; branch/worktree items show the
  verdict's `evidence` string plus the structured fields from Step 2
  (`merge_evidence`, `ancestor_result`, `pr_head_match`, `pr_merge_in_base`)
  under a one-line-summary-plus-detail template.
- On confirm, execute the approved deletion/closure directly — Operation
  4/5's own interactive confirms are bypassed (already collected via
  `--dry-run` mode in Step 2), so there is exactly one confirm gate per
  item, not two.
- Visibly flag any items skipped due to a Step 1/2 collection error in the
  confirm output — e.g. "2 issues skipped due to error: #114 (gh timeout),
  #201 (malformed body)" — never present a partial list as if it were
  complete.

### Step 4 — Bucket the remainder

Everything not actioned in Step 3 (i.e. `moot`-classified issues that were
closed, and `merged`/`squash-merged` branches+worktrees that were deleted,
drop out of scope here) gets bucketed:

```bash
bash -c 'set -o pipefail; source "$1/lib/repo-triage-utils.sh" &&
  jq -c ".results[]" "$2/issues.json" | bucket_candidates
' _ "${CLAUDE_PLUGIN_ROOT}" "<dir>"
```

Bucket membership (`lib/repo-triage-utils.sh`'s `bucket_candidates()`,
reusing `classify_issue()`'s existing three-way status rather than inventing
a second taxonomy):

| Bucket | Membership test |
|---|---|
| `grill-ready` | `status == "unclear"` — cannot mechanically verify == a genuinely unresolved, load-bearing question (grill's own self-definition, `skills/workflow/grill/SKILL.md`). |
| `plan-ready` | `status == "valid"` — premise holds, single clear next action (implement the fix). |
| `defer` | Fallback — no near-term owner/deadline, neither of the above. |

**Output additions** (not a second display mechanism — reuses the
top-4-plus-remainder pattern from Step 3):

- Cap each bucket's displayed items at 4, same chaining rule as the confirm
  UX.
- Print exactly ONE explicit "start here" next action at the end of the
  run: the highest-priority `grill-ready` item, or the top `plan-ready`
  item if `grill-ready` is empty.

## Non-Goals

- Never calls `git branch -D`, `git worktree remove`/`prune`, or
  `gh issue close` without a preceding explicit confirm captured in the
  same run (verified by `tests/test_repo_triage_utils.sh`'s and
  `tests/test_git_dryrun.sh`'s "never mutates" checks on the underlying
  helper functions).
- Never prints or runs a command that deletes a remote branch, and never
  offers a delete command for a `BACKUP-THEN-DECIDE`, `KEEP` or `UNKNOWN`
  branch (asserted over every valid evidence combination in
  `tests/test_repo_triage_utils.sh`).
- Never re-implements `classify_issue()`, `is_squash_merged()`, or the
  Operation 4/5 detection logic — it only calls them and merges/buckets
  their output.
- Not a scheduler or a cron job — one explicit invocation per run, no
  background polling.

## Idempotency

Re-running this skill twice in a row against the same repo state must
produce an empty or shrinking candidate set — items already actioned
(deleted/closed) in a prior run must never be re-proposed, since Step 1/2
always re-derive candidates from live `gh`/`git` state rather than a cached
list.

## Related Files

- `utils/repo_triage_classify.py` — issue-triage runner (Step 1).
- `lib/git-utils.sh` — `worktree_clean_dry_run()`, `branch_cleanup_dry_run()` (Step 2).
- `lib/repo-triage-utils.sh` — `merge_candidates()`, `verdict_candidates()`,
  `revalidate_verdicts()`, `verdict_command_blocks()` (Step 3), `bucket_candidates()` (Step 4).
- `docs/specs/GRILL-branch-triage-verdicts-2026-10-31.md` — the locked decisions behind the verdict rules.
- `tests/test_repo_triage_classify_unit.py`, `tests/test_git_dryrun.sh`,
  `tests/test_repo_triage_utils.sh` — unit coverage per phase.
