# Quick Reference: /craft:check

**One command for all pre-flight validation** - Two modes, four contexts, comprehensive checks, ADHD-friendly output.

**Version:** 2.22.0 | **Status:** Production Ready | **NEW:** Friction detection (version sync, stale refs, hook audit, CLAUDE.md health)

---

## Quick Start

```bash
# Most common usage
/craft:check                    # Default mode, fast checks (<30s)
/craft:check thorough           # Thorough mode, full validation (<180s)

# Say what you are preparing for
/craft:check --for commit       # Before a commit
/craft:check --for pr           # Before a PR
/craft:check --for release      # Before a release
/craft:check --for deploy       # Before a deploy

# Preview what would run
/craft:check --dry-run          # Show the checks without running them
```

---

## Decision Tree: Which Command?

```text
┌─ What are you about to do? ────────────────────────────┐
│                                                         │
│  Quick commit?                                          │
│    └─> /craft:check --for commit                       │
│                                                         │
│  Create PR?                                             │
│    └─> /craft:check --for pr                           │
│                                                         │
│  Prepare release?                                       │
│    └─> /craft:check --for release                      │
│                                                         │
│  Not sure what it will check?                           │
│    └─> /craft:check --dry-run                          │
│                                                         │
│  Want to run your CI checks locally?                    │
│    └─> /craft:ci:local                                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## Mode Comparison

The mode is a plain argument: `/craft:check thorough`.

| Mode | Budget | Behavior |
| ---- | ------ | -------- |
| **default** | <30s | Fast path, stops at the first failure, summary output |
| **thorough** | <180s | Full lint, types, security, and docs sweep |

## Context Comparison

`--for` picks the set of checks. The mode sets how deep they go.

| Context | Adds |
| ------- | ---- |
| `--for commit` | Fast lint on changed files, fail-fast tests, basic version sync, secrets scan |
| `--for pr` | Full lint, full test suite, coverage 80% or more, internal links, merge conflicts, stale references, hook conflicts, CLAUDE.md health |
| `--for release` | Strict lint, all tests, coverage 90% or more, all links, version audit (drift fails the check), security audit, badge URLs, formula description |
| `--for deploy` | Same as `release` without the formula description, plus a check that the tag exists |

With no `--for`, the check runs lint, tests, git status, and docs if they changed.

---

## "Show Steps First" Pattern (NEW v2.9.0)

Before running any checks, `/craft:check` shows you the plan:

```text
Pre-flight Check Plan:
  Project: <project-name> (<project-type>)
  Mode: <mode>
  Branch: <current-branch>
  Guard: <protection-status>
  Context: <for-value or "general">

  Checks to run:
  1. <check-name> (<tool>)
  2. <check-name> (<tool>)
  ...
```

**You can then choose:**

- Yes - Run all (Recommended)
- Skip lint (faster)
- Skip external links (faster)
- Dry run (show commands only)

---

## Common Scenarios

### Scenario 1: Before Committing

**Context:** Made changes, ready to commit

```bash
/craft:check --for commit
```

**What happens:**

1. Shows the plan
2. Asks for confirmation
3. Runs the checks and shows progress
4. Reports results

**If all checks pass:**

```text
╭─ /craft:check ──────────────────────────────────────╮
│ Project: aiterm (Python CLI)                       │
│ Time: 12.4s                                        │
├─────────────────────────────────────────────────────┤
│ ✓ Lint         0 issues                            │
│ ✓ Tests        135/135 passed                      │
│ ✓ Types        No errors                           │
│ ✓ Git          Clean working tree                  │
├─────────────────────────────────────────────────────┤
│ STATUS: ALL CHECKS PASSED ✓                        │
╰─────────────────────────────────────────────────────╯
```

**If checks fail:** the same box lists each issue, ends with `STATUS: N ISSUES FOUND`, and suggests a fix such as `/craft:ci:fix`.

### Scenario 2: Before Creating PR

**Context:** Feature complete, ready for review

```bash
/craft:check --for pr
```

### Scenario 3: Before Release

**Context:** Preparing production release

```bash
/craft:check --for release --dry-run    # Preview the plan first
/craft:check --for release
```

Version drift and skill-standards problems block a release check. In other contexts they are warnings.

### Scenario 4: In CI Pipeline

Slash commands run inside Claude Code, so a CI job cannot call `/craft:check`. Call your project's own lint and test commands instead:

```yaml
- name: Lint
  run: ruff check .
- name: Test
  run: python3 -m pytest tests/
