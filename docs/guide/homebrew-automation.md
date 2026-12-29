# Homebrew Automation Guide

> **TL;DR** (30 seconds)
>
> - **What:** Complete Homebrew formula lifecycle — generate, audit, release, and dependency analysis
> - **Why:** Automate formula updates on every release with security-hardened workflows
> - **How:** `/craft:dist:homebrew setup` for first-time, then `/release` handles everything
> - **Config:** `.craft/homebrew.json` maps your project to its formula and tap

---

## Overview

The `/craft:dist:homebrew` command manages the full Homebrew formula lifecycle with 7 subcommands:

| Subcommand | Purpose | When to Use |
|------------|---------|-------------|
| `setup` | 5-step wizard (formula/cask + workflow + auth) | First time setting up Homebrew distribution |
| `formula` | Generate or update Ruby formula | Adding new formula or changing install method |
| `cask` | Generate or update Homebrew Cask for desktop apps | Tauri desktop app distribution |
| `workflow` | Create hardened GitHub Actions automation | Setting up CI-based formula updates |
| `audit` | Run `brew audit` with auto-fix and `--build` (formula or cask) | Before releasing, after formula/cask changes |
| `deps` | Inter-formula and system dependency analysis | Understanding formula relationships |
| `update-resources` | Fix stale PyPI resource URLs | When `brew audit` reports URL mismatches |

---

## Configuration

### `.craft/homebrew.json`

Every project that distributes via Homebrew should have a `.craft/homebrew.json` in the project root:

```json
{
  "formula_name": "craft",
  "tap": "data-wise/tap",
  "source_type": "github"
}
```

For **desktop apps** (Tauri), add `"type": "cask"` and a `"cask"` section:

```json
{
  "formula_name": "scribe",
  "tap": "data-wise/tap",
  "type": "cask",
  "cask": {
    "app_name": "Scribe.app",
    "identifier": "com.scribe.app",
    "min_macos": "catalina"
  }
}
```

| Field | Required | Description | Example |
|-------|----------|-------------|---------|
| `formula_name` | Yes | Homebrew formula/cask name (lowercase) | `craft`, `scribe` |
| `tap` | Yes | Tap in `org/name` format | `data-wise/tap` |
| `source_type` | No | `github` (default) or `pypi` | `github` |
| `type` | No | `formula` (default) or `cask` | `cask` |
| `cask` | No | Cask-specific config (see [Desktop Release Guide](desktop-release.md)) | — |

### Why This Matters

The `/release` skill (Step 10) uses a 3-priority lookup chain to find the formula name:

1. **`.craft/homebrew.json`** — most reliable, explicit config
2. **Git remote URL** — extracted from `origin`, works for most repos
3. **Directory basename** — fallback, least reliable (fails in worktrees)

Without this file, formula updates during release may target the wrong formula name — especially in git worktrees where `basename $PWD` returns the worktree name, not the project name.

---

## Setup Wizard

The setup wizard walks through 5 steps:

```bash
/craft:dist:homebrew setup
```

### Step 1: Project Detection

Detects project type from manifest files:

| Type | Detection File | Formula Pattern |
|------|---------------|-----------------|
| Python | `pyproject.toml` | `Language::Python::Virtualenv` |
| Node.js | `package.json` | npm install |
| Go | `go.mod` | go build |
| Rust | `Cargo.toml` | cargo install |
| Shell | `*.sh` scripts | bin.install |

### Step 2: Formula Generation

Generates a Ruby formula file with:

- Correct `url` and `sha256` for the latest release
- Dependency declarations from project manifest
- Install method matching project type
- Test block with basic smoke tests

### Step 3: Workflow Generation

