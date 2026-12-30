# Tutorial: Post-Merge Documentation Pipeline

> **What you'll learn:** How to use the `--post-merge` flag to automatically update documentation after merging a PR.
>
> **Level:** Intermediate
>
> **Time:** 10-15 minutes
>
> **Prerequisites:** Basic understanding of git workflows and PR merging

---

## What You'll Learn

1. When to use the post-merge pipeline
2. What gets auto-fixed vs what requires manual input
3. How to handle each of the 9 detection categories
4. How to validate results and commit changes
5. Troubleshooting common issues

---

## Overview

After merging a feature PR, documentation often needs updates across multiple files: version numbers, command counts, navigation entries, help files, and more. The post-merge pipeline fixes the safe categories for you and asks about the rest.

**The 5-Phase Pipeline:**

```
Phase 1: Auto-detect (9 categories)
Phase 2: Auto-fix safe categories (no prompts)
Phase 3: Prompt for manual categories
Phase 4: Lint + validate
Phase 5: Summary
```

---

## Part 1: When to Use --post-merge

### Scenario: You Just Merged a PR

```bash
# You just merged PR #42 "feat: add authentication system"
git checkout dev
git pull origin dev

# Run the post-merge pipeline
/craft:docs:update --post-merge
```

!!! note "The live site updates at the next release"
    The docs site deploys from `main`. On any other branch the command warns you that changes won't reach the live site until the next dev→main release. Preview locally with `mkdocs serve`.

### What Triggers Auto-Detection

The pipeline scans the merged changes and detects:

- **Version references** — Mentions of old version numbers
- **Command counts** — "97 commands" when you now have 100
- **Navigation entries** — New pages not in mkdocs.yml
- **Broken links** — Changed file paths
- **Help files** — New commands without help docs
- **Tutorials** — Features without step-by-step guides
- **Changelog** — PR description should be in CHANGELOG.md
- **GIF regeneration** — Changed commands need new GIF demos
- **Feature status** — New features to add to status matrix

---

## Part 2: Phase 1 - Detection

### Step 2.1: Read the Detection Report

After running `/craft:docs:update --post-merge`, you'll see a categorized report:

```
Post-Merge Documentation Scan:
  Merge: PR #42 "feat: add auth system" → dev
  Changed files: 15
  New commands: 3
  Version bump: v2.8.1 → v2.9.0

  Detected categories:
  [AUTO]   Version references — 12 files
  [AUTO]   Command counts — 4 files
  [AUTO]   Navigation entries — 2 new pages
  [AUTO]   Broken links — 1 link
  [MANUAL] Help files — 3 new commands
  [MANUAL] Tutorial updates — 1 tutorial
  [MANUAL] Changelog draft — from PR description
  [SKIP]   GIF regeneration — no changes detected
  [SKIP]   Feature status — no changes detected
```

**Key insight:** `[AUTO]` categories will be fixed automatically in Phase 2. `[MANUAL]` categories will prompt you in Phase 3.

---

## Part 3: Phase 2 - Auto-Fix

### Step 3.1: Auto-Fix Runs Silently

No prompts are shown for safe categories:

```
Auto-fixing safe categories...
[1/4] Version references... ✅ updated 12 files (v2.8.1 → v2.9.0)
[2/4] Command counts... ✅ updated 4 files (97 → 100 commands)
[3/4] Navigation entries... ✅ added 2 pages to mkdocs.yml
[4/4] Broken links... ✅ fixed 1 link
```

**What's happening behind the scenes:**

| Category | How it works |
|----------|--------------|
| **Version references** | Regex find-replace across all docs |
| **Command counts** | Count `commands/**/*.md` files, update all mentions |
| **Navigation entries** | Parse mkdocs.yml, insert new entries |
| **Broken links** | Resolve the changed file paths, update the links |

---

## Part 4: Phase 3 - Manual Categories

### Step 4.1: Help File Generation

Now you're prompted for categories requiring judgment:

```
? 3 new commands need help documentation. How should I handle them?
  > Generate all (Recommended)
    Generate one at a time
    Skip for now
```

**Recommendation:** Choose "Generate all" for consistency.

**"Generate all"** creates a help file for each new command. **"Generate one at a time"** lets you review each file before the next one. The help page template is `templates/docs/HELP-PAGE-TEMPLATE.md`.

### Step 4.2: Changelog Update

The changelog gets its own prompt:

