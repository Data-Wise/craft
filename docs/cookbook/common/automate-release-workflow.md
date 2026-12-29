---
title: "Recipe: Automate Release Workflow"
description: "Set up GitHub Actions CI to automate testing before deployment"
category: "cookbook"
level: "intermediate"
time_estimate: "10 minutes"
related:
  - ../../commands/ci/generate.md
  - ../../commands/git.md
  - ../../commands/code.md
---

# Recipe: Automate Release Workflow

**Time:** 10 minutes
**Level:** Intermediate
**Prerequisites:** GitHub repository, tests written

## Problem

I want to automate testing and validation before deployment so broken code never reaches production.

## Solution

1. **Detect project setup**

   ```bash
   /craft:ci:detect
   ```

   Why: Analyzes your project to identify build tools, test frameworks, and CI requirements

2. **Generate CI workflow**

   ```bash
   /craft:ci:generate
   ```

   Why: Creates a GitHub Actions workflow tailored to your project type

3. **Review generated workflow**
   - Open `.github/workflows/ci.yml`
   - Verify jobs match your requirements
   - Customize triggers if needed (branches, pull requests)

4. **Test locally before committing**

   ```bash
   /craft:ci:local
   ```

   Why: Runs the same checks that will run in CI, catching issues before pushing

5. **Commit and push**

   ```bash
   git add .github/workflows/ci.yml
   git commit -m "ci: add GitHub Actions workflow"
   git push
   ```

   Why: Activates the CI workflow on your repository

6. **Verify CI runs**
   - Create a pull request or push to main
   - Check Actions tab on GitHub
   - Verify all checks pass

## Explanation

`/craft:ci:generate` creates a customized GitHub Actions workflow based on your project:

**For Node.js projects:**

- `npm ci` installs dependencies
- `npm test` runs tests
- `npm run lint` checks code quality (if the script exists)
- Matrix testing across Node versions (18, 20, 22)

**For Python projects:**

- `uv sync`, `poetry install` or `pip install` installs dependencies
- `pytest` runs tests
- `ruff` checks code style (uv projects)
- Matrix testing across Python versions (3.10, 3.11, 3.12)

**For R packages:**

- `R CMD check` validates the package
- Matrix testing across R versions and operating systems

**Common features across project types:**

- Push and pull request checks
- Optional CI badge for the README

The workflow runs on:

- Every push to `main` or `dev` branches
- Pull requests to `main`

## Variations

- **Run checks locally without generating workflow:**

  ```bash
  /craft:ci:local
  ```

  Use during development to catch issues early

- **Validate existing workflow:**

  ```bash
  /craft:ci:validate
  ```

  Use to check if your current CI workflow follows best practices

- **Add custom triggers:**

  Edit the `on:` block of the generated `.github/workflows/ci.yml`, for example to add a nightly `schedule`

- **Multi-language projects:**

  ```bash
  /craft:ci:detect
  # Review detected languages
  /craft:ci:generate python
  ```

  Each run uses one template. Give a second language its own file with `--output`:

  ```bash
  /craft:ci:generate node --output .github/workflows/node.yml
  ```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "No test framework detected" | Install a test framework (pytest, jest, testthat) and retry |
| "CI workflow already exists" | Use `/craft:ci:validate` to check existing workflow, or backup and regenerate |
| "Tests pass locally but fail in CI" | Run `/craft:ci:local` to reproduce CI environment locally |
| "Dependency installation fails" | Check that `package.json`/`requirements.txt`/`DESCRIPTION` lists all dependencies |
| "Matrix builds taking too long" | Reduce matrix versions in `.github/workflows/ci.yml` |
| "Workflow not triggering" | Verify `.github/workflows/ci.yml` is committed and pushed to default branch |

## Related

- [CI Generate Command](../../commands/ci/generate.md) — Full command reference
- [Git & CI Commands](../../commands/git.md) — Branch, sync, and CI workflows
- [Code Commands](../../commands/code.md) — Lint, test-gen; run CI locally with `/craft:ci:local`
- [GitHub Actions Documentation](https://docs.github.com/en/actions) — Official GitHub docs
