# Documentation Quality User Guide

> **TL;DR** (2 minutes)
>
> - **Step 1**: Run `/folio:docs:lint --fix` to auto-fix markdown issues
> - **Step 2**: Run `/folio:docs:check` to validate all links
> - **Goal**: Zero broken links and consistent markdown quality

Complete tutorial for checking documentation quality with the folio plugin's docs commands and Craft.

!!! info "Related Documentation"
    - **[API Reference](../reference/documentation-quality.md)** - Technical details of quality checks and validation rules

## What You'll Learn

By the end of this guide, you'll know how to:

1. ✅ Validate markdown quality and auto-fix common issues
2. ✅ Check for broken internal links
3. ✅ Set up pre-commit hooks for automatic validation
4. ✅ Integrate documentation checks into your workflow
5. ✅ Troubleshoot common documentation errors

**Time estimate:** 15 minutes

---

## Prerequisites

### Required

- Craft plugin installed and configured
- The folio plugin, which provides the `/folio:docs:*` commands
- Documentation in `docs/` directory
- Node.js 16+ (for markdown tooling)

### Installation

```bash
# Install pinned markdown dependencies from lockfile (recommended)
npm ci

# Or install markdownlint manually
npm install --save-dev markdownlint-cli2

# Link checking uses Lychee (same tool as CI) — install via Homebrew
brew install lychee

# Or just run the lint command: it falls back to npx if markdownlint-cli2 is missing
/folio:docs:lint
```

### Check Installation

```bash
# Verify tools are available
npx markdownlint-cli2 --version
lychee --version
```

---

## Getting Started

### Step 1: Understand Your Documentation Quality

Let's start by checking the current state of your documentation.

#### Run Initial Lint Check

```bash
/folio:docs:lint
```

**What to expect:**

- List of markdown quality issues
- The file, line and rule for each issue
- How many issues can be fixed automatically

#### Run Initial Link Check

```bash
/folio:docs:check
```

**What to expect:**

- Validation of internal and external links
- Stale-page, navigation and Mermaid checks
- Safe fixes applied automatically
- List of broken links (if any)
- File and line numbers for errors

---

## Auto-fixing Common Issues

### Step 2: Auto-fix Safe Issues

Many markdown quality issues can be fixed automatically:

```bash
/folio:docs:lint --fix
```

**Auto-fixed issues include:**

- ✅ Trailing spaces removed
- ✅ Hard tabs converted to spaces
- ✅ Multiple blank lines reduced
- ✅ Blank lines added around lists and code fences
- ✅ **List spacing normalized to 1 space after markers** (MD030)
- ✅ **List markers changed to dash consistently** (MD004)

### Preview Before Fixing

`/folio:docs:lint --fix` shows the files and changes first, then asks before it
applies them.

---

## Fixing Manual Issues

### Step 3: Address Remaining Issues

Some issues need a manual fix because they depend on context. Others are fixed by `--fix`, but it helps to know them:

#### MD032: Blank Lines Around Lists

**Error:**

```
docs/guide/tutorial.md:23:1: MD032 - Blank lines around lists
```

**Fix:** Add blank line before and after list:

**Before:**

```markdown
Here's what you need:
- Item 1
- Item 2
Then do this...
```

**After:**

```markdown
Here's what you need:

- Item 1
- Item 2

Then do this...
```

**Auto-fix:** Run `/folio:docs:lint --fix`.

#### MD011: Reversed Link Syntax

**Error:**

```
docs/commands/git.md:15:45: MD011 - Reversed link syntax
```

**Fix:** Correct link format:

**Before:**

```markdown
See (advanced usage)[./guide.md] for details
```

**After:**

```markdown
See [advanced usage](./guide.md) for details
```

#### MD042: Empty Links

**Error:**

```
docs/guide/tutorial.md:67:12: MD042 - Empty link URL
```

**Fix:** Add URL or remove link:

**Before:**

```markdown
Check the [documentation]() for more info
```

**After:**

```markdown
Check the [documentation](./reference.md) for more info
```

#### MD030: List Marker Spacing

