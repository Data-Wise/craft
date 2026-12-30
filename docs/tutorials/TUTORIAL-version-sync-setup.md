# Version Sync Setup Tutorial

## What is Version Sync?

Version sync ensures all version references in your project match. It catches version drift before it causes CI failures or deployment issues.

Two layers work together:

1. **On-demand script** — `scripts/version-sync.sh` checks the whole project when you run it
2. **Git pre-commit hook** — Blocks commits that would introduce version mismatches

When both layers are in place, version mismatches are caught early and prevent broken builds.

## Prerequisites

- Claude Code CLI installed
- A project with at least one version file (package.json, pyproject.toml, DESCRIPTION, Cargo.toml, etc.)
- `jq` installed (for JSON parsing, used by version sync scripts)
- Git initialized in your project

## Step 1: Install the Version Sync Script

Copy both scripts from a craft checkout into your project's `scripts/` folder:

```bash
mkdir -p scripts
cp /path/to/craft/scripts/version-sync.sh scripts/
cp /path/to/craft/scripts/version-sync-precommit.sh scripts/
chmod +x scripts/version-sync.sh scripts/version-sync-precommit.sh
```

`scripts/version-sync.sh` is the on-demand check. It uses convention-based discovery to identify your project type and find all version files automatically.

### Source of Truth Priority

The script checks files in this order and uses the first match as the authoritative version:

1. `.claude-plugin/plugin.json` (Claude Code plugin)
2. `plugin.json` (at the project root)
3. `package.json` (Node.js)
4. `pyproject.toml` (Python)
5. `DESCRIPTION` (R package)
6. `Cargo.toml` (Rust)

### Usage Examples

```bash
# Full check with detailed output
./scripts/version-sync.sh

# Exit code only (useful for CI scripts)
./scripts/version-sync.sh --quiet

# Also list the files to update (changes nothing)
./scripts/version-sync.sh --fix
```

Each invocation checks all relevant files and reports mismatches with file paths and current values.

## Step 2: Set Up the Pre-Commit Hook

The pre-commit hook is the enforcement layer. It blocks commits that would introduce version mismatches.

**Location:** `scripts/version-sync-precommit.sh`

**Installation:** Create a symlink from `.git/hooks/pre-commit`:

```bash
ln -s ../../scripts/version-sync-precommit.sh .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

This hook runs automatically when you run `git commit`. If versions don't match, the commit is blocked and the script shows:

- Which files have mismatches
- What the current values are
- A reminder to update the listed files

The hook checks staged files only, and skips the source-of-truth file itself.

## Step 3: Run /craft:check

`/craft:check` also checks versions as part of its pre-flight validation:

- **`/craft:check --for commit`** — Includes a basic version check
- **`/craft:check --for release`** — Full version check; any version drift is fatal

No additional configuration is needed.

## Testing Your Setup

Test each layer to ensure it works. The examples use a project with both `package.json` (the source of truth) and `pyproject.toml`.

### Test 1: On-Demand Script

1. Change the version in `pyproject.toml` to a wrong value (e.g., `99.0.0`)
2. Run `./scripts/version-sync.sh`
3. The script should report `pyproject.toml` as a MISMATCH against `package.json`

This confirms the script finds your version files.

### Test 2: Pre-Commit Hook

1. Stage the file with the wrong version: `git add pyproject.toml`
2. Attempt to commit: `git commit -m "test: version mismatch"`
3. The hook should block the commit and report the mismatch against `package.json`
4. Update the listed file to the expected version

This confirms the pre-commit hook is installed and enforcing.

### Test 3: /craft:check

1. Create the version mismatch again (same as Test 1)
2. Run `/craft:check --for commit`
3. The results should report the version mismatch
4. Restore the correct version

## Project Type Configurations

Version sync finds the source of truth, then compares every other version file it recognizes in the project root: `package.json`, `plugin.json`, `.claude-plugin/plugin.json`, `pyproject.toml`, `DESCRIPTION`, `Cargo.toml`, and the `Current Version:` line in `CLAUDE.md`.

It also checks `VERSION = "x.y.z"` and `__version__ = "x.y.z"` constants in `.py`, `.ts`, `.js`, and `.rb` files. Add a `# version-sync: ignore` comment on the same line to skip one of those constants. In `tests/` or `test/`, it checks the versions that test files expect.

The pre-commit hook is simpler: it does not use a root-level `plugin.json` as the source of truth, and it does not read the ignore comment.

### Node.js Projects

**Source of truth:** `package.json` → `version` field

**Example:**

```json
{
  "name": "my-app",
  "version": "2.1.0"
}
```

### Python Projects

**Source of truth:** `pyproject.toml` → `project.version` field

**Example:**

```toml
[project]
name = "my-package"
version = "2.1.0"
```

### R Packages

**Source of truth:** `DESCRIPTION` → `Version` field

**Example:**

```text
Package: MyPackage
Version: 2.1.0
```

### Rust Projects

**Source of truth:** `Cargo.toml` → `package.version` field

**Example:**

```toml
[package]
name = "my-crate"
version = "2.1.0"
```

### Claude Code Plugins

**Source of truth:** `.claude-plugin/plugin.json` → `version` field

**Example:**

```json
{
  "name": "my-plugin",
  "version": "2.1.0",
  "commands": []
}
```

## Troubleshooting

### jq is Not Installed

**Problem:** The version sync script stops with no output

**Solution:** Install jq using your package manager:

```bash
# macOS
brew install jq

# Ubuntu/Debian
sudo apt-get install jq

# CentOS/RHEL
sudo yum install jq
```

### Pre-Commit Hook Not Installed

**Problem:** You commit with version mismatches and the commit succeeds

**Solution:** Verify the symlink exists and is executable:

```bash
ls -l .git/hooks/pre-commit
# Should show: .git/hooks/pre-commit -> ../../scripts/version-sync-precommit.sh

chmod +x .git/hooks/pre-commit
```

### Version Intentionally Different (npm Dependencies)

**Problem:** Your `package.json` has a different version than `pyproject.toml`, and this is intentional (e.g., npm package versioning vs. Python package versioning)

**Solution:** `version-sync.sh` has no ignore option for these files; an intentionally different version is always reported. The pre-commit hook blocks only when the file with the different version is staged. For that commit, use `git commit --no-verify` (this skips every pre-commit hook).

### macOS grep Compatibility Issue

**Problem:** Scripts fail with "invalid option -- P" (macOS grep doesn't support PCRE by default)

**Solution:** The version sync script uses `-E` (extended regex) instead of `-P` for portability. If you see this error, verify you're using the bundled script and not a custom version.

To check the script:

```bash
grep -n "\-P" scripts/version-sync.sh
# Should return no results
```

### Mismatches Across Multiple Files

**Problem:** Multiple files have different versions and you're unsure what the correct version should be

**Solution:** Use the `--fix` option to list the files to update:

```bash
./scripts/version-sync.sh --fix
```

The output shows which file is the source of truth, its version, and each file that needs the same version. The script changes nothing; edit the listed files yourself.
