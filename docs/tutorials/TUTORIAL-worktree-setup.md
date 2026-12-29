# Tutorial: Git Worktree Setup and Workflow

> **What you'll learn:** How to use git worktrees with craft's auto-setup feature for parallel development without branch switching.
>
> **Level:** Beginner to Intermediate
>
> **Time:** 15-20 minutes
>
> **Prerequisites:** Basic git knowledge (branches, commits, merges)

---

## What You'll Learn

1. What worktrees are and when to use them
2. How to set up worktrees for your project
3. How to create a worktree with auto-setup
4. What workflow files get created and why
5. How to complete and clean up after finishing
6. Real-world scenarios and troubleshooting

---

## Part 1: Understanding Worktrees

### What's a Worktree?

A worktree is a separate folder where a different branch is checked out. Instead of switching branches in one folder, each branch gets its own dedicated folder.

**Traditional workflow (branch switching):**

```
~/projects/craft/
  └── main branch (clean)
      Switch to feature/auth
      └── feature/auth branch (working)
          Stash changes
          Switch to fix/urgent-bug
          └── fix/urgent-bug branch
```

**Worktree workflow (no switching):**

```
~/projects/craft/
  └── main branch (always clean)

~/.git-worktrees/craft/
  ├── feature-auth/        ← feature/auth branch
  └── fix-urgent-bug/      ← fix/urgent-bug branch
```

### When to Use Worktrees

| Scenario | Without Worktree | With Worktree |
|----------|------------------|---------------|
| **Quick PR review** | Stash → switch → review → switch → unstash | Open worktree in separate terminal |
| **Urgent hotfix mid-feature** | Stash → switch → fix → switch → unstash | Create hotfix worktree, keep working |
| **Dev server running** | Stop server → switch → restart | Run server in worktree A, work in worktree B |
| **Claude Code sessions** | One session, one branch | Multiple sessions, multiple branches |

**TL;DR:** If you switch branches more than once a day, worktrees will save you hours.

---

## Part 2: First-Time Setup

### Step 2.1: Know Where Worktrees Go

There is nothing to set up. `git worktree add` creates the folder the first time you use it.

Craft's convention is one shared folder per project:

```text
~/.git-worktrees/<project>/feature-<name>/   ← branch feature/<name>
```

Your main repo stays where it is (e.g., `~/projects/dev-tools/craft`).

### Step 2.2: Verify Main Repo Branch

```bash
cd ~/projects/dev-tools/craft
git branch --show-current
# Should show: main
```

