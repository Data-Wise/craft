# Check Command Mastery Guide

> **Master the `/craft:check` command to prevent issues before they reach CI** — Learn when to use each mode, how to integrate with workflows, and troubleshooting strategies.

---

## Overview

The `/craft:check` command is your local pre-flight validation system. It detects your project type and runs the right combination of lint, test, and security checks **before** you commit, create a PR, or deploy.

**Core philosophy:** Catch issues locally in 10 seconds rather than waiting 5 minutes for CI to fail.

---

## Decision Framework

### When to Run Which Mode

```
Task: About to commit
├─ Quick commit (1-3 files changed)
│   → /craft:check
│   Time: ~8 seconds
│
├─ Medium commit (4-10 files changed)
│   → /craft:check --for commit
│   Time: ~15 seconds
│
└─ Large refactor (10+ files changed)
    → /craft:check thorough --for commit
    Time: ~40 seconds
```

```
Task: Creating a pull request
├─ Draft PR (work in progress)
│   → /craft:check --for pr
│   Time: ~25 seconds
│
└─ Final PR (ready for review)
    → /craft:check thorough --for pr
    Time: ~60 seconds
```

```
Task: Preparing a release
└─ Always use full validation
    → /craft:check thorough --for release
    Time: ~90 seconds (comprehensive)
```

### Mode Selection Quick Reference

| Scenario | Command | Why |
|----------|---------|-----|
| **Quick sanity check** | `/craft:check` | Fast validation (8-10s), catches obvious issues |
| **Before committing** | `/craft:check --for commit` | Prevents bad commits, checks git status + lint + tests |
| **Before creating PR** | `/craft:check --for pr` | Comprehensive, matches what CI will run |
| **Before releasing** | `/craft:check thorough --for release` | Full audit including security, docs, version sync |
| **Before deploying** | `/craft:check thorough --for deploy` | Release checks + environment validation |
| **CI simulation** | `/craft:ci:local` | Runs the local equivalents of your CI checks |

---

## Scenario Library

### Scenario 1: Pre-Commit — Fast Validation

**Workflow:**

```bash
# You've changed 3 files
git status
# modified: src/auth.py
# modified: tests/test_auth.py
# modified: docs/api.md

# Quick check before committing
/craft:check
```

**What runs (default mode):**

```
Pre-flight Check Plan:
  Project: myapp (Python)
  Mode: default
  Files changed: 3

  Checks to run:
  1. Git status (clean working tree?)
  2. Lint (ruff on 3 changed files)
  3. Tests (pytest --fail-fast)

? Run these pre-flight checks?
  › Yes - Run all (Recommended)

  [1/3] Git status... clean
  [2/3] Lint (3 files)... 0 issues
  [3/3] Tests... 47/47 passed

  Results: 3/3 checks passed
  Time: 8.2s
  Next steps: Ready to commit
```

**Time saved:** CI would take ~2 minutes. You found issues in 8 seconds.

### Scenario 2: Pre-PR — Comprehensive Without Externals

**Workflow:**

```bash
# Feature complete, ready to create PR
git log origin/dev..HEAD
# 7 commits since branching from dev

# Run PR checks
/craft:check --for pr
```

**What runs (PR context):**

```
Pre-flight Check Plan:
  Project: myapp (Python)
  Mode: default
  Context: pr (pre-PR validation)
  Branch: feature/add-auth (7 commits ahead of dev)

  Checks to run (8 for PR context):
  1. Git status (ahead of dev?)
  2. Lint (all files)
  3. Unit tests (full suite)
  4. Type check (mypy)
  5. Security advisory (pip-audit)
  6. Internal link validation
  7. Merge conflict detection
  8. Coverage threshold (80% minimum)

? Run these pre-flight checks?
  › Yes - Run all (Recommended)
    Skip lint (faster)
    Skip external links (faster)
    Dry run (show commands only)
```

**Execution:**

