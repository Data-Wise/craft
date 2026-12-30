---
title: "Troubleshooting: Worktree Won't Create"
description: "Fix errors when creating a new Git worktree fails"
category: "cookbook"
level: "beginner"
time_estimate: "3 minutes"
related:
  - https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md
  - ../../guide/worktree-advanced-patterns.md
---

# Troubleshooting: Worktree Won't Create

> **Note (2026-07 v4 consolidation):** `/craft:git:worktree` was folded into the `dev/git` skill — the command itself no longer exists. Ask in plain words instead (e.g. "create a worktree for feature/x"), or run `git worktree` yourself as shown below. See [`skills/dev/git/references/worktree.md`](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md).

**Level:** Beginner

## Problem

Asking Claude to "create a worktree for `feature/<name>`", or running `git worktree add`, fails instead of creating a new worktree:

```
fatal: a branch named 'feature/docs-revamp' already exists
```

or

```
fatal: '/Users/you/.git-worktrees/craft/feature-docs-revamp' already exists
```

## Common Causes & Solutions

### 1. Branch Already Exists

**Issue:** A local branch with the same name exists from a previous worktree.

**Solution:**

```bash
git branch --list 'feature/*'

# Option 1: use the existing branch (no -b)
git worktree add ~/.git-worktrees/craft/feature-docs-revamp feature/docs-revamp

# Option 2: delete the old branch and start fresh
git branch -d feature/docs-revamp   # safe if already merged
git worktree add ~/.git-worktrees/craft/feature-docs-revamp -b feature/docs-revamp dev
```

**Why:** `-b` creates a new branch, and Git refuses when a branch with that name already exists.

### 2. Directory Path Conflict

**Issue:** The target directory exists on disk even though no worktree is registered.

**Solution:**

```bash
rm -rf ~/.git-worktrees/craft/feature-docs-revamp
git worktree prune
git worktree add ~/.git-worktrees/craft/feature-docs-revamp -b feature/docs-revamp dev
```

**Why:** `git worktree prune` cleans internal references but does not delete orphaned directories.

### 3. Wrong or Outdated Base Branch

**Issue:** The worktree was created from `main` or from an outdated `dev`.

**Solution:** Refresh `dev`, then name it as the base. You don't need to check it out:

```bash
git fetch origin
git worktree add ~/.git-worktrees/craft/feature-docs-revamp -b feature/docs-revamp origin/dev
```

**Why:** Craft requires `main <- dev <- feature/*`. Branching from `main` or another feature branch breaks the integration flow.

## Verification Steps

```bash
git worktree list
cd ~/.git-worktrees/craft/feature-docs-revamp
git branch --show-current
# Expected: feature/docs-revamp
```

## Related

- [Worktree Reference](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md) -- Full documentation
- [Worktree Advanced Patterns](../../guide/worktree-advanced-patterns.md) -- Multi-worktree management
- [Git Worktree Quick Reference](../../reference/REFCARD-GIT-WORKTREE.md) -- Cheat sheet