**Error:**

```
docs/guide/tutorial.md:45:1: MD030 - Spaces after list markers
```

**Fix:** Use exactly 1 space after list markers:

**Before:**

```markdown
-  Item with 2 spaces
1.  Ordered with 2 spaces
```

**After:**

```markdown
- Item with 1 space
1. Ordered with 1 space
```

**Auto-fix:** Run `/folio:docs:lint --fix` to automatically normalize spacing.

---

#### MD004: Consistent List Markers

**Error:**

```
docs/guide/tutorial.md:67:1: MD004 - Unordered list style
```

**Fix:** Use `-` (dash) consistently, not `*` (asterisk) or `+` (plus):

**Before:**

```markdown
* Item with asterisk
+ Item with plus
- Item with dash
```

**After:**

```markdown
- Item with dash
- Item with dash
- Item with dash
```

**Auto-fix:** Run `/folio:docs:lint --fix` to automatically change markers to `-`.

---

## Validating Internal Links

### Step 4: Check All Links

Ensure all documentation links work:

```bash
/folio:docs:check
```

#### Understanding Link Validation

**Links checked:**

- ✅ Relative paths: `./other.md`, `../parent.md`
- ✅ Absolute paths: `/docs/commands/git.md`
- ✅ File existence
- ✅ External URLs

### Fixing Broken Links

#### Scenario 1: File Moved or Renamed

**Error:**

```
docs/guide/tutorial.md:15:1: Broken link → ../commands/old-name.md
```

**Fix:**

1. Find the file's new location
2. Update the link path
3. Re-run validation

```bash
# After fixing
/folio:docs:check
```

#### Scenario 2: Broken Anchor

**Error:**

```
docs/commands/git.md:42:3: Broken anchor → tutorial.md#getting-started
```

**Fix:**

1. Open target file (`tutorial.md`)
2. Find the correct heading
3. Update anchor (use lowercase with hyphens)

**Example:**

```markdown
# Getting Started with Craft  →  #getting-started-with-craft
## Quick Start              →  #quick-start
### Step 1: Install        →  #step-1-install
```

### Anchor Checks

`/folio:docs:check` also validates anchors, both across files
(`file.md#heading`) and within one page (`#heading`).

---

## Workflow Integration

### Step 5: Integrate with /craft:check

The `/craft:check` command includes documentation checks when docs change:

```bash
/craft:check
```

**Benefits:**

- Automatic validation before commits
- Catches issues early in development
- No need to remember separate commands

### Daily Workflow

**Recommended workflow:**

```bash
# 1. Edit documentation
vim docs/guide/tutorial.md

# 2. Auto-fix issues
/folio:docs:lint --fix

# 3. Validate links
/folio:docs:check

# 4. Commit changes
git add docs/
git commit -m "docs: update tutorial guide"
```

---

## Pre-commit Hook Automation

### How Pre-commit Hooks Work

Craft's own repository ships a `.pre-commit-config.yaml` you can copy from.
On changed Markdown files it runs:

- `markdownlint-cli2 --fix` with `.markdownlint.json`
- An emoji-attribute spacing check
- Mermaid diagram validation

It does not check links. Run `/folio:docs:check` for that.

Turn the hooks on once per clone:

```bash
pip install pre-commit && pre-commit install
```

### If the Hook Stops Your Commit

The commit stops when a hook changes a file or finds an issue it cannot fix.
Fix anything reported, stage the files again, and retry:

```bash
# Fix the issues
vim docs/guide/tutorial.md

# Stage fixes
git add docs/guide/tutorial.md

# Retry commit
git commit -m "docs: add new guide"
```

### Bypass Hooks (Emergency Only)

**Skip validation (not recommended):**

```bash
git commit --no-verify -m "docs: emergency fix"
```

⚠️ **Warning**: Only use `--no-verify` in emergencies. Pre-commit hooks prevent broken docs from entering your history.

---

## CI/CD Integration

### Step 6: Add GitHub Actions Workflow

Validate documentation in pull requests automatically.

#### Create Workflow File

