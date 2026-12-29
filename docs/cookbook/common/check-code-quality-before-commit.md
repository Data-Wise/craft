---
title: "Recipe: Check Code Quality Before Commit"
description: "Run pre-commit checks to catch issues before they reach the repository"
category: "cookbook"
level: "beginner"
time_estimate: "2 minutes"
related:
  - ../../commands/check.md
  - ../../commands/code.md
  - ../../commands/smart.md
---

# Recipe: Check Code Quality Before Commit

**Time:** 2 minutes
**Level:** Beginner
**Prerequisites:** None (works with any project type)

## Problem

I want to check code quality, run tests, and validate my changes before committing to avoid pushing broken code.

## Solution

1. **Preview what will be checked (v2.9.0 - optional)**

   ```bash
   /craft:check --dry-run
   ```

   Why: Shows you the checklist without running, so you know what to expect

   **Example output:**

   ```text
   Pre-flight Check Plan:
     Project: my-project (Python)
     Mode: default
     Branch: feature/my-change
     Guard: <protection-status>
     Context: general

     Checks to run:
     1. Lint (ruff)
     2. Tests (pytest)
     3. Git status (git)
   ```

2. **Run validation checks**

   ```bash
   /craft:check
   ```

   **What happens (v2.9.0 "Show Steps First" pattern):**

   - Shows you the plan (same as --dry-run)
   - Asks: "Run these pre-flight checks?"
   - You run them all, skip lint, skip external links, or do a dry run
   - Runs the checks you chose

   Why: Gives you control and visibility before running

3. **Review results**
   - Green checkmarks = all good
   - Yellow warnings = should fix but not blocking
   - Red errors = must fix before committing

4. **Fix any issues**
   - Address errors and warnings shown in output
   - Re-run `/craft:check` to verify fixes

5. **Commit with confidence**

   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

   Why: Your code has passed all quality checks

## Explanation

`/craft:check` is a universal pre-flight validator that runs appropriate checks based on your project type:

**For all projects:**

- Git status check
- Documentation checks (if docs changed)

**For Node.js projects:**

- `npm run lint` or `eslint` checks code style
- `npm test` runs unit tests

**For Python projects:**

- `ruff` checks code style
- `pytest` runs tests
- `mypy` type checking (if configured)

**For R packages:**

- `R CMD check` validates package structure
- `lintr` checks code style

**For Quarto/Markdown projects:**

- Link validation (no broken internal links)
- Markdown linting

The command is smart about what to run and fails fast if critical issues are found.

## Variations

- **Preview without running (v2.9.0):**

  ```bash
  /craft:check --dry-run
  ```

  Use when you want to see what will be checked without actually running

- **Thorough validation before PR (v2.9.0):**

  ```bash
  /craft:check thorough
  ```

  Runs full lint, type, security, and docs checks

- **Skip slow checks:**

  Run `/craft:check`, then choose "Skip lint (faster)" or "Skip external links (faster)" at the confirmation prompt

- **Run only lint checks:**

  ```bash
  /craft:code:lint
  ```

  Use when you only want to check code style without running tests

- **Run only tests:**

  ```bash
  /craft:test
  ```

  Use when you want to run tests without linting

- **Release checks:**

  ```bash
  /craft:check --for release
  ```

  Runs the strictest check set (use before releases)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Linter not found" | Install project-specific linter (eslint, ruff, lintr) |
| "Tests failed" | Fix failing tests before committing; use `/craft:test` to run tests only |
| "Broken links detected" | Fix or remove broken links; use `/folio:docs:check` for a detailed link report |
| "Command runs too slowly" | Use plain `/craft:check` (not `thorough`), or choose "Skip lint (faster)" at the prompt |
| "Check passes but CI fails" | CI might run additional checks; use `/craft:ci:local` to match CI environment |
| "Working directory not clean" | Commit or stash changes, then re-run `/craft:check` |

## Related

- [Check Command Reference](../../commands/check.md) — Full documentation
- [Code Commands](../../commands/code.md) — Lint, test-gen
- [Smart Commands](../../commands/smart.md) — do, check, help overview
- [Automate Release Workflow](automate-release-workflow.md) — Set up CI automation
