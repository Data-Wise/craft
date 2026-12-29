---
title: "Recipe: Update a Single Documentation Section"
description: "Refresh documentation for one specific area using the docs update command"
category: "cookbook"
level: "beginner"
time_estimate: "3 minutes"
related:
  - ../../commands/docs.md
  - ../../guide/documentation-quality.md
---

# Recipe: Update a Single Documentation Section

**Time:** 3 minutes
**Level:** Beginner
**Prerequisites:** Craft installed, MkDocs project with existing docs

## Problem

I want to update the documentation for one specific area of my project without regenerating everything.

## Solution

1. **Check which docs are outdated**

   ```bash
   /folio:docs:check
   ```

   Why: Reports stale docs and broken links so you know where to focus. Use `/folio:docs:lint` for formatting issues.

2. **Update a specific documentation category**

   ```bash
   /craft:docs:update --category=command_counts
   ```

   Why: Updates only that category, leaving everything else untouched. The categories are `badges`, `version_refs`, `command_counts`, `feature_status`, `broken_links`, `gif_regen`, `changelog`, `navigation`, `help_files`, and `tutorial_updates`

3. **Review the proposed changes**

   To see the changes before anything is written, preview them first:

   ```bash
   /craft:docs:update --category=command_counts --dry-run
   ```

   Why: You see what would change, so you stay in control

4. **Verify the result**

   ```bash
   /folio:docs:check
   ```

   Why: Re-running the check confirms the issues are resolved and no new problems were introduced

## Explanation

`/craft:docs:update` scans the project for outdated documentation and groups what it finds into categories. `--category` limits the run to one of them. Without it, the command shows everything it detected and asks how to proceed: category by category, auto-apply the safe categories, or preview only.

## What's Next

- [Docs Commands Reference](../../commands/docs.md) -- Full documentation command suite
- [Documentation Quality Guide](../../guide/documentation-quality.md) -- Best practices for project docs
- [Check Code Quality Before Commit](check-code-quality-before-commit.md) -- Validate everything before committing
