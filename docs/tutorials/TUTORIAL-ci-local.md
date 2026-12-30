# Tutorial: ci:local — Run CI Checks Locally

By the end of this tutorial you will have:

- Run the same checks CI runs, locally before pushing
- Used `--quick` mode for a fast pre-commit check
- Targeted specific check types with `--only`

**Prerequisites:** craft installed, local project with test/lint tooling.

---

## Step 1: Run a Full CI Mirror Locally

```
/craft:ci:local
```

Detects your CI configuration and runs the equivalent checks in sequence, stopping at the first failure:

```text
Running local CI checks...

[1/6] Lint           ✓ Pass (0 issues)
[2/6] Type check     ✓ Pass (0 errors)
[3/6] Tests          ✓ Pass (42/42)
[4/6] Coverage       ✓ Pass (87% > 80%)
[5/6] Security       ✓ Pass (0 critical)
[6/6] Docs           ✓ Pass (0 errors)

All checks passed! Safe to push.
```

---

## Step 2: Quick Mode (Skip Slow Checks)

For a faster pre-push check without coverage and security (lint, types, tests and docs still run):

```
/craft:ci:local --quick
```

---

## Step 3: Run Only Specific Checks

```
/craft:ci:local --only lint
/craft:ci:local --only test
/craft:ci:local --only security
```

Accepted values: `lint`, `test`, `coverage`, `security`, `types`, `docs`.

---

## Step 4: Auto-Fix Lint Issues

```
/craft:ci:local --fix
```

Adds `--fix` to the lint command. Review and stage the changes yourself.

---

## Step 5: Verbose Output

```
/craft:ci:local --verbose
```

Shows full output from each tool, not just summaries. Useful when a check fails and you need the detailed error.

---

## Step 6: Dry Run (Preview Only)

```
/craft:ci:local --dry-run
```

Shows which commands would run without executing them.

---

## What's Next

- Run before every `git push` to catch failures before CI does
- Use `/craft:check --for release` for the full pre-release validation suite
- See `/craft:ci:validate` to ensure your local checks match the CI workflow definition