```
? Draft changelog from PR description?
```

Accept it, then check the wording and the section before you commit.

### Step 4.3: Tutorials, GIFs, and Feature Status

Each remaining manual category that was detected also gets one prompt:

| Category | Prompt |
|----------|--------|
| **Tutorials** | "N tutorials reference changed APIs. Update?" |
| **GIF regeneration** | "N GIFs show changed commands. Regenerate?" |
| **Feature status** | "Update feature matrix for completed work?" |

---

## Part 5: Phases 4-5 - Validation and Summary

### Step 5.1: Validation

```
Validation:
[1/3] Markdown lint... ✅ 0 issues
[2/3] Internal links... ✅ all resolved
[3/3] Count validation... ✅ matches
```

Next, the pipeline runs a staleness check and shows its traffic-light summary:

```bash
./scripts/docs-staleness-check.sh --non-interactive
```

Any YELLOW or RED phase is listed in the summary as an item that needs attention.

### Step 5.2: Final Summary

```
Post-Merge Documentation Update Complete:

Auto-fixed: 4 categories (19 files changed)
Manual: 3 categories (3 files created)
Skipped: 2 categories (no changes needed)
Validation: ✅ all checks passed

Next: Review changes and commit
```

Then, in your terminal:

```bash
# 1. Review changes
git diff

# 2. Test the docs build
mkdocs build

# 3. Commit
git add <changed-files>
git commit -m "docs: post-merge updates for PR #42"
```

---

## Part 6: Dry Run Mode

### Step 6.1: Preview Before Applying

Want to see what would change without actually changing it?

```bash
/craft:docs:update --post-merge --dry-run
```

This shows the detection report and what each phase would change. No files are modified. Run it again without `--dry-run` to apply.

---

## Part 7: Troubleshooting

### Issue: "No changes detected"

**Cause:** The merge commit didn't introduce detectable changes.

**Solution:**

```bash
# Run the full cycle regardless of detection
/craft:docs:update --force

# Or update one category at a time
/craft:docs:update --category=version_refs
```

### Issue: "Auto-fix failed for version references"

**Cause:** Ambiguous version strings or non-standard formatting.

**Solution:**

```bash
# Check what it tried to replace
git diff

# Manually fix any missed occurrences, then re-run
/craft:docs:update --category=version_refs
```

### Issue: "Help file generation created duplicates"

**Cause:** Command already had a help file.

**Solution:**

```bash
# Revert the duplicates
git checkout -- docs/commands/duplicate.md

# Skip help file generation
# Next time, choose "Skip for now" when prompted
```

---

## Part 8: Category Reference

### Safe Categories (Auto-Fix)

These are always safe to auto-fix without prompts:

| Category | What changes | Risk |
|----------|-------------|------|
| **Version references** | v2.8.1 → v2.9.0 across all docs | None — simple string replace |
| **Command counts** | "97 commands" → "100 commands" | None — calculated from filesystem |
| **Navigation entries** | Add new pages to mkdocs.yml | Low — check the position in the nav |
| **Broken links** | Fix renamed file references | Low — check the new targets |

### Manual Categories (Require Prompts)

These need human judgment:

| Category | Why manual | Example |
|----------|-----------|---------|
| **Help files** | Template choice, content structure | Use short or long template? |
| **Tutorials** | Scope and depth | 5 steps or 10 steps? |
| **Changelog** | Categorization, wording | Feature or enhancement? |
| **GIF regeneration** | Which commands, recording setup | Need terminal setup first |
| **Feature status** | Completeness percentage, notes | 80% or 90% complete? |

---

## Summary

You've learned:

- When to run `--post-merge` (after merging a PR to dev or main)
- What the 5-phase pipeline does (detect, auto-fix, prompt, validate, summarize)
- Which categories are safe for auto-fix (version, counts, nav, links)
- How to handle manual categories (help, changelog, tutorials)
- How to use dry-run mode to preview changes
- How to troubleshoot common issues

---

## Next Steps

- **Command reference:** [/craft:docs:update](../commands/docs/update.md) — Full flag documentation
- **Pattern guide:** [Interactive Commands Guide](../guide/interactive-commands.md) — How this pattern works across all commands
- **Advanced:** [Documentation Quality Guide](../guide/documentation-quality.md) — Best practices for documentation
- **Quick reference:** [Docs Update Refcard](../reference/REFCARD-DOCS-UPDATE.md) — All flags and options
