# Documentation Quality API Reference

> **TL;DR** (30 seconds)
>
> - **Commands**: `/folio:docs:check`, `/folio:docs:lint` (folio plugin)
> - **Purpose**: Validate markdown quality and links automatically
> - **Exit Codes**: 0 (passed, or fixes applied), 1 (issues found)
> - **Integration**: Pre-commit hooks, CI/CD, `/craft:check` command

Complete API reference for Craft's documentation quality automation system. (`/craft:docs:check-links` and `/craft:docs:lint` moved to the folio plugin: use `/folio:docs:check` and `/folio:docs:lint`.)

!!! info "Related Documentation"
    - **[User Guide](../guide/documentation-quality.md)** - Step-by-step tutorial for using quality commands

## Commands Overview

| Command | Purpose | Dry-run | Auto-fix |
|---------|---------|---------|----------|
| `/folio:docs:check` | Check links, stale docs, navigation, and Mermaid diagrams | ✅ | ✅ |
| `/folio:docs:lint` | Check markdown quality and style | ❌ | ✅ |

## /folio:docs:check

Documentation health check: links, stale docs, navigation, and Mermaid diagrams. It fixes safe issues and reports the rest.

### Syntax

```bash
/folio:docs:check [--fix] [--dry-run] [--report-only] [--links-only] [--no-stale] [--deep]
```

### Arguments

| Argument | Description |
|----------|-------------|
| `--fix` | Auto-fix safe issues |
| `--dry-run`, `-n` | Preview checks without fixing |
| `--report-only` | Report only, no changes (safe for CI) |
| `--links-only` | Check broken links only (fast) |
| `--no-stale` | Skip stale-doc detection |
| `--deep` | Also run `scripts/docs-staleness-check.sh` |

### What It Checks

- Broken links, internal and external
- Stale docs (not updated when code changed)
- Navigation consistency (`mkdocs.yml`)
- Mermaid diagram validity

### Exit Codes

| Code | Meaning | Action Required |
|------|---------|-----------------|
| 0 | No critical broken links | None - success |
| 1 | Critical broken links found | Fix the links |

Broken links listed in `.linkcheck-ignore` are reported as warnings and do not fail the check. Without that file, every broken link is critical.

### Examples

```bash
/folio:docs:check                 # Full check with auto-fix
/folio:docs:check --links-only    # Links only
/folio:docs:check --report-only   # No changes
```

### Integration with Other Commands

#### /craft:check

Automatically runs link validation when docs/ changes detected:

```bash
/craft:check  # Includes link validation if docs modified
```

#### CI/CD

GitHub Actions workflow (`.github/workflows/docs-quality.yml`) runs the Lychee action:

```yaml
- name: Link Checker
  uses: lycheeverse/lychee-action@v1
  with:
    args: --verbose --no-progress --cache --max-cache-age 1d --exclude-all-private --timeout 20 --max-retries 3 'docs/**/*.md' 'README.md' 'CLAUDE.md'
    fail: false
    format: markdown
    output: lychee-output.md
```

---

## /folio:docs:lint

Validates markdown quality with auto-fix capability for safe issues.

### Syntax

```bash
/folio:docs:lint [path] [--fix]
```

### Arguments

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `path` | string | No | `.` | Specific file or directory to lint |
| `--fix` | flag | No | `false` | Automatically fix safe issues |

In craft, `scripts/docs-lint.sh` runs markdownlint-cli2 with `.markdownlint.json`, plus the CRAFT-001 check for a space between an emoji and its attribute braces.

### Auto-fix Capability

The `--fix` flag automatically corrects safe issues:

#### Auto-fixable Issues ✅

- MD009: trailing spaces
- MD010: hard tabs
- MD012: multiple blank lines
- MD031: blank lines around code fences
- MD032: blank lines around lists

#### Manual Fix Required ❌

- MD024: duplicate headings
- MD033: inline HTML that is not allowed
- MD042: empty links

### Exit Codes

| Code | Meaning | Action Required |
|------|---------|-----------------|
| 0 | No issues, or `--fix` was used | None - success |
| 1 | Issues found | Run with `--fix`, or fix by hand |

### Linting Rules

#### Critical Rules

| Rule | Name | Auto-fix | Description |
|------|------|----------|-------------|
| MD032 | blanks-around-lists | ✅ | Blank lines required around lists |
| MD011 | no-reversed-links | ✅ | Link syntax must be `[text](url)` |
| MD042 | no-empty-links | ❌ | Links must have non-empty URLs |
| MD009 | no-trailing-spaces | ✅ | No trailing spaces on lines |
| MD010 | no-hard-tabs | ✅ | Use spaces instead of tabs |

