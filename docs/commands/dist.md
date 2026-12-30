# Distribution Commands

⏱️ **10 minutes** • 🟡 Intermediate • ✓ Multi-platform packaging

> **TL;DR** (30 seconds)
>
> - **What:** 2 commands (`/craft:dist:homebrew`, `/craft:dist:surfaces`) plus the `dist-extras` skill for marketplace, PyPI, and curl installers
> - **Why:** Automate release workflows and make your project easy to install across platforms
> - **How:** Use `/craft:dist:homebrew setup` for Homebrew, or ask "create marketplace.json" for Claude Code plugins
> - **Next:** Try `/craft:dist:homebrew audit` to validate your formula or cask

Craft automates packaging and distribution across Claude Code Marketplace, Homebrew, PyPI, and curl installers.

> **Note (2026-07 v4 consolidation):** the former `marketplace`, `pypi` and
> `curl-install` slash commands no longer exist. All three moved to the
> `dist-extras` skill: ask for them in plain words, as shown below. See
> [`skills/distribution/dist-extras/SKILL.md`](https://github.com/Data-Wise/craft/blob/dev/skills/distribution/dist-extras/SKILL.md).

---

## Commands Overview

| Command or request | Purpose | Platforms |
|---------|---------|-----------|
| `/craft:dist:homebrew` | Homebrew formula and cask automation | macOS, Linux |
| `/craft:dist:surfaces` | Read-only check of released versions across surfaces | Claude Code plugins |
| "create marketplace.json", "publish to Claude Code marketplace" (`dist-extras` skill) | Claude Code marketplace distribution | All platforms |
| "publish to PyPI" (`dist-extras` skill) | PyPI package publishing | Python (all platforms) |
| "generate an install script" (`dist-extras` skill) | Curl-based installer script | All platforms |

---

## `/craft:dist:surfaces` - Release Surface Check

Read-only view of which version each release surface carries (Code, Cowork, Desktop). It never writes or pins anything.

```bash
# Verify and show the full matrix
/craft:dist:surfaces

# Live surface matrix as JSON
/craft:dist:surfaces --json

# Diagnostic mode: per-surface status, always exits 0
/craft:dist:surfaces --report-only

# Check a past release
/craft:dist:surfaces --report-only --version v2.58.0
```

By default it exits 1 when a surface with a BLOCK gate does not match the expected version. See the [command reference](dist/surfaces.md).

---

## Marketplace Distribution (`dist-extras` skill)

Manage Claude Code marketplace listings: generate, validate, test, and publish. Ask in plain words, for example "create marketplace.json" or "publish to Claude Code marketplace".

| Operation | Purpose |
|------------|---------|
| `init` | Generate `.claude-plugin/marketplace.json` from `plugin.json` |
| `validate` | Validate marketplace config and version consistency (default) |
| `test` | Local install/uninstall cycle verification |
| `publish` | Push to GitHub for marketplace availability |

### Validate: Check Configuration

| Check | Severity | Description |
|-------|----------|-------------|
| marketplace.json exists | Error | File must be present |
| `claude plugin validate .` | Error/Warning | Plugin structure validation |
| Version consistency | Error | marketplace.json versions must match plugin.json |
| Owner fields | Warning | name and email should be populated |
| Repository URL | Warning | Should match the git remote |
| Description length | Warning | Should be concise (< 200 chars) |

### Test: Local Install Cycle

Steps: validate → install locally → verify plugin visible → verify commands → uninstall → verify cleanup.

### Publish: Push to Marketplace

Steps: validate → clean working tree → check branch → show install preview → confirm → push.

### Release Pipeline Integration

The `/release` skill handles marketplace automatically:

- **Step 2c:** Runs `claude plugin validate .` if marketplace.json exists
- **Step 3:** Updates the versions in marketplace.json
- **Step 10a:** Updates the Homebrew tap formula with the new version and SHA256
- **Step 10b:** Builds DMGs, uploads them to the release, updates the Homebrew Cask (Tauri desktop apps)

---

## `/craft:dist:homebrew` - Homebrew Automation

Complete Homebrew formula and cask management with automated GitHub Actions workflows, security-hardened release automation, and dependency analysis. Supports both CLI tools (Formula) and desktop apps (Cask).

### Quick Start

```bash
# Full setup wizard (recommended)
/craft:dist:homebrew setup

# Generate formula only
/craft:dist:homebrew formula

# Generate or update Homebrew Cask (Tauri desktop apps)
/craft:dist:homebrew cask

# Generate GitHub Actions workflow
/craft:dist:homebrew workflow

# Audit formula or cask
/craft:dist:homebrew audit

# Analyze formula dependencies
/craft:dist:homebrew deps
```

### Subcommands

| Subcommand | Purpose |
|------------|---------|
| `formula` | Generate or update Homebrew formula |
| `cask` | Generate or update Homebrew Cask for Tauri desktop apps |
| `workflow` | Create security-hardened GitHub Actions release automation |
| `audit` | Run `brew audit` validation with auto-fix and `--build` support |
| `setup` | Full wizard (formula or cask, workflow, and GitHub App auth) |
| `update-resources` | Fix stale PyPI resource URLs |
| `deps` | Analyze inter-formula and system dependency graphs |

### Configuration: `.craft/homebrew.json`

Each project can define its Homebrew config in `.craft/homebrew.json`:

```json
{
  "formula_name": "craft",
  "tap": "data-wise/tap",
  "source_type": "github"
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `formula_name` | Yes | Name of the Homebrew formula/cask (e.g., `craft`, `scribe`) |
| `tap` | Yes | Tap in `org/name` format (e.g., `data-wise/tap`) |
| `source_type` | No | `github` (default) or `pypi` |
| `type` | No | `formula` (default) or `cask` |
| `cask` | No | Cask-specific config: `app_name`, `identifier`, `min_macos` |

For **desktop apps** (Tauri), add `"type": "cask"`:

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

This config is used by the `/release` skill (Step 10a/10b) for formula/cask name lookup, avoiding reliance on `basename $PWD`.

### Example: Full Setup

```bash
/craft:dist:homebrew setup
```

**Output:**

```
╔═══════════════════════════════════════════════════════════╗
║       HOMEBREW AUTOMATION SETUP WIZARD                     ║
╠═══════════════════════════════════════════════════════════╣
║  Step 1: Detect project type                              ║
║    ✓ Detected: Python (pyproject.toml)                    ║
║    ✓ Name: aiterm | Version: 0.6.0                       ║
║                                                           ║
║  Step 2: Generate formula                                 ║
║    ✓ Created: Formula/aiterm.rb                          ║
║    ✓ Validated: brew audit passed                        ║
║                                                           ║
║  Step 3: Generate workflow                                ║
║    ✓ Created: .github/workflows/homebrew-release.yml     ║
║    ✓ Security: env indirection, sha256sum, --retry       ║
║                                                           ║
║  Step 4: Auth setup (GitHub App, recommended)             ║
║    ⚠ APP_ID / APP_PRIVATE_KEY not found                  ║
║    Run: gh secret set APP_ID --body "<app-id>"           ║
║         gh secret set APP_PRIVATE_KEY < private-key.pem  ║
║                                                           ║
║  Step 5: Commit changes                                   ║
║    Ready to commit? (y/n)                                 ║
╚═══════════════════════════════════════════════════════════╝
```

### Supported Project Types

| Type | Detection | Formula/Cask Pattern |
|------|-----------|----------------------|
| Python | `pyproject.toml` | `Language::Python::Virtualenv` |
| Node.js | `package.json` | npm install |
| Go | `go.mod` | go build |
| Rust | `Cargo.toml` | cargo install |
| Shell | `*.sh` scripts | bin.install |
| Tauri Desktop | `src-tauri/tauri.conf.json` | Homebrew Cask (multi-arch DMGs) |

### Cask Subcommand (Desktop Apps)

Generate or update Homebrew Cask for Tauri desktop apps:

```bash
# Auto-detect Tauri project, build, and generate cask
/craft:dist:homebrew cask

# Update cask from existing release assets (no build)
/craft:dist:homebrew cask --skip-build

# Update only postflight/caveats from CHANGELOG
/craft:dist:homebrew cask --update-content

# Preview changes without writing
/craft:dist:homebrew cask --dry-run
```

The cask subcommand handles the full lifecycle: detect `tauri.conf.json` → build aarch64 + x86_64 DMGs → compute SHA256 from local artifacts → generate cask file → push to tap. See the [Desktop Release Guide](../guide/desktop-release.md) for the complete walkthrough.

### Audit Subcommand

Runs `brew audit` validation with auto-fix patterns and optional build-from-source testing:

```bash
# Standard audit
/craft:dist:homebrew audit

# Build from source (catches runtime issues)
/craft:dist:homebrew audit --build

# Strict + online checks
/craft:dist:homebrew audit --strict --online

# Audit a cask (auto-detected or forced)
/craft:dist:homebrew audit --cask

# Report issues without fixing
/craft:dist:homebrew audit --check-only
```

**Auto-Fix Patterns** (applied automatically):

| Pattern | Fix |
|---------|-----|
| Description too long | Truncate to 80 chars |
| `==` chains for array comparison | Use `Array#include?` |
| `select` for hash filtering | Use `Hash#slice` |
| Single-line `if` body | Use modifier `if` |
| `assert_predicate ... :exist?` | Use `assert_path_exists` |
| Caveats after test block | Move caveats before test |

### Deps Subcommand

Analyze inter-formula and system dependencies:

```bash
# Show inter-formula dependency graph
/craft:dist:homebrew deps

# Show system dependencies matrix
/craft:dist:homebrew deps --system

# Generate Graphviz DOT output
/craft:dist:homebrew deps --dot
```

**Inter-Formula Graph** shows which formulas depend on others within your tap. **System Dependencies Matrix** maps each formula to its system-level requirements (python, node, ruby, etc.).

### Automated Workflow (Hardened)

Creates `.github/workflows/homebrew-release.yml` with security hardening:

| Feature | Description |
|---------|-------------|
| **Env indirection** | GitHub context values go through `env:` block (prevents script injection) |
| **`sha256sum`** | Uses `sha256sum` (not `shasum -a 256`) for Ubuntu CI runners |
| **`--retry`** | `curl --retry 3 --retry-delay 2` for resilient downloads |
| **SHA guard** | Validates SHA256 is exactly 64 hex characters before proceeding |

- **Triggers:** On GitHub release published or manual dispatch
- **Auto-merge:** Optional PR auto-merge
- **Multi-source:** Supports GitHub releases or PyPI packages
- **Auth:** Mints a short-lived GitHub App token per run (`APP_ID` / `APP_PRIVATE_KEY` secrets)

### Update Stale Resources (Python)

PyPI occasionally changes URLs for packages. Fix automatically:

```bash
/craft:dist:homebrew update-resources aiterm
```

**Output:**

```
Checking 5 resources...
  ✓ click: 8.0.0 → 8.1.7 (URL updated)
  ✓ rich: 13.0.0 → 13.7.0 (URL updated)
  - typer: 0.9.0 (no changes)

Updated 2 resources in Formula/aiterm.rb
Running brew audit... ✓ passed
```

---

## PyPI Publishing (`dist-extras` skill)

Publish Python packages to PyPI with automated workflows and trusted publishing. Ask "publish to PyPI" and name the operation you want:

| Operation | Purpose |
|------------|---------|
| `validate` | Check package metadata and build |
| `setup` | Generate the release workflow and walk through trusted publishing |
| `workflow` | Generate `.github/workflows/pypi-release.yml` |
| `publish` | Build and upload to PyPI |
| `check` | Pre-flight: version sync, clean repo, tests, build |

### Trusted Publishing (Recommended)

Uses OpenID Connect (OIDC) for secure, token-free publishing:

**Setup:**

1. **Add pending publisher on PyPI:**
   - Go to: <https://pypi.org/manage/account/publishing/>
   - Project: `your-package`
   - Owner: `your-org`
   - Repository: `your-repo`
   - Workflow: `pypi-release.yml`
   - Environment: `pypi`

2. **Generate workflow:** ask "generate the PyPI release workflow"

3. **Create release:**

   ```bash
   gh release create v1.0.0
   ```

### Example Workflow

Creates `.github/workflows/pypi-release.yml` (simplified here):

```yaml
name: PyPI Release

on:
  release:
    types: [published]

jobs:
  publish:
    runs-on: ubuntu-latest
    environment: pypi  # Required for trusted publishing
    permissions:
      id-token: write  # Required for OIDC
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - name: Build package
        run: uv build
      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
```

### Validation

Ask "validate my PyPI package". Checks:

- `pyproject.toml` is valid TOML with the required fields
- Version format (PEP 440)
- README presence
- License file or classifier
- Classifiers validity
- Dependencies are valid
- Package builds

---

## Universal Installer (`dist-extras` skill)

Create a curl-based installer script for easy one-line installation. Ask "generate an install script".

### What It Creates

Generates `install.sh`, a script that finds the latest GitHub release and installs it to `~/.local/bin`.

### Features

- **Platform detection:** detects OS and architecture
- **Install type:** pre-built binary, source build, or auto-detect
- **Version detection:** fetches the latest release from the GitHub API
- **Checksum:** verifies SHA256 when a checksum file is published
- **Error handling:** `set -euo pipefail` with clear messages
- **Custom location:** `INSTALL_DIR` environment variable

You can ask it to preview the script without writing files, or to add the install line to your README.

### Usage in README

```bash
curl -fsSL https://raw.githubusercontent.com/user/repo/main/install.sh | bash
```

---

## Common Workflows

### Workflow 1: New Project Distribution Setup

```bash
# Step 1: Set up Homebrew
/craft:dist:homebrew setup

# Step 2: Validate it
/craft:dist:homebrew audit
```

For the other channels, ask "publish to PyPI" or "generate an install script" (`dist-extras` skill). Then create the first release:

```bash
git tag -a v1.0.0 -m "Initial release"
git push --tags

# Verify automation
gh run list --workflow homebrew-release.yml
gh run list --workflow pypi-release.yml
```

### Workflow 2: Update Existing Distribution

```bash
# Update version in code
# Commit changes

# Create new release
gh release create v1.1.0 --generate-notes

# Monitor automation
gh run watch
```

### Workflow 3: Fix Stale Homebrew Resources

```bash
# Fix PyPI resource URLs
/craft:dist:homebrew update-resources myapp

# Validate
/craft:dist:homebrew audit --strict --online

# Analyze dependencies
/craft:dist:homebrew deps --system

# Commit and push to tap
cd ~/homebrew-tap
git add Formula/myapp.rb
git commit -m "fix(myapp): update PyPI resource URLs"
git push
```

---

## Integration with Other Commands

| Command | Use Case |
|---------|----------|
| `/craft:check --for release` | Pre-release validation before distribution |
| `/craft:docs:changelog` | Generate changelog for release notes |
| `/craft:ci:generate` | Generate the CI workflow |
| `/craft:code:release` | Release workflow, including the version tag |

---

## Skills Used

- `dist-extras` - PyPI, curl installers, Claude Code marketplace
- `distribution-strategist` - Multi-channel distribution planning
- `homebrew-formula-expert` - Homebrew formula syntax
- `homebrew-workflow-expert` - GitHub Actions automation
- `homebrew-setup-wizard` - Setup wizard implementation

---

## Tips

!!! tip "Start with the Setup Wizard"
    Use `/craft:dist:homebrew setup` for guided configuration.

!!! success "Use Trusted Publishing"
    PyPI's trusted publishing (OIDC) is more secure than API tokens - no secrets to manage!

!!! tip "Test Locally First"
    Test Homebrew formulas before release: `brew install --build-from-source ./Formula/myapp.rb`

!!! tip "Prefer a GitHub App over a PAT"
    The setup wizard recommends a GitHub App for tap access. Its per-run tokens are short-lived, so there is nothing to rotate.

---

## Troubleshooting

### Homebrew Formula Issues

**Problem:** `brew audit` fails with "Description too long"
**Solution:** Keep description under 80 characters, no "A/An" prefix

**Problem:** SHA256 mismatch
**Solution:** Recalculate: `curl -sL <url> | shasum -a 256 | cut -d' ' -f1`

**Problem:** Stale PyPI resource URLs
**Solution:** Run `/craft:dist:homebrew update-resources`

### PyPI Publishing Issues

**Problem:** `invalid-publisher` error
**Solution:** Verify workflow name matches exactly in PyPI config

**Problem:** Missing `environment: pypi`
**Solution:** Add environment to workflow job

**Problem:** Permission denied
**Solution:** Ensure `id-token: write` permission in workflow

### Curl Installer Issues

**Problem:** Binary not found for a platform
**Solution:** Check that the release has an asset for that OS and architecture

---

## Learn More

- [Desktop Release Guide](../guide/desktop-release.md) - Tauri desktop app distribution
- [Homebrew Automation Guide](../guide/homebrew-automation.md) - Full Homebrew lifecycle
- [Architecture Commands](arch.md) - System design for distribution
- [CI Commands](git.md#ci-commands-8) - Automated testing before release
- [Visual Workflows](../workflows/index.md) - See distribution in action
