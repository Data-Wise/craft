---
title: "Tutorial: Pre-Flight Checks with /craft:check"
description: "Beginner-friendly step-by-step guide to validating code before commits"
category: "tutorial"
level: "beginner"
time_estimate: "10 minutes"
version: "2.9.0"
related:
  - ../commands/check.md
  - ../guide/check-command-mastery.md
  - ../reference/REFCARD-CHECK.md
  - ../cookbook/common/check-code-quality-before-commit.md
---

# Tutorial: Pre-Flight Checks with /craft:check

**Level:** Beginner
**Time:** 10 minutes
**Prerequisites:** Craft plugin installed
**Version:** 2.9.0+ (includes "Show Steps First" pattern)

## What You'll Learn

By the end of this tutorial, you'll know how to:

1. Run pre-flight checks before committing
2. Understand the check output
3. Use different modes (default vs thorough)
4. Answer the prompt that lets you skip lint or link checks
5. Troubleshoot common failures

## Overview

`/craft:check` is your safety net before committing code. It runs appropriate validation checks for your project type and tells you if something's wrong **before** you push broken code.

**Think of it as:**

- ✈️ Pre-flight checklist for pilots
- 🏥 Pre-surgery checklist for doctors
- ✅ Pre-commit checklist for developers

## Step 1: Your First Check

Let's start with the simplest usage.

**Run this command:**

```bash
/craft:check
```

**What happens (v2.9.0 "Show Steps First"):**

The command shows its plan before it runs anything. The checks depend on your project:

```text
Pre-flight Check Plan:
  Project: my-app (Python)
  Mode: default
  Branch: feature/new-auth
  Guard: <protection-status>
  Context: general

  Checks to run:
  1. Lint (ruff)
  2. Tests (pytest)
  3. Git status (git)
```

**What you see:**

- **Mode:** Which mode is running (default = quick checks)
- **Branch and Guard:** Where you are, and whether the branch is protected
- **Checks to run:** What will be checked, and with which tool

**Your options:** the command then asks "Run these pre-flight checks?"

- **Yes - Run all (Recommended)** — Run every check in the plan
- **Skip lint (faster)** — Run everything except linting
- **Skip external links (faster)** — Run everything except external link validation
- **Dry run (show commands only)** — Show the exact commands without running them

**Try it:** Choose **Yes - Run all**.

## Step 2: Understanding the Output

After running, you'll see results like this:

### ✅ Successful Check

```text
  [1/3] Lint... ✅ passed (0 issues)
  [2/3] Tests... ✅ passed (0 issues)
  [3/3] Git status... ✅ passed (0 issues)

  Results: 3/3 checks passed
  Issues: 0 warnings, 0 errors
  Next steps: Ready to commit
```

**What this means:**

- ✅ Green checkmarks = everything passed
- Ready to commit safely

**What to do next:**

```bash
git add .
git commit -m "feat: add new feature"
git push
```

### ❌ Failed Check

```text
  [1/3] Lint... ❌ failed (1 errors)
  [2/3] Tests... ❌ failed (1 errors)
  [3/3] Git status... ✅ passed (0 issues)

  Results: 1/3 checks passed
  Issues: 0 warnings, 2 errors
  Next steps: Fix the errors, then run /craft:check again
```

**What this means:**

- ❌ Red X = something failed
- 2 errors found (1 markdown issue, 1 test failure)
- **DO NOT commit** until fixed

**What to do:**

1. **Fix the markdown issue:**
   - See which file failed: check output
   - Run auto-fix: `npx markdownlint-cli2 --fix "**/*.md"`

2. **Fix the test failure:**
   - Open the failing test named in the output
   - Fix the assertion or the code being tested

3. **Re-run check:**

   ```bash
   /craft:check
   ```

4. **Commit only when all checks pass**

## Step 3: Preview Mode (Dry Run)

Want to see what will be checked **without** actually running it?

**Use dry-run mode:**

```bash
/craft:check --dry-run
```

It shows the same check plan as Step 1, and runs no checks.

**When to use:**