```

Use `/craft:ci:generate` to create a workflow and `/craft:ci:local` to run the CI checks on your machine.

### Scenario 5: Starting a Session

```bash
/craft:check --context          # Project, branch, guard, phase, tests, docs status
```

This prints a short header and runs no checks.

---

## Flags Reference

| Flag | Effect | Example |
| ---- | ------ | ------- |
| `default` or `thorough` | Check depth (plain argument) | `/craft:check thorough` |
| `--for` | Context: `commit`, `pr`, `release`, or `deploy` | `/craft:check --for pr` |
| `--dry-run`, `-n` | Show the checks without running them | `/craft:check -n` |
| `--context` | Show session context only | `/craft:check --context` |
| `--version` | Run the version sync check only | `/craft:check --version` |
| `--orch` | Run the checks through the orchestrator | `/craft:check --orch` |
| `--orch-mode` | Orchestration mode: `default`, `debug`, `optimize`, or `release` | `/craft:check --orch --orch-mode optimize` |

---

## Check Categories

### Friction Detection (NEW v2.22.0)

**Checks:**

- Version consistency across all project files
- Stale references to renamed/moved files
- Git hook conflicts that could block CI or releases
- CLAUDE.md health (line count, version presence, count accuracy)

**Scripts:**

| Check | Script | Time |
|-------|--------|------|
| Version sync | `scripts/version-sync.sh` | ~1s |
| Stale references | `scripts/stale-ref-scan.sh` | ~2s |
| Hook conflicts | `scripts/hook-conflict-audit.sh` | ~1s |
| CLAUDE.md health | `scripts/claude-md-health.sh` | <1s |

**Two layers for version drift:**

```text
Layer 1: pre-commit hook  → scripts/version-sync-precommit.sh, if you installed it
Layer 2: /craft:check     → catches anything that slipped through
```

**Context-Aware Behavior:**

| Context | Version Sync | Stale Refs | Hook Audit | CLAUDE.md |
|---------|-------------|------------|------------|-----------|
| `--for commit` | Yes | No | No | No |
| `--for pr` | Yes | Yes | Yes | Yes |
| `--for release` | Yes | Yes | Yes | Yes |

### Custom Validators

`/craft:check` also runs every validator in `.claude-plugin/skills/validation/` that has `hot_reload: true`. To add your own, ask "create a validator". The `preflight-check` skill writes the file.

---

## Integration with Other Commands

### Pre-Commit Workflow

```bash
/craft:check --for commit
git add <files>
git commit -m "message"
```

### Pre-PR Workflow

```bash
/craft:docs:update              # Update documentation
/craft:check --for pr           # Validate
gh pr create --base dev
```

### Pre-Release Workflow

```bash
/craft:docs:changelog           # Update changelog
/craft:check --for release      # Validate
/release --dry-run              # Preview the release
```

---

## Troubleshooting

### Command not found

```bash
# Verify craft is installed
/craft:hub

# Reinstall if needed
brew reinstall data-wise/tap/craft
```

### Checks take too long

Use the default mode, or choose "Skip lint" or "Skip external links" when the plan asks for confirmation.

### Checks fail

```bash
/craft:ci:fix                   # Diagnose and fix failures
/craft:check                    # Run again to verify
```

### When to use thorough mode

- Before merging to main
- Before a release
- After major refactoring

---

## Related Commands

| Command | Purpose |
| ------- | ------- |
| `/craft:code:lint` | Code quality only |
| `/craft:test` | Testing only |
| `/craft:ci:fix` | Diagnose and fix failures |
| `/craft:ci:local` | Run CI checks locally |
| `/craft:code:deps-check` | Dependency health |
| `/craft:code:deps-audit` | Dependency vulnerabilities |
| `/folio:docs:check` | Documentation only (folio plugin) |

---

## Instruction Health Check (v2.22.0)

`scripts/claude-md-health.sh` checks `CLAUDE.md`. It runs with `--for pr` and `--for release`.

| Check | Warns when |
|-------|------------|
| Line count | More than 200 lines |
| Version | No version reference found |
| Staleness | More than 30 days older than the latest commit |
| Command count | The stated count differs from the files in `commands/` |

To fix stale counts, ask "sync CLAUDE.md". See the [CLAUDE.md quick reference](REFCARD-CLAUDE-MD.md).

---

## See Also

- [Check Command Mastery Guide](../guide/check-command-mastery.md) - Complete guide with scenarios
- [Interactive Commands Reference](REFCARD-INTERACTIVE-COMMANDS.md) - "Show Steps First" pattern
- [Pre-Commit Workflow](../workflows/pre-commit-workflow.md) - Full pre-commit workflow
- [CI/CD Commands](../commands/ci/generate.md) - Using check in CI/CD

---

**Version:** 2.22.0
**Status:** Production Ready
**Last Updated:** 2026-02-18