**IMPORTANT:** The main repo should always stay on `main` (or `dev` if that's your integration branch). Never do feature work in the main repo after setting up worktrees.

!!! tip "Branch Protection (v2.16.0)"
    Craft includes a `branch-guard.sh` PreToolUse hook that **automatically prevents** accidental edits on protected branches. With it enabled, `main` blocks all edits; on `dev`, new code files are allowed with a note that feature branches are the convention. Ask "protect" or "unprotect" (dev/git skill) to manage it.

---

## Part 3: Creating Your First Worktree

### Step 3.1: Create a Feature Worktree

```bash
cd ~/projects/dev-tools/craft
git worktree add ~/.git-worktrees/craft/feature-add-auth -b feature/add-auth dev
```

This creates the folder and the branch `feature/add-auth`, starting from `dev`.

**Or ask Claude:** "create a worktree for feature/add-auth". The `dev/git` skill shows a plan first:

```text
Worktree Setup Plan:
  Project: craft
  Action: create
  Branch: feature/add-auth
  Location: ~/.git-worktrees/craft/feature-add-auth
```

It then asks **"Proceed with this worktree setup?"** with four choices: Yes - Create worktree (Recommended), Change base branch, Change location, Cancel.

After you confirm, the skill creates the worktree and installs dependencies for your project type (for example, `npm install` when it finds `package.json`). With plain `git worktree add`, install them yourself.

!!! note "Branch from dev"
    The skill only creates worktrees from `dev`, never from `main`. If you are on `main`, it asks you to run `git checkout dev` first.

---

## Part 4: Auto-Setup and Scope Detection (NEW)

### Step 4.1: Scope Detection Prompt

When you create the worktree through the skill, it detects the scope from your branch name and offers to create workflow files. It asks before it creates any file.

**Scope Detection Rules:**

| Branch Pattern | Detected Scope | Offers to Create |
|----------------|---------------|--------------|
| `fix/*` | Small | Nothing |
| `feature/*` | Medium | ORCHESTRATE file |
| `v*` (release) | Release | ORCHESTRATE + SPEC |
| You choose "multi-phase" | Large | ORCHESTRATE + SPEC + `.STATUS` + `CLAUDE.md` |
| You choose "custom" | Custom | Asks what to create |

### Step 4.2: ORCHESTRATE File Creation

For `feature/add-auth`, accept the offer to create an ORCHESTRATE file. The skill writes `ORCHESTRATE-add-auth.md` in the worktree.

**Next steps:**

1. `cd ~/.git-worktrees/craft/feature-add-auth`
2. Review and customize `ORCHESTRATE-add-auth.md`
3. Start development

### Step 4.3: What an ORCHESTRATE File Can Look Like

A filled-in example:

```markdown
# Feature: Add Auth

**Status:** WIP
**Branch:** feature/add-auth
**Target:** Implement OAuth 2.0 authentication

## Overview

[Describe the feature and its purpose]

## Acceptance Criteria

- [ ] Users can sign in with OAuth 2.0
- [ ] Sessions persist across browser restarts
- [ ] Logout functionality works correctly
- [ ] Tests cover happy path and edge cases

## Implementation Phases

### Phase 1: Backend Routes (2 hours)
- [ ] Create `/auth/login` endpoint
- [ ] Create `/auth/logout` endpoint
- [ ] JWT token generation and validation

### Phase 2: Frontend Integration (3 hours)
- [ ] Login page UI
- [ ] Session management
- [ ] Protected route guards

### Phase 3: Testing (2 hours)
- [ ] Unit tests for auth endpoints
- [ ] Integration tests for OAuth flow
- [ ] E2E tests for user login/logout

## How to Start

1. Review this plan and adjust phases
2. Start with Phase 1
3. Check off items as you complete them
4. Run `/craft:check` before committing
5. Create PR when all acceptance criteria met

## Notes

[Add design decisions, dependencies, or blockers here]
```

**Why this is useful:**

- Gives you a structured starting point
- Breaks work into phases
- Tracks acceptance criteria
- Gives you material for the PR description

---

## Part 5: Working in the Worktree

### Step 5.1: Navigate to the Worktree

```bash
cd ~/.git-worktrees/craft/feature-add-auth
```

**Verify you're on the right branch:**

```bash
git branch --show-current
# Should show: feature/add-auth
```

### Step 5.2: Customize the ORCHESTRATE File

```bash
# Open in your editor
code ORCHESTRATE-add-auth.md  # VS Code
vim ORCHESTRATE-add-auth.md   # Vim
```

Fill in the details based on your feature requirements.

### Step 5.3: Start Development

```bash
# Start Claude Code session
claude

# Or work manually
git status
# Make changes to files
git add .
git commit -m "feat: add OAuth login endpoint"
```

### Step 5.4: Track Progress

As you work, check off items in `ORCHESTRATE-add-auth.md`:

```diff
### Phase 1: Backend Routes
- [x] Create `/auth/login` endpoint
- [x] Create `/auth/logout` endpoint
- [ ] JWT token generation and validation
```

---

## Part 6: Multi-Phase Projects

### Step 6.1: When to Use Multi-Phase Setup

For larger features, ask for a multi-phase project when you create the worktree:

> "Create a worktree for feature/v2.9.0 as a multi-phase project"

### Step 6.2: Files Created

The multi-phase choice creates or updates four files:

- `ORCHESTRATE-v2.9.0.md` — Task plan with phases
- `SPEC-v2.9.0-2026-01-29.md` — Requirements and design
- `.STATUS` — Gets an entry for the worktree
- `CLAUDE.md` — Gets a row for the worktree

**Example SPEC file:**

```markdown
# SPEC: v2.9.0 Release

**Created:** 2026-01-29
**Status:** Draft
**Branch:** feature/v2.9.0

## Requirements

### Functional Requirements
- FR1: [Requirement 1]
- FR2: [Requirement 2]

### Non-Functional Requirements
- NFR1: Performance targets
- NFR2: Security requirements

## Design Decisions

### Decision 1: [Topic]
**Options considered:** A, B, C
**Chosen:** B
**Rationale:** [Why B is best]

## Implementation Plan

See ORCHESTRATE-v2.9.0.md for detailed task breakdown.

## Testing Strategy

- Unit tests: [Scope]
- Integration tests: [Scope]
- E2E tests: [Scenarios]
```

---

## Part 7: Finishing and Cleanup

### Step 7.1: Pre-Finish Checklist

Before you finish the worktree, verify:

```bash
# 1. All changes committed
git status
# Should show: nothing to commit, working tree clean

# 2. Branch up to date with dev
git fetch origin dev
git rebase origin/dev

# 3. Tests pass (run this one in Claude Code)
/craft:check
```

### Step 7.2: Run Finish Workflow

Start Claude Code in the worktree and ask:

> "Finish this worktree"

The `dev/git` skill shows its plan, asks you to confirm, then does four things:

1. Runs your tests (it detects the test command from the project type)
2. Generates a changelog entry
3. Removes `ORCHESTRATE-*.md` files, which must not merge to `dev`
4. Opens a pull request to `dev` (or `main` if the repo has no `dev` branch)

To change that, say so in the request: "skip the tests", "make it a draft PR", or "target main".

### Step 7.3: Clean Up After Merge

After the PR is merged:

```bash
# Go back to main repo
cd ~/projects/dev-tools/craft

# Pull the merged changes
git checkout dev
git pull origin dev

# Remove the merged worktree
git worktree remove ~/.git-worktrees/craft/feature-add-auth

# Clear stale worktree references
git worktree prune

# Delete the local branch
git branch -d feature/add-auth
```

**Or ask Claude:** "clean up merged worktrees". The skill finds worktrees for merged branches and confirms each removal with you.

Check what is left:

```bash
git worktree list
```

---

## Part 8: Real-World Scenarios

### Scenario 1: Urgent Hotfix While Working on Feature

```bash
# You're working in feature worktree
cd ~/.git-worktrees/craft/feature-add-auth

# Urgent bug comes in
# Don't stash! Just create a new worktree:
cd ~/projects/dev-tools/craft
git worktree add ~/.git-worktrees/craft/fix-urgent-login-bug -b fix/urgent-login-bug dev

# Work on hotfix in separate folder
cd ~/.git-worktrees/craft/fix-urgent-login-bug
# Fix the bug, commit, create PR

# Go back to feature work
cd ~/.git-worktrees/craft/feature-add-auth
# Your work is exactly as you left it!
```

### Scenario 2: You Forgot to Create a Worktree

```bash
# You're on feature/add-auth in the main repo with uncommitted work
cd ~/projects/dev-tools/craft
git branch --show-current
# Oops: feature/add-auth (should be on main!)
```

**Ask Claude:** "move this branch to a worktree". The `dev/git` skill then:

1. Stashes your work, including untracked files
2. Switches the main repo to `main`
3. Creates a worktree for `feature/add-auth`
4. Restores your stashed work in the worktree
5. Installs dependencies

Your uncommitted files are now in `~/.git-worktrees/craft/feature-add-auth`, and the main repo is back on `main`.

### Scenario 3: Running Dev Servers in Parallel

```bash
# Create worktrees for frontend and backend work
git worktree add ~/.git-worktrees/craft/feature-frontend-redesign -b feature/frontend-redesign dev
git worktree add ~/.git-worktrees/craft/feature-api-v2 -b feature/api-v2 dev

# Terminal 1: Run frontend dev server
cd ~/.git-worktrees/craft/feature-frontend-redesign
npm run dev -- --port 3000

# Terminal 2: Run backend dev server
cd ~/.git-worktrees/craft/feature-api-v2
npm run dev -- --port 4000

# Terminal 3: Code changes
cd ~/.git-worktrees/craft/feature-frontend-redesign
claude  # Work on frontend while both servers run
```

---

## Part 9: Troubleshooting

### Issue: "Branch already exists"

```bash
# Error
fatal: a branch named 'feature/add-auth' already exists

# Solution: Use the existing branch (no -b)
git worktree add ~/.git-worktrees/craft/feature-add-auth feature/add-auth

# Or: Delete and recreate (this discards the branch's unmerged commits)
git branch -D feature/add-auth
git worktree add ~/.git-worktrees/craft/feature-add-auth -b feature/add-auth dev
```

### Issue: Dependencies Not Installed

```bash
# After creating worktree, dependencies are missing

# Solution: Install them in the worktree
cd ~/.git-worktrees/craft/feature-add-auth
npm install        # Node.js
pip install -e .   # Python
```

Or ask Claude: "install dependencies in this worktree".

### Issue: Can't Delete Worktree

```bash
# Error
fatal: '...' contains modified or untracked files, use --force to delete it

# Solution 1: Force remove (this discards the uncommitted changes)
git worktree remove ~/.git-worktrees/craft/feature-add-auth --force

# Solution 2: Commit or discard changes first
cd ~/.git-worktrees/craft/feature-add-auth
git status
git add . && git commit -m "WIP"
# Then remove
```

### Issue: Worktree Path Too Long (macOS)

```bash
# Path is too long for macOS
~/.git-worktrees/craft/feature-very-long-descriptive-branch-name/

# Solution: Use a shorter name
git worktree add ~/.git-worktrees/craft/feature-short-name -b feature/short-name dev
```

---

## After Brainstorm: Creating ORCHESTRATE Files

If you used `/craft:brainstorm` to plan a feature and captured a spec, `/craft:plan` can turn it into an ORCHESTRATE file and worktree:

### From Brainstorm to Worktree

```bash
# 1. Brainstorm produces a spec
/craft:brainstorm deep feat save "user notifications"
# → Writes a BRAINSTORM file and docs/specs/SPEC-<topic>-<date>.md

# 2. Create ORCHESTRATE + worktree from the spec
/craft:plan notifications
# → Finds the spec and offers /craft:grill first (you can decline)
# → Then asks: ORCHESTRATE + worktree, ORCHESTRATE only, modify, or cancel

# 3. Start working
cd ~/.git-worktrees/craft/feature-notifications
claude
# → "Read ORCHESTRATE-notifications.md and start Phase 1"
```

### What the ORCHESTRATE File Contains

The generated ORCHESTRATE file includes:

- **Objective** — pulled from spec summary
- **Phase breakdown** — with tasks, priorities, and effort estimates
- **Friction prevention** — reminders such as verifying the working directory and testing each phase
- **Acceptance criteria** — from the spec
- **Verification commands** — test and validation commands for the project
- **Session instructions** — how to start, what to read first, phase-by-phase guidance

### Without a Spec

If you don't have a spec, `/craft:plan` sends you to `/craft:brainstorm` to write one. Preview where it would send you first:

```bash
/craft:plan "caching" --dry-run
```

---

## Summary

You've learned:

- What worktrees are and when to use them (parallel development without branch switching)
- Where worktrees go (`~/.git-worktrees/<project>/`)
- How to create a worktree (`git worktree add`, or ask "create a worktree for feature/x")
- What scope detection does and what files it creates (ORCHESTRATE, SPEC, .STATUS, CLAUDE.md)
- How to work in a worktree (customize ORCHESTRATE, track progress)
- How to finish and clean up (ask "finish this worktree", then `git worktree remove` and `git worktree prune`)
- Real-world scenarios (hotfixes, forgot to create worktree, parallel dev servers)

---

## Next Steps

- **Full reference:** [Worktree reference](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md) — Full documentation
- **Quick reference:** [Git Worktree Refcard](../reference/REFCARD-GIT-WORKTREE.md) — Cheat sheet
- **Workflow guide:** [Git Feature Workflow](../workflows/git-feature-workflow.md) — Complete git workflow
- **Pattern guide:** [Interactive Commands Guide](../guide/interactive-commands.md) — How this pattern works