- First time using `/craft:check` (learn what it does)
- Checking what mode will do
- Planning your commit workflow

## Step 4: Mode Selection

There are 2 modes available:

### Default Mode (Fast)

```bash
/craft:check
# or explicitly:
/craft:check --mode=default
```

**What it checks:**

- ✓ Linting
- ✓ Tests
- ✓ Git status
- ✓ Docs (if they changed)

It targets under 30 seconds and prints a summary.

**Use for:** Before every commit

### Thorough Mode (Comprehensive)

```bash
/craft:check --mode=thorough
```

**What it checks:**

- ✓ Full lint
- ✓ Type checks
- ✓ Security checks
- ✓ Docs sweep

It targets under 3 minutes.

**Use for:**

- Before creating PR
- Before merging to main
- Before releases
- After major refactoring

### Mode Comparison

| Feature | Default | Thorough |
|---------|---------|----------|
| Target time | Under 30s | Under 3 min |
| Extra checks | None | Types, security, docs sweep |
| **Use case** | **Every commit** | **PR/Release** |

### Say What You Are Preparing For

Use `--for` to pick the checks for a specific goal:

```bash
/craft:check --for commit     # Fast lint, tests, version check, secrets scan
/craft:check --for pr         # Full lint and tests, coverage, internal links
/craft:check --for release    # Strictest checks
/craft:check --for deploy     # Before deploying a docs site
```

## Step 5: Skipping Checks

After showing the plan, `/craft:check` asks "Run these pre-flight checks?":

- **Yes - Run all (Recommended)**
- **Skip lint (faster)**
- **Skip external links (faster)**
- **Dry run (show commands only)**

There is no skip-tests choice.

### Run One Check on Its Own

To run a single check, use its own command:

| Command | Runs |
|---------|------|
| `/craft:test` | Tests |
| `/craft:code:lint` | Code linting |
| `/craft:code:deps-audit` | Dependency security audit |
| `/folio:docs:lint` | Markdown linting (folio plugin) |

⚠️ **Warning:** Only skip checks when you're **certain** they're not needed. When in doubt, run all checks.

## Step 6: Common Scenarios

### Scenario 1: Quick Commit

```bash
# Make some changes
echo "# New Section" >> README.md

# Check
/craft:check

# If passes, commit
git add README.md
git commit -m "docs: add new section to README"
git push
```

### Scenario 2: Before PR

```bash
# Feature complete, ready for review
git checkout feature/new-auth

# Run thorough check
/craft:check --mode=thorough

# If passes, create PR
gh pr create --base dev --title "Add JWT authentication"
```

### Scenario 3: Docs-Only Change

```bash
# Updated tutorials
git status
# modified: docs/tutorials/new-tutorial.md

# Check (or use /folio:docs:lint with the folio plugin)
/craft:check

# Commit
git add docs/
git commit -m "docs: add new tutorial"
git push
```

## Step 7: Troubleshooting

### Issue 1: "Markdown lint failed"

**Error:**

```text
docs/guide.md:15:1 MD022 Headings should be surrounded by blank lines
```

**Solution:**

```bash
# Auto-fix markdown issues
npx markdownlint-cli2 --fix "docs/guide.md"

# Re-run check
/craft:check
```

### Issue 2: "Tests failed"

**Error:**

```text
test_api_auth: Expected 200, got 401
```

**Solution:**

1. Open the test file
2. Look at the failing test
3. Fix either:
   - The test (if test is wrong)
   - The code (if code is wrong)
4. Re-run: `/craft:check`

### Issue 3: "Coverage below threshold"

**Error:**

```text
❌ Coverage is below the threshold
```

**Solution:**

```bash
# Add tests for uncovered code
# Then re-run
/craft:check --for pr
```

### Issue 4: "Check takes too long"

**Problem:** Thorough mode takes too long

**Solutions:**

```bash
# Option 1: Use default mode for quick feedback
/craft:check

# Option 2: Choose "Skip lint" or "Skip external links" at the prompt
/craft:check --mode=thorough

# Option 3: Run only one check
/craft:test              # Just tests
/folio:docs:check        # Link validation (folio plugin)
```