Creates `.github/workflows/homebrew-release.yml` with security hardening (see [Workflow Hardening](#workflow-hardening) below).

### Step 4: Auth Setup

Checks for GitHub App secrets, the recommended option (short-lived tokens, nothing to rotate):

```bash
gh secret set APP_ID --body "<app-id>"
gh secret set APP_PRIVATE_KEY < private-key.pem
```

The fallback is a personal access token:

```bash
# Create fine-grained token at github.com/settings/tokens
# Scope: Contents (read/write) on your tap repo

# Set as repository secret
gh secret set HOMEBREW_TAP_GITHUB_TOKEN
```

### Step 5: Commit Changes

Stages the formula and workflow files, then asks before committing.

---

## Audit Subcommand

The `audit` subcommand replaces the old `validate` command with expanded capabilities:

```bash
# Standard audit
/craft:dist:homebrew audit

# Build from source (catches runtime issues)
/craft:dist:homebrew audit --build

# Strict + online checks
/craft:dist:homebrew audit --strict --online

# Report only (no auto-fix)
/craft:dist:homebrew audit --check-only
```

### `--build` Flag

Runs `brew install --build-from-source` to catch issues that static analysis misses:

- Missing build dependencies
- Compilation errors
- Runtime path issues
- Post-install script failures

### Auto-Fix Patterns

Common `brew audit` failures are fixed automatically:

| Pattern | Fix Applied |
|---------|------------|
| Chained `==` comparisons | Use `Array#include?` |
| Hash filtering with `select` | Use `Hash#slice` |
| Single-line `if` body | Use modifier `if` |
| `assert_predicate path, :exist?` | Use `assert_path_exists` |
| Caveats after test block | Move `def caveats` before `test do` |
| Description starts with "A/An" | Remove article prefix |
| Description too long | Truncate to 80 characters |

---

## Deps Subcommand

Analyze dependencies across your tap's formulas:

```bash
# Inter-formula dependency graph
/craft:dist:homebrew deps

# System dependencies matrix
/craft:dist:homebrew deps --system

# Graphviz DOT output (for visualization)
/craft:dist:homebrew deps --dot | dot -Tpng -o deps.png
```

### Inter-Formula Graph

Shows which formulas in your tap depend on each other. Useful for understanding update order — if formula A depends on formula B, update B first.

### System Dependencies Matrix

Maps each formula to its system-level requirements:

```
Formula       | python | node | ruby | go | rust
------------- | ------ | ---- | ---- | -- | ----
aiterm        |   ✓    |      |      |    |
atlas         |        |  ✓   |      |    |
craft         |        |      |      |    |
flow-cli      |        |      |      |    |
himalaya-mcp  |   ✓    |      |      |    |
nexus-cli     |   ✓    |      |      |    |
scholar       |        |      |      |    |
```

---

## Workflow Hardening

The generated workflow includes security features to prevent common CI attack vectors:

### Env Indirection (Script Injection Prevention)

GitHub context values like `${{ github.event.inputs.version }}` in `run:` blocks are vulnerable to script injection. The workflow uses `env:` blocks instead:

```yaml
# UNSAFE - attacker-controlled input in run block
- run: echo "Version: ${{ github.event.inputs.version }}"

# SAFE - env indirection
- env:
    INPUT_VERSION: ${{ github.event.inputs.version }}
  run: echo "Version: $INPUT_VERSION"
```

### SHA256 Validation

```bash
# Uses sha256sum (not shasum) — standard on Ubuntu CI runners
# Download to a file first, so an error page is never hashed
TARBALL=$(mktemp)
curl -fsSL --retry 3 --retry-delay 2 -o "$TARBALL" "$URL" && tar -tzf "$TARBALL" >/dev/null ||
    { echo "ERROR: could not download a valid tarball"; exit 1; }
SHA256=$(sha256sum "$TARBALL" | cut -d' ' -f1)

# Guard: validate 64 hex characters
if [ -z "$SHA256" ] || [ ${#SHA256} -ne 64 ]; then
    echo "ERROR: SHA256 calculation failed"
    exit 1
fi
```

### Ruby Syntax Check

After `sed` updates the formula, validate it hasn't been corrupted:

```bash
ruby -c "$FORMULA" || { echo "ERROR: Formula syntax error"; exit 1; }
```

### Security Features Summary

| Feature | Prevents |
|---------|----------|
| Env indirection | Script injection via PR titles or input parameters |
| `sha256sum` | Incorrect hash tool on Ubuntu runners |
| `--retry 3` | Transient download failures during release |
| 64-char SHA guard | Empty or truncated hash values |
| `ruby -c` check | Corrupted formula after sed replacement |

---

## Release Integration

The `/release` skill Step 10 automatically updates your Homebrew tap formula:

1. Looks up formula name via `.craft/homebrew.json` > git remote > basename
2. Locates the tap directory (local checkout or brew tap cache)
3. Downloads the release tarball and calculates SHA256
4. Updates `url` and `sha256` in the Ruby formula via `sed`
5. Validates with `ruby -c`
6. Commits and pushes to the tap repo

If no local tap is found, the CI workflow handles it automatically on release publish.

---

## Tap Formula Generator

For Claude Code plugin formulas, the `data-wise/homebrew-tap` repository includes a **formula generator** that produces consistent formulas from a single manifest.

### Why Use the Generator

- **6 plugin formulas** are generated from `generator/manifest.json`
- Ensures consistent install patterns, post_install behavior, and caveats
- Supports `libexec_copy_map` for plugins with nested source directories
- Generates the 3-step `post_install` pattern (schema cleanup, timed install, registry sync)

### Generator Commands

```bash
python3 generator/generate.py              # Generate all 6 plugin formulas
python3 generator/generate.py craft        # Generate one formula
python3 generator/generate.py --diff       # Preview changes without overwriting
python3 generator/generate.py --validate   # Validate with ruby -c
```

> **Important:** When modifying a plugin formula, edit `manifest.json` then regenerate — do NOT edit `.rb` files directly. CI's `update-formula.yml` updates version/SHA via sed, but structural changes go through the generator.

For full generator documentation, see the [homebrew-tap generator docs](https://github.com/Data-Wise/homebrew-tap/tree/main/docs/generator).

---

## Formula Description Consistency (Check 8)

The `pre-release-check.sh` script includes **Check 8: Homebrew formula desc consistency**, which validates that the `desc` field in your Homebrew formula stays in sync with the actual command counts in the project.

### What It Checks

The check extracts the command count from the formula's `desc` string (e.g., `"Full-stack developer toolkit for Claude Code with 48 commands"`) and compares it against the actual count detected by `validate-counts.sh`. If they differ, a warning is raised.

```bash
# Runs all 10 checks, including Check 8
./scripts/pre-release-check.sh v2.32.1
# Look for: [8/10] Homebrew formula desc consistency
```

### Formula Lookup Chain

Check 8 searches for the formula file in this order:

1. Local Homebrew tap checkout (e.g., `$(brew --repository)/Library/Taps/<tap>/Formula/<name>.rb`)
2. Common worktree/clone locations for the tap repo
3. Falls back with a skip message if no formula is found locally

### Keeping Desc in Sync

When adding new commands to the plugin, update the formula description to reflect the new count:

```ruby
# In your formula .rb file
class Craft < Formula
  desc "Full-stack developer toolkit for Claude Code with 48 commands"
  #                                                      ^^^ update this
```

The release pipeline will warn you if this number drifts. To fix:

1. Run `./scripts/validate-counts.sh` to get the actual command count
2. Update the `desc` line in your formula file
3. Commit and push to the tap repo

### Why This Matters

Homebrew formula descriptions are user-facing -- they appear in `brew search`, `brew info`, and the Homebrew Formulae website. Stale command counts erode trust and confuse users who see a different number in the formula vs. the documentation site.

---

## Common Workflows

### New Project Setup

```bash
# 1. Create config
echo '{"formula_name": "myapp", "tap": "my-org/tap", "source_type": "github"}' > .craft/homebrew.json

# 2. Run setup wizard
/craft:dist:homebrew setup

# 3. Audit the generated formula
/craft:dist:homebrew audit --build

# 4. Create first release — workflow handles tap update
/release
```

### Pre-Release Validation

```bash
# Audit all formulas in tap
/craft:dist:homebrew audit --strict --online

# Check dependency graph for conflicts
/craft:dist:homebrew deps

# Build from source to catch runtime issues
/craft:dist:homebrew audit --build
```

### Fix Stale PyPI Resources

```bash
# Update resource URLs for Python formula
/craft:dist:homebrew update-resources aiterm

# Verify fix
/craft:dist:homebrew audit
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `brew audit` fails with "Description too long" | Keep description under 80 characters, no "A/An" prefix |
| SHA256 mismatch | Recalculate: `curl -sL <url> \| shasum -a 256 \| cut -d' ' -f1` |
| Wrong formula name in worktree | Add `.craft/homebrew.json` with explicit `formula_name` |
| Stale PyPI resource URLs | Run `/craft:dist:homebrew update-resources` |
| Workflow fails with script injection | Check for unquoted `${{ }}` in `run:` blocks — use `env:` instead |

---

## See Also

- [Homebrew Installation Guide](homebrew-installation.md) — End-user install instructions
- [Distribution Commands](../commands/dist.md) — All distribution commands
- [Release Pipeline Tutorial](../tutorials/TUTORIAL-release-pipeline.md) — End-to-end release workflow
- [Homebrew Quick Reference](../reference/REFCARD-HOMEBREW.md) — Cheat sheet
- [Homebrew Setup Tutorial](../tutorials/TUTORIAL-homebrew-setup.md) — Step-by-step first setup