```
[1/8] Git status... 7 commits ahead of dev ✓
[2/8] Lint (all 47 files)... 0 issues ✓
[3/8] Unit tests... 152/152 passed ✓
[4/8] Type check... no type errors ✓
[5/8] Security... 0 vulnerabilities ✓
[6/8] Internal links... 47 links checked, 0 broken ✓
[7/8] Merge conflicts... none detected ✓
[8/8] Coverage... 85% (target: 80%) ✓

Results: 8/8 checks passed
Time: 24.7s
Issues: 0
Next steps: Create PR (gh pr create)
```

**Why this matters:** All PR checks passed locally. CI will pass on first try.

### Scenario 3: Pre-Release — Full Audit Mode

**Workflow:**

```bash
# Preparing v2.9.0 release
git checkout dev
git pull origin dev

# Full validation before release
/craft:check thorough --for release
```

**What runs (release context + thorough mode):**

```
Pre-flight Check Plan:
  Project: craft (Claude Plugin)
  Mode: thorough (comprehensive)
  Context: release (pre-release audit)
  Target version: v2.9.0

  Checks to run (13 for release context):
  1. Git status (clean + tagged?)
  2. Lint (all files, strict rules)
  3. Unit tests (full suite + coverage report)
  4. Integration tests
  5. Type check (strict mode)
  6. Security audit (full)
  7. Documentation validation
  8. Internal + external link validation
  9. Mermaid validation + health score gate
  10. Version sync audit (v2.9.0 across all files)
  11. Changelog entry exists
  12. Release notes present
  13. Tag existence check
```

**Execution with detailed output:**

```
[1/12] Git status...
  ✓ Working tree clean
  ✓ All changes committed
  ✓ Branch: dev (synced with origin)
  ⚠ Tag v2.9.0 does not exist yet

[2/12] Lint (153 files, strict)...
  ✓ Python: 0 issues (ruff --select ALL)
  ✓ Markdown: 0 issues (30 rules)
  ✓ YAML: 0 issues

[3/12] Unit tests (full + coverage)...
  ✓ 1432 tests passed
  ✓ Coverage: 92% (all modules > 80%)
  Report: htmlcov/index.html

[4/12] Integration tests...
  ✓ 38 integration tests passed
  ✓ End-to-end workflows validated

[5/12] Type check (strict)...
  ✓ mypy: no type errors
  ✓ strict mode enabled

[6/12] Security audit...
  ✓ pip-audit: 0 vulnerabilities
  ✓ No known CVEs in dependencies

[7/12] Documentation validation...
  ✓ All command docs present (48 commands)
  ✓ All help files valid YAML
  ✓ mkdocs builds without warnings

[8/12] Link validation (internal + external)...
  ✓ Internal: 847 links, 0 broken
  ⚠ External: 12 links, 2 unreachable (timeout)

[9/12] Version sync audit...
  ✓ CLAUDE.md: v2.9.0
  ✓ pyproject.toml: v2.9.0
  All 47 version references match ✓

[10/12] Changelog entry...
  ✓ CHANGELOG.md has ## [2.9.0] section
  ✓ Release date: 2026-01-29

[11/12] Release notes...
  ✓ docs/RELEASE-v2.9.0.md exists
  ✓ Contains features, fixes, documentation

[12/12] Tag check...
  ⚠ Tag v2.9.0 not found (run: git tag v2.9.0)

Results: 10/12 checks passed, 2 warnings
Time: 87.3s
Issues: 2 warnings (external links timeout, tag missing)

Warnings summary:
  • 2 external links unreachable (non-blocking)
  • Tag v2.9.0 not created yet

Next steps:
  1. Create release tag: git tag v2.9.0
  2. Push tag: git push origin v2.9.0
  3. Create GitHub release: gh release create v2.9.0
```

**Why this matters:** Every release criterion verified. No surprises during deployment.

### Scenario 4: CI Simulation — Match GitHub Actions

**Workflow:**

```bash
# Want to run your CI checks locally
/craft:ci:local
```

This detects your CI configuration (for example `.github/workflows/ci.yml`) and runs the equivalent checks locally: lint, types, tests, coverage, security, and docs.

