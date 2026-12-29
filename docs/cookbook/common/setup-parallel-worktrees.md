---
title: "Recipe: Setup Parallel Worktrees"
description: "Create isolated feature branches with an ORCHESTRATE plan to work from"
category: "cookbook"
level: "intermediate"
time_estimate: "8-10 minutes"
related:
  - https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md
  - ../../tutorials/TUTORIAL-worktree-setup.md
  - ../../reference/REFCARD-GIT-WORKTREE.md
---

# Recipe: Setup Parallel Worktrees

> **Note (2026-07 v4 consolidation):** `/craft:git:worktree` was folded into the `dev/git` skill — the command itself no longer exists. Ask in plain words (e.g. "create a worktree for feature/x") or run `git worktree` yourself. See [`skills/dev/git/references/worktree.md`](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md).

**Time:** 8-10 minutes
**Level:** Intermediate
**Prerequisites:** Git repository, feature to implement

## Problem

I want to work on a feature branch in isolation without switching branches in my main repository. I also want an orchestration file to plan my work.

## Solution

1. **Create the worktree**

   Ask Claude:

   ```text
   create a worktree for feature/user-authentication
   ```

   Or run Git yourself:

   ```bash
   git worktree add ~/.git-worktrees/craft/feature-user-authentication \
     -b feature/user-authentication dev
   ```

   **What happens when you ask:** the `dev/git` skill confirms the branch, base (`dev`), and location, creates the worktree, installs dependencies for your project type, and then offers to create the workflow files.

2. **Accept the ORCHESTRATE file**

   For a `feature/*` branch the skill offers `ORCHESTRATE-<name>.md`, a plan for the work. Nothing is written until you confirm. Plain `git worktree add` does not create it.

3. **Navigate to worktree**

   ```bash
   cd ~/.git-worktrees/craft/feature-user-authentication
   ```

4. **Review and customize the plan**

   Edit the ORCHESTRATE file to:
   - Adjust the phase breakdown
   - Add specific file paths for your project
   - Refine success criteria

5. **Start implementation**

   With your plan in place:

   ```bash
   # Option 1: Orchestrate the task (finds a matching ORCHESTRATE-*.md or SPEC-*.md)
   /craft:orch "add user authentication"

   # Option 2: Drive the work from the plan
   /craft:orch:drive

   # Option 3: Work phase by phase manually
   # Check off tasks as you complete them
   ```

6. **When feature is complete**

   ```bash
   # In worktree directory
   git push -u origin feature/user-authentication
   gh pr create --base dev

   # Then clean up worktree
   cd ~/projects/dev-tools/craft  # Back to main repo
   git worktree remove ~/.git-worktrees/craft/feature-user-authentication
   ```

## Explanation

### Workflow Files

After creating the worktree, the skill looks at the branch name and offers the matching files:

| Pattern | Scope | Files offered |
|---------|-------|---------------|
| `fix/*` | Small | None |
| `feature/*` | Medium | `ORCHESTRATE-<name>.md` |
| `v*` | Release | ORCHESTRATE + `SPEC-<name>-<date>.md` |
| You choose "multi-phase" | Large | ORCHESTRATE + SPEC, plus `.STATUS` and `CLAUDE.md` updates |

`ORCHESTRATE-*.md` is a working file for the feature branch. Remove it before the branch merges.

### Why Branch from `dev`

Feature branches start from `dev`, not `main`, so they merge back through the usual `feature/*` → `dev` → `main` flow.

## Variations

- **Create the worktree only:**

  Decline the workflow files when the skill offers them, or use plain `git worktree add`

- **Create worktree with custom location:**

  ```bash
  git worktree add ~/my-worktrees/my-feature -b feature/my-feature dev
  ```

  Uses custom directory instead of the default `~/.git-worktrees`

- **Use an existing branch:**

  ```bash
  git worktree add ~/.git-worktrees/craft/feature-my-feature feature/my-feature
  ```

  Leaves out `-b` because the branch already exists

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "No ORCHESTRATE file was created" | It is only offered for `feature/*` and `v*` branches and needs your confirmation; plain `git worktree add` never creates it |
| "Worktree location hard to remember" | Run `git worktree list` |
| "The plan doesn't match my project" | Edit it; the generated plan is a starting point |
| "How to use orchestrator with the ORCHESTRATE file?" | Inside the worktree, run `/craft:orch "<task>"` or `/craft:orch:drive` |

## Advanced Workflows

### Workflow 1: Parallel Feature Development

Work on 2 features simultaneously:

```bash
# Main repo stays on dev/main
cd ~/projects/dev-tools/craft

# Create first feature worktree
git worktree add ~/.git-worktrees/craft/feature-auth -b feature/auth dev

# Create second feature worktree
git worktree add ~/.git-worktrees/craft/feature-payments -b feature/payments dev

# Work on auth
cd ~/.git-worktrees/craft/feature-auth
# Start work

# Switch to payments (different terminal)
cd ~/.git-worktrees/craft/feature-payments
# Start work

# Both features in progress, no branch switching!
```

### Workflow 2: Experiment Without Disruption

Test a risky refactor:

```bash
git worktree add ~/.git-worktrees/craft/experiment-new-architecture -b experiment/new-architecture dev

# Work in experiment worktree
cd ~/.git-worktrees/craft/experiment-new-architecture

# If experiment succeeds: merge to dev
git push -u origin experiment/new-architecture
gh pr create --base dev

# If experiment fails: just delete worktree
cd ~/projects/dev-tools/craft
git worktree remove ~/.git-worktrees/craft/experiment-new-architecture --force
git branch -D experiment/new-architecture
# Main repo unaffected!
```

### Workflow 3: Review PR in Isolated Worktree

Review someone's PR without switching your main branch:

```bash
# Create worktree from PR branch
git fetch origin
git worktree add ~/.git-worktrees/craft/review-pr-123 -b review/pr-123 origin/feature/their-feature

cd ~/.git-worktrees/craft/review-pr-123
# Test their changes, run tests, review code

# When done, remove worktree
cd ~/projects/dev-tools/craft
git worktree remove ~/.git-worktrees/craft/review-pr-123
```

## Example: Complete Feature Workflow

```bash
# Step 1: Ask Claude to "create a worktree for feature/oauth"
# and accept the ORCHESTRATE file it offers

# Step 2: Navigate
cd ~/.git-worktrees/craft/feature-oauth

# Step 3: Review and customize the ORCHESTRATE file
# Edit the phase breakdown to match your project structure

# Step 4: Execute with orchestrator
/craft:orch "add OAuth login"

# Step 5: Review at the checkpoint after each wave

# Step 6: Complete and create PR
git push -u origin feature/oauth
gh pr create --base dev

# Step 7: Clean up after merge
cd ~/projects/dev-tools/craft
git worktree remove ~/.git-worktrees/craft/feature-oauth
git branch -d feature/oauth
```

## Related

- [Git Worktree Reference](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md) — Full reference
- [Worktree Setup Tutorial](../../tutorials/TUTORIAL-worktree-setup.md) — Complete tutorial
- [Git Worktree Quick Reference](../../reference/REFCARD-GIT-WORKTREE.md) — Quick reference
- [Advanced Worktree Patterns](../../guide/worktree-advanced-patterns.md) — Complex scenarios
- [Orchestrate Command](../../commands/orch.md) — Using orchestrator with ORCHESTRATE.md
