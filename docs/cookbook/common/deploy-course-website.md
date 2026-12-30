---
title: "Recipe: Deploy Course Website"
description: "Safely publish course site updates with preview-before-publish workflow"
category: "cookbook"
level: "beginner"
time_estimate: "3 minutes"
related:
  - ../../commands/site.md
---

# Recipe: Deploy Course Website

**Time:** 3 minutes
**Level:** Beginner
**Prerequisites:** Course/docs site (Quarto, MkDocs, or pkgdown)

## Problem

I want to safely publish course website updates to GitHub Pages without breaking existing content.

## Solution

1. **Preview changes locally**

   ```bash
   mkdocs build --strict   # MkDocs
   quarto render           # Quarto
   ```

   Why: Builds the site locally so you can review changes before publishing

2. **Check for issues**

   ```bash
   /folio:docs:check
   ```

   Why: Finds broken links, stale pages, and navigation problems

3. **Preview the deployment**

   ```bash
   /craft:site:deploy --dry-run
   ```

   Why: Shows the site type, target branch, and pre-deployment checks without pushing

4. **Deploy to GitHub Pages**

   ```bash
   /craft:site:deploy
   ```

   Why: Publishes the site to GitHub Pages

5. **Verify deployment**
   - Check the deployment URL (shown in output)
   - Verify all pages load correctly
   - Test navigation and links

## Explanation

`/craft:site:deploy` works in two stages:

1. **Pre-deployment checks:**
   - The site is built (the output directory exists)
   - Git status (uncommitted changes)
   - A git remote is configured
   - GitHub Pages is enabled

2. **Build and deploy:**
   - Detects the site type (Quarto, MkDocs, pkgdown)
   - Runs the matching deploy command: `quarto publish gh-pages` or `mkdocs gh-deploy`; for pkgdown it pushes the `docs/` folder
   - Shows the live site URL

## Variations

- **Preview without deploying:**

  ```bash
  /craft:site:deploy --dry-run
  ```

  Use when you want to review the deployment plan but not publish yet

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Broken links detected" | Run `/folio:docs:check` to see which links are broken, fix them, then retry |
| "Working directory not clean" | Commit or stash your changes before deploying |
| "Build failed" | Check build output for errors, fix issues, then retry |
| "Permission denied (GitHub Pages)" | Verify repository settings: Settings → Pages → Source is set to `gh-pages` branch |
| "404 after deployment" | GitHub Pages can take 1-2 minutes to update; wait and refresh |
| "Old content still showing" | Clear browser cache or try incognito mode |

## Related

- [Site Commands](../../commands/site.md) — Deploy