**What it does differently from `/craft:check`:**

| Aspect | `/craft:check thorough --for pr` | `/craft:ci:local` |
|--------|--------------------------------|----------------------|
| Check set | Chosen by context (`--for`) and mode | Based on your CI configuration |
| Commands | Craft's validators plus your lint and test tools | Local equivalents of the CI checks |
| Extra options | `--dry-run`, `--context`, `--orch` | `--quick`, `--fix`, `--verbose`, `--only <check>`, `--dry-run` |

**When to use CI simulation:**

- CI is failing but local checks pass
- You want to run one CI check on its own (`--only tests`)
- Validating CI workflow changes

---

## Friction Detection (NEW in v2.22.0)

Version 2.22.0 introduces four structural health checks that surface low-signal friction before it becomes a blocker. These checks run automatically when you use `--for pr` or `--for release` contexts. They do not replace lint or tests — they catch the category of problems that lint and tests are blind to: version drift, stale doc references, hook conflicts, and CLAUDE.md decay.

### Version Consistency (`scripts/version-sync.sh`)

**What it does:**

Rather than requiring you to name a canonical version file, `version-sync.sh` uses convention-based source-of-truth (SOT) discovery. It inspects known locations in priority order and determines the authoritative version from whichever source is present:

```
SOT resolution order:
  1. .claude-plugin/plugin.json → version field
  2. plugin.json                → version field
  3. package.json               → version field
  4. pyproject.toml             → version line
  5. DESCRIPTION                → Version: line
  6. Cargo.toml                 → version line
```

Once the SOT version is established, it cross-checks four layers:

| Layer | What is checked |
|-------|-----------------|
| Other manifests | `version` in any manifest above that is not the SOT |
| CLAUDE.md | `Current Version:` line |
| Source constants | `__version__` or `VERSION` in Python, TypeScript, JavaScript, and Ruby files |
| Test expectations | Version constants such as `expected_version` in test files |

**Where it runs:** `/craft:check --for commit` runs a basic version check, and `--for release` runs the full audit. You can also run `./scripts/version-sync.sh` directly, or `./scripts/version-sync.sh --quiet` in a git hook when you only need the exit code.

### Stale Reference Scan (`scripts/stale-ref-scan.sh`)

**What it does:**

When files are renamed or moved, documentation that references the old path silently breaks. `stale-ref-scan.sh` uses `git diff --name-status` to detect renames in the current branch's diff and then greps all doc files for the old names:

```bash
# Internal logic (simplified)
git diff --name-status origin/dev...HEAD \
  | grep '^R' \
  | while read status old_name new_name; do
      grep -rnE "($old_name|$old_basename_without_extension)" docs/ README.md CLAUDE.md
    done
```

**Why it matters for `--for pr` context:**

A rename inside a PR is the highest-risk moment for stale references — the rename is visible in the diff but doc updates are easy to forget. The scan matches both the full old path and the bare file name without its extension (e.g., if `scripts/version-check.sh` becomes `scripts/version-sync.sh`, it also finds `version-check` alone).

**Example output when stale references are found:**

```
[stale-ref] Renamed: scripts/version-check.sh → scripts/version-sync.sh
  Stale references found in:
    docs/guide/check-command-mastery.md:312  (scripts/version-check.sh)
    docs/reference/REFCARD-INTERACTIVE-COMMANDS.md:47  (version-check.sh)

  Fix: Update the 2 references by hand
```

### Hook Conflict Audit (`scripts/hook-conflict-audit.sh`)

**What it does:**

Projects accumulate hooks over time from multiple sources: Craft's branch guard, Husky from npm toolchains, legacy hooks committed directly to `.git/hooks/`, and pre-commit framework configs. When hooks from different sources manage the same event (e.g., `pre-push`), they can conflict — one overwriting the other silently.

`hook-conflict-audit.sh` scans three locations and correlates what it finds:

```
Locations scanned:
  .githooks/       ← Craft-managed, committed to repo
  .husky/          ← Husky-managed, npm-based projects
  .git/hooks/      ← Directly installed (may be stale or overridden)
```

**What it looks for:**

| Hook | Pattern reported |
|------|------------------|
| Any hook | Branch protection rules |
| `pre-commit` | Strict linting that may reject auto-generated changes |
| `pre-push` | A test suite that may slow down or block the push |
| `commit-msg` | Commit message format enforcement |

It also reports Husky configuration in `package.json` and lint-staged config files.

With `--for pr` or `--for release`, a branch protection hook that blocks pushes counts as a conflict and the audit fails. Everything else is a warning.

### CLAUDE.md Health (`scripts/claude-md-health.sh`)

**What it does:**

`CLAUDE.md` is load-bearing context for Claude Code sessions. When it goes stale or grows too large, every session in the project starts with degraded context. The health check runs four targeted tests:

| Test | Threshold | Why it matters |
|------|-----------|----------------|
| Line count | Warning at > 200 lines | A long CLAUDE.md may be truncated in the system prompt |
| Version presence | Must contain a version reference | Sessions otherwise operate with wrong version assumptions |
| Count accuracy | Command count must match the files in `commands/` | Stale counts mislead Claude about project scope |
| Staleness detection | Warning when CLAUDE.md is more than 30 days older than the latest commit | Old instructions drift from the code |

---

### Scenario 5: Friction Detection — Pre-PR Check

**Workflow:**

```bash
# Feature branch complete, 9 commits since branching from dev
# Files changed include a script rename and a version bump
git log origin/dev..HEAD --oneline
# a3f91c2 feat: rename version-check.sh to version-sync.sh
# b7e204d feat: add stale-ref-scan.sh
# c12df44 feat: add hook-conflict-audit.sh
# d88a301 feat: add claude-md-health.sh
# ... 5 more commits

# Run pre-PR check with friction detection active
/craft:check --for pr
```

**What runs (PR context, v2.22.0+):**

```
Pre-flight Check Plan:
  Project: craft (Claude Plugin)
  Mode: default
  Context: pr (pre-PR validation)
  Branch: feature/insights-integration (9 commits ahead of dev)

  Checks to run (12 for PR context):
  1. Git status (ahead of dev?)
  2. Lint (all files)
  3. Unit tests (full suite)
  4. Type check
  5. Security advisory
  6. Internal link validation
  7. Merge conflict detection
  8. Coverage threshold (80% minimum)
  9. Version consistency    ← NEW in v2.22.0
  10. Stale reference scan  ← NEW in v2.22.0
  11. Hook conflict audit   ← NEW in v2.22.0
  12. CLAUDE.md health      ← NEW in v2.22.0

? Run these pre-flight checks?
  › Yes - Run all (Recommended)
```

**Execution:**

```
[1/12] Git status... 9 commits ahead of dev ✓
[2/12] Lint (all 54 files)... 0 issues ✓
[3/12] Unit tests... 1575/1575 passed ✓
[4/12] Type check... no type errors ✓
[5/12] Security... 0 vulnerabilities ✓
[6/12] Internal links... 851 links checked, 0 broken ✓
[7/12] Merge conflicts... none detected ✓
[8/12] Coverage... 91% (target: 80%) ✓

[9/12] Version consistency...
  SOT: .claude-plugin/plugin.json → v2.22.0
  ✓ CLAUDE.md: v2.22.0
  ✓ utils/version.py __version__: v2.22.0
  ⚠ tests/test_craft_plugin.py: found hardcoded "v2.22.0" at line 847
  PARTIAL PASS (1 warning)

[10/12] Stale reference scan...
  Renames detected in branch diff: 1
    scripts/version-check.sh → scripts/version-sync.sh
  Scanning docs for stale references...
  ❌ FAILED
    docs/guide/check-command-mastery.md:312  (scripts/version-check.sh)
    docs/reference/REFCARD-INTERACTIVE-COMMANDS.md:47  (version-check.sh)

[11/12] Hook conflict audit...
  Scanning .githooks/, .husky/, .git/hooks/...
  ✓ No hook conflicts detected

[12/12] CLAUDE.md health...
  ✓ Line count: 187 lines (under 200 limit)
  ✓ Version present: v2.22.0
  ⚠ Count accuracy: CLAUDE.md claims 47, found 48
  ✓ Staleness: updated within 1 day of latest commit

Results: 9/12 checks passed, 2 with warnings, 1 failure
Time: 31.4s

Issues requiring attention:
  ❌ [stale-ref] 2 doc files reference renamed script (scripts/version-check.sh)
  ⚠ [version] tests/test_craft_plugin.py has hardcoded v2.22.0 at line 847
  ⚠ [claude-md] Command count (47) does not match actual (48)

Suggested fixes:
  1. Update the 2 references by hand
  2. Update test expectation: tests/test_craft_plugin.py line 847
  3. Sync CLAUDE.md counts: ask "sync CLAUDE.md" (claude-md-lifecycle skill)

Next steps: Fix 1 failure and 2 warnings, then re-run /craft:check --for pr
```

