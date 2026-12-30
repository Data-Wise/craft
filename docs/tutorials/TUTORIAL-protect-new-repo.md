# Tutorial: Protect a New Repo with Craft

> **15-minute walkthrough — install both layers of branch protection on a fresh GitHub repo**

---

## What you'll learn

By the end of this tutorial you will have:

1. A fresh GitHub repo with **GitHub-side branch protection** (PR required, no force-push, no delete)
2. The **local hook** (`branch-guard.sh`) installed and active on your machine
3. A working understanding of which layer catches what
4. A test PR demonstrating the workflow end-to-end

---

## Prerequisites

| Tool | Check it works | Install if missing |
|------|----------------|-------------------|
| `gh` CLI | `gh auth status` | `brew install gh && gh auth login` |
| `git` | `git --version` | Comes with macOS Xcode CLI tools |
| `craft` plugin | asking "git status" (dev/git skill) works | See [installation guide](../guide/getting-started.md) |

---

## Step 1: Create the repo

```bash
# Replace OWNER and NAME with your values
OWNER=your-username
NAME=protection-tutorial

gh repo create "$OWNER/$NAME" --public --add-readme
gh repo clone "$OWNER/$NAME"
cd "$NAME"
```

What you should see:

```text
✓ Created repository OWNER/protection-tutorial on GitHub
✓ Added README.md
Cloning into 'protection-tutorial'...
```

> **Tip:** If you'd rather use an existing repo, just `cd` into it and skip ahead to Step 2. The command works the same.

---

## Step 2: Inspect current state

Before applying anything, see what's there.

In Claude Code, ask: "show baseline protection status" (dev/git skill).

Or run the script from the repo you want to protect:

```bash
bash /path/to/craft/scripts/protect-baseline.sh --show
```

You should see:

```text
Repo:   OWNER/protection-tutorial
Branch: main
Status: NONE (unprotected)
```

A brand-new repo has no protection — anyone with write access can push directly to `main`. That's what we'll fix.

---

## Step 3: Apply the GitHub-side baseline

In Claude Code, ask: "apply baseline protection to this repo" (dev/git skill).

Or run the script from the repo you want to protect:

```bash
bash /path/to/craft/scripts/protect-baseline.sh
```

What you should see:

```text
Repo:   OWNER/protection-tutorial
Branch: main
Action: APPLY baseline protection
  PR required:    yes (0 reviews)
  Force push:     blocked
  Delete:         blocked
  Status checks:  none
Applied successfully.
```

**What just happened?** The script called `gh api -X PUT repos/OWNER/NAME/branches/main/protection` with the craft baseline JSON. The baseline is solo-dev friendly: PR required with **zero** required review approvals — enough to block direct pushes from non-admin collaborators without forcing you to wait for a phantom reviewer.

### Verify

Ask "show baseline protection status" again, or run the script with `--show`.

You should now see the full protection JSON:

```text
Repo:   OWNER/protection-tutorial
Branch: main
{
    "url": "https://api.github.com/repos/...",
    "required_pull_request_reviews": {
        "required_approving_review_count": 0,
        ...
    },
    "allow_force_pushes": { "enabled": false },
    "allow_deletions": { "enabled": false },
    ...
}
```

---

## Step 4: Know who the rule blocks

The baseline leaves `enforce_admins` off. As the repo owner, your own direct push to `main` would still succeed, with a bypass notice. Non-admin collaborators get this error:

```text
remote: error: GH006: Protected branch update failed for refs/heads/main.
```

Do not test this by pushing. In Claude Code, ask "show baseline protection status" instead.

> **Note:** If craft's local hook (`branch-guard.sh`) is installed, edits, commits and pushes that Claude Code makes on `main` are blocked outright, with no `[CONFIRM]` prompt.

---

## Step 5: Use the PR workflow instead

```bash
git checkout -b feature/test-protection
echo "edit" >> README.md
git add README.md
git commit -m "test: validate protection workflow"
git push -u origin feature/test-protection

gh pr create --base main --title "test: validate protection workflow" \
  --body "Demonstrates the PR-required workflow."
```

You should see:

```text
https://github.com/OWNER/NAME/pull/1
```

Check that it's mergeable:

```bash
gh pr view 1 --json mergeable,mergeStateStatus
```

Output:

```json
{"mergeStateStatus":"CLEAN","mergeable":"MERGEABLE"}
```