Create `.github/workflows/docs-quality.yml`:

```yaml
name: Documentation Quality

on:
  pull_request:
    paths:
      - 'docs/**/*.md'
      - 'README.md'
      - 'CLAUDE.md'
  push:
    branches: [main, dev]

jobs:
  markdown-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Lint markdown files
        run: npx markdownlint-cli2 "docs/**/*.md" "*.md"

  link-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Check documentation links
        uses: lycheeverse/lychee-action@v1
        with:
          args: --verbose --no-progress docs/**/*.md README.md
          fail: true

  summary:
    runs-on: ubuntu-latest
    needs: [markdown-lint, link-check]
    if: always()
    steps:
      - name: Documentation quality summary
        run: |
          echo "✅ Documentation quality checks complete"
```

#### What This Does

**On every PR:**

- ✅ Lints all markdown files
- ✅ Checks all links (including external)
- ✅ Blocks merge if errors found
- ✅ Shows errors in PR checks

**Benefit:** Catch documentation issues before they reach main branch.

---

## Advanced Usage

### Check Specific Files

```bash
# Single file
/folio:docs:lint docs/guide/tutorial.md

# Directory
/folio:docs:lint docs/guide/
```

`/folio:docs:check` always scans the whole `docs/` tree.

---

## Troubleshooting

### Common Issues

#### "Command not found: markdownlint-cli2"

**Solution:**

```bash
npm ci  # Install from lockfile (recommended)
# Or: npm install --save-dev markdownlint-cli2
```

#### "Link validation passing locally but failing in CI"

**Cause:** Case sensitivity (macOS vs Linux)

**Solution:** Use exact case in file names and paths:

```markdown
# Wrong (if file is Readme.md)
[link](readme.md)

# Correct
[link](Readme.md)
```

#### "Auto-fix not working on specific issue"

**Cause:** Issue requires manual intervention

**Solution:** Read error message and fix manually:

```bash
/folio:docs:lint docs/file.md  # Show the remaining issues
```

#### "Pre-commit hook blocking all commits"

**Temporary solution:**

```bash
git commit --no-verify -m "message"
```

**Permanent solution:** Fix documentation issues or disable hooks:

```bash
chmod -x .git/hooks/pre-commit  # Disable
chmod +x .git/hooks/pre-commit  # Re-enable
```

---

## Best Practices

### Daily Development

```bash
# Before starting work
/craft:check

# While writing
/folio:docs:lint --fix  # Run frequently

# Before committing
/folio:docs:check
```

### Before Pull Requests

```bash
# Comprehensive check
/folio:docs:lint
/folio:docs:check

# If all passes, create PR
gh pr create
```

### Team Workflow

1. **Enable pre-commit hooks** on all machines
2. **Add CI workflow** to repository
3. **Document conventions** in CONTRIBUTING.md
4. **Review docs changes** in PRs carefully

---

## Quick Reference Card

| Task | Command |
|------|---------|
| Quick lint check | `/folio:docs:lint` |
| Auto-fix safe issues | `/folio:docs:lint --fix` |
| Check all links | `/folio:docs:check` |
| Lint one file or directory | `/folio:docs:lint docs/guide/` |
| Integrated validation | `/craft:check` (includes docs checks when docs change) |

---

## Next Steps

### Learn More

- [API Reference](../reference/documentation-quality.md) - Complete command reference

### Get Help

Command documentation lives in the
[folio repository](https://github.com/Data-Wise/folio): see
`commands/docs/lint.md` and `commands/docs/check.md`.

### Provide Feedback

Found a bug or have a suggestion?

- Open an issue on GitHub
- Contribute improvements via PR
- Share your use cases

---

## Summary

You've learned how to:

✅ **Validate markdown quality** with `/folio:docs:lint`
✅ **Auto-fix common issues** with `--fix` flag
✅ **Check internal links** with `/folio:docs:check`
✅ **Set up pre-commit hooks** for automatic validation
✅ **Integrate with CI/CD** for PR validation
✅ **Troubleshoot common issues** effectively

**Your documentation quality is now automated!** 🎉