**Why this matters:** The renamed script would have created a broken reference that passed lint, passed tests, and passed link validation (internal links check file targets, not script name strings in prose). The version drift in the test file would have caused a test regression on the next version bump. Both would have reached CI and required a second PR round-trip. The friction checks caught them in 31 seconds.

---

## Mode Combinations Deep Dive

### Understanding Mode × Context Matrix

The command has two dimensions:

1. **Mode** (depth of checks): `default` or `thorough`
2. **Context** (which checks run): `--for commit|pr|release|deploy`

**Combined effect:**

| Command | Lint Depth | Test Depth | Security | Links | Time |
|---------|-----------|-----------|---------|-------|------|
| `/craft:check` | Changed files | Fail-fast | Skip | Skip | ~8s |
| `/craft:check --for commit` | Changed files | Full suite | Skip | Skip | ~15s |
| `/craft:check --for pr` | All files | Full suite | Advisory | Internal | ~25s |
| `/craft:check thorough` | All files (strict) | Full + coverage | Skip | Skip | ~40s |
| `/craft:check thorough --for pr` | All files (strict) | Full + coverage | Full audit | Internal + external | ~60s |
| `/craft:check thorough --for release` | All files (strict) | Full + coverage + integration | Full audit | Internal + external | ~90s |

### Example: Same Project, Different Modes

**Project:** Python web app (152 tests, 47 files)

**Mode 1: Default (no flags)**

```
Checks: Git status, lint (3 changed files), tests (fail-fast)
Time: 8.2s
```

**Mode 2: --for commit**

```
Checks: Git status, lint (all 47 files), tests (full suite)
Time: 15.1s
```

**Mode 3: --for pr**

```
Checks: Git status, lint (all files), tests (full), types, security, links, merge
Time: 24.7s
```

**Mode 4: thorough --for pr**

```
Checks: All from --for pr, but with strict rules, coverage report, external links
Time: 61.4s
```

**Mode 5: thorough --for release**

```
Checks: All from thorough --for pr, plus integration tests, version sync, changelog, release notes
Time: 87.3s
```

---

## Performance vs Thoroughness Trade-Offs

### Time Budget Analysis

| Time Available | Recommended Mode | Coverage |
|---------------|-----------------|----------|
| **< 10 seconds** | `/craft:check` | Basic validation (git, lint changed, tests fail-fast) |
| **10-20 seconds** | `/craft:check --for commit` | Commit-ready (git, lint all, tests full) |
| **20-40 seconds** | `/craft:check --for pr` | PR-ready (+ types, security, links) |
| **40-70 seconds** | `/craft:check thorough --for pr` | PR-ready strict (+ coverage, external links) |
| **70-120 seconds** | `/craft:check thorough --for release` | Release-ready (+ integration, version sync, docs) |

### Parallelization Strategies

Some checks can run in parallel to save time:

**Sequential (current):**

```
[1] Git status → [2] Lint → [3] Tests → [4] Types → [5] Security
Total: 24s
```

