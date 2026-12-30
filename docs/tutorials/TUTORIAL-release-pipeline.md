# Tutorial: Release Pipeline

Learn how to use `/release` to automate the full release lifecycle.

**Time:** 10 minutes | **Level:** Intermediate | **Skill:** `skills/release/SKILL.md`

---

## Prerequisites

Before running a release:

1. You are on the `dev` branch
2. All feature work is merged to dev via PRs
3. Working tree is clean (`git status` shows no changes)
4. Tests are passing

---

## Step 1: Preview with Dry-Run

Always start with a dry-run to see the full plan:

```text
/release --dry-run
```

This shows:

- Current and suggested next version
- Every step that will execute
- Files that will be modified
- PRs that will be created

No changes are made. Review the output before proceeding.

---

## Step 2: Run Your First Release

When you are ready:

```text
/release
```

The skill will:

1. **Detect your current version** from plugin.json, package.json, or git tags
2. **Suggest the next version** based on commit history (patch, minor, or major)
3. **Ask for confirmation** before proceeding

If you already know the version:

```text
/release v2.18.0
```

---

## Step 3: Follow the Pipeline

The release executes these steps in order:

| Step | What Happens | You Need To |
|------|-------------|-------------|
| 1. Determine version | Reads plugin.json/package.json/git tag | Confirm version |
| 2a. CI mirror | `/craft:check --for release` (full test suite) | Fix any failures |
| 2b. Metadata check | `./scripts/pre-release-check.sh` (version/counts) | Fix any mismatches |
| 2c. Marketplace check | `claude plugin validate .` (if `marketplace.json` exists) | Fix any errors |
| 3. Version bump | Updates version files | Review changes |
| 3b. Semantic doc updates | `/craft:docs:update --post-merge` | Answer the prompts |
| 3b.5. Staleness gate | `./scripts/docs-staleness-check.sh --non-interactive` | Fix RED findings; YELLOW only warns |
| 4. Commit and push | Creates release commit | Nothing (automatic) |
| 5. Release PR | Creates dev to main PR | Nothing (automatic) |
| 6. Monitor CI on PR | MANDATORY gate: waits for CI on the PR | Fix if red |
| 6.5. CI monitoring | `scripts/ci-monitor.sh` polls CI and diagnoses failures | Approve risky fixes |
| 7. Merge release PR | Merges the PR | Confirm if admin needed |
| 8. GitHub release | Creates tag and release | Nothing (automatic) |
| 9. Post-release docs | Builds and publishes the docs site | Nothing (automatic) |
| 10a. Update Homebrew formula | Updates the tap formula | Nothing (automatic) |
| 10b. Build + publish cask | Tauri desktop apps: multi-arch build, upload DMGs, update cask | Nothing (automatic) |
| 11. Sync dev with main | Pulls main into dev and pushes dev | Nothing (automatic) |
| 12. Verify CI on main | MANDATORY gate: CI must be green on main | Fix if red |
| 13. Downstream verification | MANDATORY: checks docs deploy, Homebrew, live site, formula, badges | Investigate failures |
| 13.4. Doc coverage gate | MANDATORY: `bash scripts/doc-coverage-check.sh` | Add missing REFCARD rows or nav entries |
| 13.5. Post-release sweep | Detects stale version refs, counts, content drift | Review report, commit fixes |
| 13.6. Surface registry phase | Asserts one version on every registered surface | Fix lagging surface or use `--skip-surfaces` |
| 13.7. Prune version cache | Removes stale `local-plugins` dirs, keeps current + 2 | Nothing (never blocks) |

If any step fails, the pipeline stops and reports the error.

### Step 13.5: Post-Release Sweep (Recommended)

After downstream verification, run the sweep to catch long-tail drift:

```bash
# Dry-run first (safe, default)
./scripts/post-release-sweep.sh

# Auto-fix mechanical issues (Tier 2 version refs)
./scripts/post-release-sweep.sh --fix
```

The sweep catches things `bump-version.sh` doesn't manage — stale version strings in secondary docs, outdated test counts, and content staleness between CHANGELOG and index.md.