#### Moderate Rules

| Rule | Name | Auto-fix | Description |
|------|------|----------|-------------|
| MD024 | no-duplicate-headings | ❌ | Unique heading text among siblings |
| MD033 | no-inline-html | ❌ | Restrict HTML elements |

Turned off in `.markdownlint.json`: MD001, MD013, MD040, MD041, MD049, MD050, and a few others.

### Configuration

Rules come from `.markdownlint.json` in the project root. An excerpt:

```json
{
  "default": true,
  "MD013": false,
  "MD033": {
    "allowed_elements": ["antml:*", "commentary", "example", "div", "br", "details", "summary"]
  },
  "MD024": {
    "siblings_only": true
  }
}
```

### Examples

#### Lint all documentation

```bash
/folio:docs:lint
```

#### Auto-fix safe issues

```bash
/folio:docs:lint --fix
```

#### Lint specific file

```bash
/folio:docs:lint docs/guide/documentation-quality.md
```

### Integration with Other Commands

#### /craft:check

Automatically runs linting when docs/ changes detected:

```bash
/craft:check  # Includes lint validation if docs modified
```

#### Pre-commit Hooks

`.pre-commit-config.yaml` runs markdownlint-cli2 with `--fix`, plus the emoji-attribute and Mermaid checks, on each commit. Install it once:

```bash
pip install pre-commit && pre-commit install
```

If a hook changes a file, the commit stops. Stage the fixed file and commit again.

#### CI/CD

GitHub Actions workflow (`.github/workflows/docs-quality.yml`):

```yaml
- name: Run markdown linting
  run: npx markdownlint-cli2 "docs/**/*.md" "README.md" "CLAUDE.md" --config .markdownlint.json
  continue-on-error: true
```

---

## Combined Workflow

### Development Cycle

```mermaid
flowchart LR
    A[Edit Docs] --> B{Run /craft:check}
    B -->|Docs Changed| C["/folio:docs:lint --fix"]
    C --> D["/folio:docs:check"]
    D -->|Pass| E[Commit]
    D -->|Fail| F[Fix Issues]
    F --> A
    E --> G[Pre-commit Hook]
    G -->|Auto-fix| H[Staged]
    G -->|Errors| I[Abort Commit]
    I --> F
```

### Pre-commit Hook Flow

From `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/DavidAnson/markdownlint-cli2
  rev: v0.14.0
  hooks:
    - id: markdownlint-cli2
      args:
        - --config
        - .markdownlint.json
        - --fix
      files: \.md$
```

### CI/CD Pipeline

```yaml
name: Documentation Quality

on:
  pull_request:
    paths: ['docs/**/*.md']

jobs:
  markdown-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with:
          node-version: '20'
      - run: npm ci
      - run: npx markdownlint-cli2 "docs/**/*.md" --config .markdownlint.json

  link-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - name: Check links
        uses: lycheeverse/lychee-action@v1
        with:
          args: --verbose 'docs/**/*.md'
```

---

## Error Reference

### Common Errors

#### Broken Link Errors

**Broken link**

**Cause**: Target file does not exist
**Fix**: Update link path or create missing file

**Broken anchor**

**Cause**: Target file exists but anchor/header not found
**Fix**: Update anchor to match existing header ID

#### Linting Errors

**MD032 - Blank lines around lists**

**Cause**: Missing blank line before or after list
**Fix**: Run with `--fix` flag (auto-fixable)

### Troubleshooting

#### Link validation passing locally but failing in CI

**Cause**: Case sensitivity differences (macOS vs Linux)
**Solution**: Use exact case in file paths and anchors

#### Auto-fix not working

**Cause**: Complex context requires manual intervention
**Solution**: Review error message and fix manually

#### Pre-commit hook blocking commits

**Cause**: Documentation errors detected
**Solution**: Fix reported issues or skip with `git commit --no-verify` (not recommended)

---

## Best Practices

### 1. Run During Development

```bash
# Quick check during writing
/folio:docs:lint --fix
/folio:docs:check --links-only

# Full check before PR
/folio:docs:check
```

### 2. Integrate with /craft:check

```bash
/craft:check  # Runs docs validation when docs/ changed
```

### 3. Use CI/CD Validation

Add `.github/workflows/docs-quality.yml` to catch issues in PRs.

---

## See Also

- [User Guide: Documentation Quality](../guide/documentation-quality.md) - Step-by-step tutorial
- [Commands: Documentation](../commands/docs.md) - All docs commands
