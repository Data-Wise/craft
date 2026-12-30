---
title: "Recipe: Find the Right Command"
description: "Use the Hub to discover the exact Craft command for any task"
category: "cookbook"
level: "beginner"
time_estimate: "2 minutes"
related:
  - ../../commands/hub.md
  - ../../commands/overview.md
---

# Recipe: Find the Right Command

**Time:** 2 minutes
**Level:** Beginner
**Prerequisites:** Craft installed

## Problem

I want to find the right Craft command for a task without memorizing all 48 commands.

## Solution

1. **Open the Hub**

   ```bash
   /craft:hub
   ```

   Why: The Hub is a zero-maintenance command directory that auto-discovers all available commands

2. **Browse categories**

   The Hub shows top-level categories first:

   ```
   Available Categories:
     arch      Architecture analysis (4 commands)
     ci        CI/CD automation (8 commands)
     code      Code quality (13 commands)
     dist      Distribution (2 commands)
     docs      Documentation (2 commands)
     orch      Orchestration (2 commands)
     git, plan, site (1 command each)
   ```

   Why: Progressive disclosure keeps the list manageable instead of showing all 48 commands at once. The other commands, such as `/craft:check` and `/craft:test`, are top-level.

3. **Drill into a category**

   ```bash
   /craft:hub code
   ```

   Why: Shows just the commands in that category with short descriptions

   ```
   Code Commands:
     code:lint       Run code quality checks
     code:test-gen   Generate tests
     code:debug      Debug assistance
     code:refactor   Refactoring guidance
     ...
   ```

   Coverage reports come from `/craft:test --coverage`, and local CI checks from `/craft:ci:local`.

4. **View command details**

   ```bash
   /craft:hub code:lint
   ```

   Why: Shows full usage, flags, examples, and execution modes for that specific command

## Explanation

The Hub uses 3-layer progressive disclosure: **Main** (all categories) then **Category** (commands in one group) then **Detail** (full docs for one command). It reads command metadata directly from YAML frontmatter in the command files, so new commands appear automatically without any manual registry updates.

## What's Next

- [Hub Command Reference](../../commands/hub.md) -- Full Hub documentation
- [Commands Overview](../../commands/overview.md) -- All commands listed by category
- [Quick Code Checks](quick-code-checks.md) -- Run your first lint check