## Step 8: Best Practices

### ✅ DO

- **Run `/craft:check` before every commit**
- **Use default mode for commits, thorough for PRs**
- **Fix all errors before committing**
- **Read the error messages** (they tell you what's wrong)
- **Re-run after fixing issues**

### ❌ DON'T

- **Skip checks to save time** (you'll regret it later)
- **Commit when checks fail** (breaks the build)
- **Ignore warnings** (they often become errors)
- **Choose a skip option unless you're sure** (easy to miss issues)

### Workflow Integration

**Good workflow:**

```bash
# 1. Make changes
<edit files>

# 2. Check
/craft:check

# 3. If fails, fix and repeat
<fix issues>
/craft:check

# 4. When passes, commit
git add .
git commit -m "message"
git push
```

**Bad workflow:**

```bash
# ❌ Don't do this
git add .
git commit -m "message"
git push
# <build breaks, CI fails, teammates angry>
```

## Step 9: Interactive Practice

Try these exercises to build muscle memory:

### Exercise 1: First Check

```bash
# Run your first check
/craft:check

# Questions:
# - What mode ran?
# - How long did it take?
# - Did it pass?
```

### Exercise 2: Dry Run

```bash
# See the plan without running
/craft:check --dry-run

# Questions:
# - How many checks would run?
# - Which tool does each one use?
```

### Exercise 3: Mode Comparison

```bash
# Run both modes
/craft:check --mode=default
/craft:check --mode=thorough --dry-run

# Questions:
# - What's the time difference?
# - What extra checks does thorough include?
```

### Exercise 4: Skip Practice

```bash
# Choose "Skip lint (faster)" at the prompt
/craft:check

# Questions:
# - Did it run faster?
# - What still ran?
# - When would you use this?
```

## Step 10: Next Steps

You now know how to use `/craft:check`! Here's what to learn next:

### Immediate Next Steps

1. **Add to workflow:** Run `/craft:check` before your next commit
2. **Set up automation:** Add pre-commit hook (optional)
3. **Explore modes:** Try thorough mode before your next PR

### Further Learning

- **Command mastery:** [Check Command Mastery Guide](../guide/check-command-mastery.md)
- **Quick reference:** [Check Command Reference](../reference/REFCARD-CHECK.md)
- **Cookbook recipe:** [Check Before Commit](../cookbook/common/check-code-quality-before-commit.md)
- **All commands:** [Commands Overview](../commands/overview.md)

### Advanced Topics

- **Custom validators:** Add project-specific checks
- **CI simulation:** Run your CI checks locally with `/craft:ci:local`
- **Auto-fix:** Fix common failures with `/craft:ci:fix`

## Quick Reference Card

### Essential Commands

```bash
# Basic usage
/craft:check                     # Run default mode

# Preview mode
/craft:check --dry-run           # Show plan without running

# Mode selection
/craft:check --mode=default      # Fast
/craft:check --mode=thorough     # Comprehensive

# Pick checks by goal
/craft:check --for pr            # Checks for opening a PR
```

### Decision Tree

```
Before committing?
  → /craft:check

Before PR?
  → /craft:check --mode=thorough

Docs only?
  → /craft:check  (or /folio:docs:lint)

Want to preview?
  → /craft:check --dry-run
```

### Troubleshooting Cheat Sheet

| Error | Solution |
|-------|----------|
| Markdown lint failed | `npx markdownlint-cli2 --fix "**/*.md"` |
| Tests failed | Fix the test or code, re-run check |
| Coverage too low | Add more tests |
| Checks too slow | Use default mode, or choose a skip option at the prompt |

---

**Congratulations!** You've completed the `/craft:check` beginner tutorial. You're now ready to validate your code before committing.

**Time to complete:** ~10 minutes
**Commands learned:** 5
**Next tutorial:** [Smart Routing with /craft:do](smart-routing-tutorial.md)

---

**Last Updated:** 2026-01-29 (v2.9.0)
**Tutorial Version:** 1.0
**Prerequisites:** Craft v2.9.0+