**Parallel (if implemented):**

```
[1] Git status (2s)
[2] Lint (8s) ║ Tests (12s) ║ Types (6s)
[3] Security (3s)
Total: 15s (39% faster)
```

**Current workaround** — Run the checks in separate Claude Code sessions, one per terminal:

- Session 1: `/craft:code:lint`
- Session 2: `/craft:test`
- A plain terminal: your type checker, for example `mypy .`

---

## Integration Patterns

### Git Hooks Integration

#### Pre-Commit Hook

Have the hook call your project's own lint and test commands. Do not wrap `/craft:check` in a hook: the exit code of `claude -p` does not reflect the check results, so it cannot block a commit.

```bash
#!/bin/bash
# .git/hooks/pre-commit (example for a Python project)
echo "Running pre-commit checks..."

if ! ruff check . || ! pytest -x -q; then
  echo "❌ Pre-commit checks failed. Commit aborted."
  echo "Fix issues or use 'git commit --no-verify' to skip."
  exit 1
fi

echo "✅ Pre-commit checks passed."
exit 0
```

#### Mermaid Pre-Commit Hook

Craft's repository also has a dedicated mermaid pre-commit hook that validates diagram syntax in staged `.md` files:

```bash
# Configured in .pre-commit-config.yaml
# Runs: python3 scripts/mermaid-validate.py <files> --errors-only
# Only checks errors (leading-slash, lowercase-end) — fast, no MCP dependency
# Skips files without mermaid blocks (zero overhead)
```

This catches broken diagrams before they ship. See [Mermaid Authoring Guide](mermaid-authoring.md) for the full validation pipeline.

#### Pre-Push Hook

```bash
#!/bin/bash
# .git/hooks/pre-push (example for a Python project)
echo "Running pre-push checks..."

if ! ruff check . || ! mypy . || ! pytest; then
  echo "❌ Pre-push checks failed. Push aborted."
  exit 1
fi

echo "✅ Pre-push checks passed."
exit 0
```

Run `/craft:check --for pr` in Claude Code before you push for the full set of checks.

### CI/CD Pipeline Equivalents

Map local checks to CI jobs:

