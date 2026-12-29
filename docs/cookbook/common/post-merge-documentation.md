---
title: "Recipe: Post-Merge Documentation Update"
description: "Automatically update documentation after merging feature branches"
category: "cookbook"
level: "beginner"
time_estimate: "3-5 minutes"
related:
  - ../../commands/docs/update.md
  - ../../tutorials/TUTORIAL-post-merge-pipeline.md
  - ../../reference/REFCARD-DOCS-UPDATE.md
---

# Recipe: Post-Merge Documentation Update

**Time:** 3-5 minutes
**Level:** Beginner
**Prerequisites:** Just merged a feature branch to dev/main
**NEW:** v2.9.0 - Automated 5-phase documentation pipeline

## Problem

I just merged a feature branch and need to update documentation to reflect the changes. I want an automated workflow that catches stale docs, broken links, and missing updates.

## Solution

1. **Run post-merge documentation update (v2.9.0)**

   ```bash
   /craft:docs:update --post-merge
   ```

   **What happens (v2.9.0 automated pipeline):**

   ```text
   PR merged
     → Phase 1: Auto-detect
     → Phase 2: Auto-fix safe categories (no prompts)
     → Phase 3: Prompt for manual categories
     → Phase 4: Lint + validate
     → Phase 5: Summary
   ```

2. **Review what was detected (Phase 1)**

   The pipeline scans the merged changes and labels each category:

   ```text
   Post-Merge Documentation Scan:
     Merge: PR #<N> "<title>" → <base-branch>
     Changed files: <N>

     Detected categories:
     [AUTO]   Version references — <N> files
     [AUTO]   Command counts — <N> files
     [AUTO]   Navigation entries — <N> new pages
     [AUTO]   Broken links — <N> links
     [MANUAL] Help files — <N> new commands
     [MANUAL] Changelog draft — from PR description
     [SKIP]   Feature status — no changes detected
   ```

3. **Let it fix the safe categories (Phase 2)**

   Version references, command counts, navigation entries, and broken links are fixed without prompts.

4. **Answer the manual prompts (Phase 3)**

   Each manual category gets its own question. For help files, for example, you can generate all of them, generate one at a time, or skip for now.

5. **Check validation (Phase 4)**

   The pipeline runs Markdown lint, internal link checks, and count validation, then reports any remaining staleness.

6. **Read the summary and commit (Phase 5)**

   The summary lists what was auto-fixed, what you handled manually, and what was skipped. Review the changes with `git diff`, then commit.

## Explanation

### 5-Phase Pipeline (v2.9.0)

The post-merge documentation update runs an automated pipeline:

**Phase 1: Auto-Detect**

- Scans the files changed in the merge
- Labels each documentation category as automatic, manual, or skipped

**Phase 2: Auto-Fix Safe Categories**

- Version references: replaces old version strings
- Command counts: recalculated from `commands/`
- Navigation entries: adds new pages to `mkdocs.yml`
- Broken links: updates changed file paths

**Phase 3: Prompt for Manual Categories**

- Help files, tutorials, changelog, GIFs, and feature status
- One question per category

**Phase 4: Lint and Validate**

- Markdown lint, internal links, and count validation
- Staleness check with `scripts/docs-staleness-check.sh`

**Phase 5: Summary**

- Lists what was fixed, created, and skipped

### Why Use --post-merge?

Without --post-merge:

- `/craft:docs:update` detects what needs updating across the project and asks how to proceed

With --post-merge:

- Works from the merged changes
- Fixes the safe categories without prompts
- Asks only about the categories that need your judgment

## Variations

- **Dry-run to preview changes:**

  ```bash
  /craft:docs:update --post-merge --dry-run
  ```

  Shows what would be fixed without making changes

- **Non-interactive:**

  ```bash
  /craft:docs:update --post-merge --auto-yes
  ```

  Approves all updates without prompts (use with caution)

- **One category only:**

  ```bash
  /craft:docs:update --category=broken_links
  ```

  Updates a single category instead of running the whole pipeline

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Broken links that are intentional" | Some links are meant to be broken (test fixtures); add them to `.linkcheck-ignore` |
| "Auto-fix changed wrong content" | Review git diff, revert if needed, file issue for improvement |
| "Too many manual prompts" | Choose "Skip for now" and come back to them later |
| "Want to skip confirmations" | Use the `--auto-yes` flag for non-interactive mode |

## Integration with Git Workflow

### After Feature Merge

```bash
# Merge feature to dev
gh pr merge 123 --squash

# Update documentation
/craft:docs:update --post-merge

# Review and commit
git diff                    # Review auto-fixes
git add -u                  # Stage documentation updates
git commit -m "docs: post-merge documentation update"
git push
```

### After Release Merge

```bash
# Merge dev to main
gh pr merge 456 --merge

# Update documentation
/craft:docs:update --post-merge
```

If your repository deploys its docs from CI on pushes to `main`, as craft's does, the site updates when the changes reach `main`. Otherwise run `/craft:site:deploy`.

## Example: Complete Post-Merge Workflow

```bash
# Scenario: Just merged feature/new-command to dev

# Step 1: Run post-merge pipeline
/craft:docs:update --post-merge

# Step 2: Phase 1 lists the detected categories
# - [AUTO]   Command counts, navigation entries, broken links
# - [MANUAL] Help files for the new command

# Step 3: Phase 2 fixes the [AUTO] categories without prompts

# Step 4: Phase 3 asks how to handle help files
# Choose: Generate all

# Step 5: Phase 4 lints and validates

# Step 6: Phase 5 prints the summary

# Step 7: Make any manual edits

# Step 8: Commit changes
git diff                    # Review all changes
git add -u
git commit -m "docs: post-merge update for new-command feature"
git push
```

## Related

- [Docs Update Command](../../commands/docs/update.md) — Full command reference
- [Post-Merge Pipeline Tutorial](../../tutorials/TUTORIAL-post-merge-pipeline.md) — Detailed guide
- [Docs Update Reference](../../reference/REFCARD-DOCS-UPDATE.md) — Quick reference
- [Git Workflow](../../workflows/git-feature-workflow.md) — Feature branch workflow