If `--fix` makes changes, commit them:

```bash
git add -u && git commit -m "chore: fix post-release drift detected by sweep"
```

See the [Post-Release Sweep Reference](../reference/REFCARD-POST-RELEASE-SWEEP.md) for the full three-tier detection model.

### Step 13.6: Surface Registry Phase

After the sweep, the pipeline checks that every registered surface carries the same version:

```bash
# What the pipeline runs
scripts/verify-surfaces.sh
```

What a lagging surface does:

| Result | Surfaces |
|--------|----------|
| **BLOCK** | git tag, `marketplace.json`, tap formula, aggregator |
| **WARN** | brew-installed, Code-registered, Cowork |
| **INFO** | Desktop (report only) |

To inspect drift without blocking:

```bash
scripts/verify-surfaces.sh --report-only
```

To check a specific expected version:

```bash
scripts/verify-surfaces.sh --version 2.61.0
```

Surfaces that fail are surfaced in the release report for manual remediation. See the [Surfaces Tutorial](TUTORIAL-dist-surfaces.md) for the full surface-registry workflow.

### Step 13.7: Prune Version Cache

The final step garbage-collects stale `local-plugins` version directories, keeping the current version plus two older backups:

```bash
scripts/cache-prune.sh           # dry run: reports what would be removed
scripts/cache-prune.sh --prune   # deletes old versions (keeps the current one plus 2)
```

This is a maintenance step that never blocks the release.

If a bad release needs manual undo steps, see the [Release Rollback Runbook](../runbooks/release-rollback.md).

---

## Using Dry-Run Mode

Dry-run is useful for:

- **First-time releases** — understand what will happen
- **Verifying version detection** — confirm the right version is picked up
- **Checking prerequisites** — see if anything would block the release
- **Documentation** — share the release plan with teammates

The `-n` alias works too:

```text
/release -n
```

---

## Handling Common Errors

### Pre-Flight Fails

The most common issue. Fix the reported problems and re-run:

```text
# Common fixes:
# - Update version in plugin.json
# - Update version references in CLAUDE.md
# - Commit any uncommitted changes
```

### Branch Guard Blocks PR Creation

If the PR body contains literal destructive git command strings, branch guard may block PR creation. The skill already handles this by using indirect language in PR descriptions.

### Branch Protection Blocks Merge

If the repository has branch protection rules, the skill will ask for confirmation before using `--admin`:

```text
Branch protection is blocking the merge. Use --admin? (y/n)
```

### Tag Already Exists

If a tag for the target version already exists:

```text
# Verify the tag is stale
git tag -l "v2.18.0"

# Delete if confirmed stale
git tag -d v2.18.0
git push origin :refs/tags/v2.18.0
```

---

## Customizing for Different Project Types

The release skill adapts to your project type:

### Craft Plugin

- Version source: `.claude-plugin/plugin.json`
- Pre-flight: `scripts/pre-release-check.sh`
- Docs deploy: `mkdocs gh-deploy`

### Python Package

- Version source: `pyproject.toml`
- Pre-flight: `pytest`
- Post-release: PyPI publish via GitHub Actions

### Node Package

- Version source: `package.json`
- Pre-flight: `npm test`
- Post-release: `npm publish`

### R Package

- Version source: `DESCRIPTION`
- Pre-flight: `R CMD check`
- Post-release: CRAN submission

### Tauri Desktop App

- Version source: `src-tauri/tauri.conf.json`
- Pre-flight: Rust targets, Tauri CLI, Xcode SDK
- Build: Multi-arch DMGs (aarch64 native + x86_64 cross-compile)
- Post-release: Upload DMGs to GitHub release, update Homebrew Cask
- See: [Desktop Release Guide](../guide/desktop-release.md)

---

## See Also

- [Release Quick Reference](../reference/REFCARD-RELEASE.md) - Compact reference card
- [Release Checklist](https://github.com/Data-Wise/craft/blob/dev/skills/release/references/release-checklist.md) - Detailed per-project checklists
- [Release Workflow](../workflows/release-workflow.md) - Full workflow documentation