| Local Command | GitHub Actions Equivalent |
|--------------|---------------------------|
| `/craft:check --for commit` | `lint` and `test` jobs |
| `/craft:check --for pr` | Full `ci.yml` workflow |
| `/craft:check thorough --for release` | `ci.yml` (in craft's own repository, plus `scripts/pre-release-check.sh` run locally) |
| `/craft:ci:local` | Local equivalents of the `ci.yml` checks |

**Example workflow:** CI runs your project's own tools, not `/craft:check`.

```yaml
# .github/workflows/ci.yml
name: CI

on: [push, pull_request]

jobs:
  lint-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install tools
        run: pip install ruff pytest
      - name: Lint
        run: ruff check .
      - name: Test
        run: pytest
```

### Pre-Push Validation Workflow

**Daily development loop:**

```bash
# Morning: Start work
cd ~/.git-worktrees/project/feature-auth
claude

# Midday: Commit work in progress
git add .
git commit -m "wip: auth implementation"
# Pre-commit hook runs your lint and tests

# Afternoon: More commits
git add .
git commit -m "feat: complete OAuth flow"
# Pre-commit hook runs again

# End of day: Push to remote
git push origin feature-auth
# Pre-push hook runs your full checks
```

**Benefit:** Every push is validated. CI rarely fails.

---

## Troubleshooting Matrix

### Lint Failures → Auto-Fix Workflow

**Error:**

```
[2/3] Lint... ❌ FAILED
  src/auth.py:42:1: E501 line too long (92 > 88 characters)
  src/auth.py:67:5: F401 'os' imported but unused
  tests/test_auth.py:12:1: E302 expected 2 blank lines, found 1
```

**Solution:**

```bash
# Auto-fix formatting issues
/craft:code:lint --fix

# Re-run check
/craft:check
```

**Result:**

```
Auto-fixing lint issues...
  ✓ Formatted src/auth.py (line length fixed)
  ✓ Removed unused import 'os'
  ✓ Added blank line in tests/test_auth.py

[2/3] Lint... ✅ PASSED (0 issues)
```

### Test Failures → Debugging Strategy

**Error:**

```
[3/3] Tests... ❌ FAILED
  FAILED tests/test_auth.py::test_login_success - AssertionError
  152 passed, 1 failed
```

**Solution:**

```bash
# Run one test with verbose output
/craft:test debug --filter="test_login_success"

# Or run the full set of checks
/craft:check thorough
```

**Debug output shows:**

```
  Running: python3 -m pytest tests/ -v --tb=long --capture=no -k test_login_success

  ============================= test session starts ==============================
  collected 1 item

  tests/test_auth.py::test_login_success FAILED                            [100%]

  =================================== FAILURES ===================================
  _______________________________ test_login_success _____________________________

      def test_login_success():
          response = client.post("/auth/login", json={"username": "test"})
  >       assert response.status_code == 200
  E       AssertionError: assert 401 == 200

  tests/test_auth.py:45: AssertionError
```

**Now you can fix the issue with full context.**

### Link Validation → Ignore Patterns

**Error:**

```
[6/8] Internal links... ❌ FAILED
  docs/brainstorm/BRAINSTORM-feature.md → docs/specs/SPEC-feature.md (not found)
```

**Solution:**

Create `.linkcheck-ignore` to document expected broken links:

```markdown
# .linkcheck-ignore

### Brainstorm References
Files: `docs/brainstorm/*.md`
Targets: `docs/specs/*.md`
- Reason: Brainstorm files link to specs that may not exist yet
```

**Re-run:**

```bash
/craft:check --for pr

[6/8] Internal links...
  ✓ 846 links checked
  ⊘ 1 link ignored (expected broken - see .linkcheck-ignore)
  ✅ PASSED
```

### Version Sync → Update Strategy

**Error:**

```
[9/12] Version sync... ❌ FAILED
  CLAUDE.md: v2.8.1 (expected: v2.9.0)
  pyproject.toml: v2.8.1 (expected: v2.9.0)
```

**Solution:**

```bash
# Use docs:update to fix all version references
/craft:docs:update --category=version_refs

# Re-run check
/craft:check thorough --for release

[9/12] Version sync... ✅ PASSED
  All 47 version references match v2.9.0
```

---

## Advanced Usage

### Multi-Project Workflows

**Scenario:** Monorepo with multiple projects

```bash
# Check all projects in parallel, one Claude session each
for project in frontend backend services/*; do
  (cd "$project" && claude -p "/craft:check --for pr") &
done
wait
```

Read each session's output for the results; the exit code does not reflect them.

Or use the craft orchestrator from one session:

```bash
/craft:orch "run checks across all projects" optimize
```

---

## Summary

**Key takeaways:**

1. **Use `/craft:check`** for quick sanity checks (8s)
2. **Use `/craft:check --for commit`** before committing (15s)
3. **Use `/craft:check --for pr`** before creating PRs (25s)
4. **Use `/craft:check thorough --for release`** before releases (90s)
5. **Integrate with git hooks** for automatic validation
6. **Match your CI checks** with `/craft:ci:local` for debugging
7. **Auto-fix lint** with `/craft:code:lint --fix`
8. **Debug failures** with verbose test output

**Time investment:** 10-90 seconds locally vs 5-10 minutes waiting for CI.

**Success rate:** 95%+ CI passes on first try when using pre-PR checks.

---

## Next Steps

- **Command reference:** [/craft:check](../commands/check.md) — Full flag documentation
- **Auto-fix guide:** [Code Quality Commands](../commands/code.md) — Lint and fix workflows
- **Pattern guide:** [Interactive Commands](interactive-commands.md) — How the preview pattern works
- **Quick reference:** [Check Refcard](../reference/REFCARD-INTERACTIVE-COMMANDS.md) — Cheat sheet
