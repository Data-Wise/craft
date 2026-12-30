# Tutorial: code:lint — Code Style and Quality Checks

By the end of this tutorial you will have:

- Run a lint check on your codebase
- Used modes to control depth
- Scoped the check to a subdirectory

**Prerequisites:** craft installed, project with a linter configured (ESLint, Ruff, RuboCop, etc.).

---

## Step 1: Run a Lint Check

```
/craft:code:lint
```

Detects your linter and runs it:

```
Code Lint — my-project
───────────────────────
Linter: ESLint (found .eslintrc.js)

Results:
  src/api/auth.ts:45:12  error    'token' is defined but never used  no-unused-vars
  src/utils/format.ts:8:1  warning  Unexpected console.log             no-console

2 problems (1 error, 1 warning)
```

---

## Step 2: Lint a Specific Path

```
/craft:code:lint --path src/api
/craft:code:lint --path src/utils/format.ts
```

---

## Step 3: Use Execution Modes

```
/craft:code:lint             # Default: quick style check (<10s)
/craft:code:lint debug       # All rules plus fix suggestions (<120s)
/craft:code:lint optimize    # Performance-focused rules (<180s)
/craft:code:lint release     # Comprehensive and strict (<300s)
```

**Release mode** is the right choice before cutting a version: it adds type and security checks.

---

## Step 4: Dry Run (Preview Only)

```
/craft:code:lint --dry-run
```

Shows which linter command would run and which files would be checked.

---

## Step 5: Auto-Fix

Pass `--fix` to `/craft:code:lint` to auto-fix issues where possible. `/craft:ci:local --fix` also applies `eslint --fix` (or equivalent) across the whole project. For targeted fixes, run the linter's fix mode directly.

---

## What's Next

- Add `code:lint` to your pre-push workflow via `/craft:check`
- Use `/craft:ci:local --only lint` for a lint-only CI mirror
- Use `release` mode before every `/release` run to catch warning debt