Merge it:

```bash
gh pr merge 1 --squash
```

Done — the change landed via the PR-required workflow.

---

## Step 6: Install the local hook layer

GitHub-side protection catches anything that reaches the remote. The **local hook** catches accidents earlier — before they leave your machine.

In Claude Code, ask: "show protection status" (dev/git skill). It shows the branch, its protection level, and whether a bypass is active.

If the hook is not installed, run the installer from your craft checkout. The hook runs as a `PreToolUse` hook in Claude Code:

```bash
bash /path/to/craft/scripts/install-branch-guard.sh
```

The local hook treats branches by name:

| Branch | Behavior |
|--------|----------|
| `main` | Blocks all edits, commits and pushes (BLOCKED) |
| `dev` | Smart mode — allows edits; allows new code files with a note; confirms or blocks risky commands |
| `feature/*` | No restrictions |

The two layers cover different failure modes:

| Layer | Catches | Misses |
|-------|---------|--------|
| **Local hook** | Accidental edits/writes from this machine | Pushes from other machines, web UI commits, CI bots |
| **GitHub-side** | Direct pushes from any machine by non-admins; force pushes and branch deletion | Anything before the push; admins can still bypass the PR rule |

---

## Step 7: Add status checks (optional)

If your repo has CI workflows, gate merges on them:

```bash
# Find what your workflows actually emit
gh run list --limit 5 --json name -q '.[] | .name' | sort -u
```

Then, in Claude Code, ask: "apply baseline protection with status checks test and lint, strict mode" (dev/git skill).

Or run the script with one `--check` per status check:

```bash
bash /path/to/craft/scripts/protect-baseline.sh --check "test" --check "lint" --strict
```

> **Warning:** Don't add a `--check` for a workflow that doesn't exist or hasn't run yet — GitHub will block all merges since the check never reports success.

---

## Step 8: Cleanup

If this was a tutorial repo you don't want to keep:

```bash
gh repo delete "$OWNER/$NAME" --yes
```

If you want to remove protection (e.g., before reverting to a different workflow):

In Claude Code, ask: "remove baseline protection from this repo" (dev/git skill).

Or run the script from the repo you want to protect:

```bash
bash /path/to/craft/scripts/protect-baseline.sh --remove
```

---

## What you've learned

- **Two complementary layers**: local hook (machine-level shield) + GitHub-side (remote-level shield)
- **PR-required is not approval-required**: 0 reviews still blocks direct pushes for non-admins
- **`--show` and `--dry-run`** let you inspect and preview before changing anything
- **Asking "unprotect" only affects the local hook** — to remove GitHub-side rules ask "remove baseline protection"

---

## Common follow-ups

| Goal | Command / Recipe |
|------|------------------|
| Apply this to many repos | [Bulk Branch Protection cookbook](../cookbook/common/bulk-branch-protection.md) |
| Audit which repos already have protection | See cookbook Step 3 |
| Quick-reference card | [REFCARD-PROTECT-BASELINE](../reference/REFCARD-PROTECT-BASELINE.md) |
| Understand the architecture | [Branch Protection Hooks](../architecture.md#5-branch-protection-hooks) |

---

## Troubleshooting

### "gh: command not found"

Install via Homebrew: `brew install gh && gh auth login`

### "Branch not found" on `--show`

The `--branch` value doesn't exist on GitHub. Leave `--branch` out and the script uses the repo's default branch. To see that branch, run `gh api repos/OWNER/NAME --jq .default_branch`.

### "Resource not accessible by integration"

Your `gh` CLI lacks the right scope. Re-authenticate with `gh auth refresh -s repo`.

### Status check name has spaces / special chars / commas

Use the **repeatable** `--check` flag, not comma-separated:

```bash
# Good
--check "test (ubuntu-latest, 3.12)" --check "lint"

# Bad — read as one check name
--check "test (ubuntu-latest, 3.12),lint"
```

---

## See Also

- [dev/git skill](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/SKILL.md) — protect-baseline, protect, and unprotect operations (folded from `/craft:git:*`, 2026-07 v4 consolidation)
- [REFCARD-PROTECT-BASELINE](../reference/REFCARD-PROTECT-BASELINE.md) — Quick reference
- [Bulk Branch Protection](../cookbook/common/bulk-branch-protection.md) — Apply to many repos at once
