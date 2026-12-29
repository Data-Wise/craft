# Command Playground

⏱️ **15 minutes** • 🟢 Beginner • ✓ Interactive learning

> **TL;DR** (30 seconds)
>
> - **What:** Interactive examples showing exactly what happens when you run craft commands
> - **Why:** Learn by seeing real command outputs and understanding the workflow
> - **How:** Follow along with each example, run the commands yourself, compare outputs
> - **Next:** Graduate to [Visual Workflows](workflows/index.md) to see how commands connect

Try these commands yourself and see the magic happen!

!!! tip "Follow Along"
    Open Claude Code in a project and run these commands as you read. The best way to learn is by doing!

---

## Scenario 1: Your First craft Command

**Goal:** See all available commands

**Command:**

```bash
/craft:hub
```

**What Happens:**

```
┌─────────────────────────────────────────────────────────────┐
│ /craft:hub - Command Discovery                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ 48 commands available across 10 categories                  │
│                                                             │
│ 🎯 SMART (4 commands)                                       │
│   /craft:do              - Universal task router            │
│   /craft:orch            - Multi-agent coordination         │
│   /craft:check           - Pre-flight validation            │
│   /craft:smart-help      - Context-aware help               │
│                                                             │
│ 📚 DOCS (2 commands)                                        │
│   /craft:docs:update     - Smart doc generation             │
│   /craft:docs:changelog  - Changelog from commits           │
│                                                             │
│ [... more categories ...]                                   │
└─────────────────────────────────────────────────────────────┘
```

**Why This Matters:**

- You can always run `/craft:hub` to see what's available
- Commands are organized by category for easy discovery
- Each command has a one-line description

---

## Scenario 2: Let AI Route Your Task

**Goal:** Add form validation to your project

**Command:**

```bash
/craft:do "add form validation"
```

**What Happens (Behind the Scenes):**

1. **Branch Check** - Checks whether your current branch allows code changes
2. **Spec Check** - Looks for an existing spec that matches the task
3. **Task Analysis** - Works out the intent and category of your request
4. **Complexity Score** - Scores the task from 0 to 10
5. **Routing** - Runs a sequence of craft commands (0-7), or hands the task to the `orchestrator-v2` agent (8-10)

**What the Routing Looks Like:**

```
Task: "add form validation"
Category: Feature Development

Commands:
   1. /craft:arch:plan       - Design the feature
   2. /craft:code:test-gen   - Generate tests
   3. dev/git skill          - Create feature branch
```

Add `--dry-run` to see the score and the planned commands without running anything.

**What You Learn:**

- One command starts the whole sequence
- The category and score decide which commands run
- You don't need to remember which command to use

---

## Scenario 3: Pre-Flight Checks

**Goal:** Make sure everything is good before committing

**Command:**

```bash
/craft:check
```

**What Happens:**

Craft shows the check plan, asks you to confirm, then runs each check:

```
╭─ /craft:check ──────────────────────────────────────╮
│ Project: aiterm (Python CLI)                       │
│ Time: 12.4s                                        │
├─────────────────────────────────────────────────────┤
│ ✓ Lint         0 issues                            │
│ ✓ Tests        135/135 passed                      │
│ ✓ Types        No errors                           │
│ ✓ Git          Clean working tree                  │
├─────────────────────────────────────────────────────┤
│ STATUS: ALL CHECKS PASSED ✓                        │
╰─────────────────────────────────────────────────────╯
```

**If Something Fails:**

The same box lists each issue, ends with `STATUS: N ISSUES FOUND`, and suggests a fix such as
`/craft:ci:fix`. `/craft:check` does not change your files.

**What You Learn:**

- Pre-flight checks catch issues early
- Failed checks come with a suggested next command
- Prevents broken commits

---

## Scenario 4: Update All Documentation

**Goal:** Update docs after adding a new feature

**Command:**

```bash
/craft:docs:update
```

**What Happens:**

```
🔍 Detecting changes...

📊 Found changes:
   - New command: /myapp:feature
   - Modified: src/api/routes.py
   - Modified: src/cli/main.py

🧠 Smart detection suggests:
   ✅ Update CLI help epilogs
   ✅ Regenerate commands reference
   ✅ Update REFCARD.md
   ⏭️  Skip: No API changes detected
   ⏭️  Skip: No guide updates needed

⚡ Executing updates...

1. Updating CLI help epilogs...
   ✅ Updated: src/cli/main.py

2. Regenerating commands reference...
   ✅ Generated: docs/reference/commands.md

3. Updating REFCARD.md...
   ✅ Added: /myapp:feature entry

4. Running validation...
   ✅ No broken links
   ✅ Navigation structure valid
   ✅ All mermaid diagrams render

🎉 Documentation updated successfully!

Changed files:
  - src/cli/main.py
  - docs/reference/commands.md
  - docs/REFCARD.md

💡 Next: Run /folio:docs:check to validate everything
```

**What You Learn:**

- Smart detection avoids unnecessary updates
- Multiple docs updated in one command
- Validation runs automatically

---

## Scenario 5: Release Workflow

**Goal:** Run a full release audit before publishing

**Command:**

```bash
/craft:check --for release
```

**What Happens:**

```
Pre-flight Check Plan:
  Project: <project-name> (<project-type>)
  Mode: <mode>
  Branch: <current-branch>
  Guard: <protection-status>
  Context: release

  Checks to run:
  1. <check-name> (<tool>)
  2. <check-name> (<tool>)
  ...

  [1/N] <check-name>... ✅ passed (X issues)
  [2/N] <check-name>... ❌ failed (Y errors)
  ...
  Results: X/N checks passed
  Issues: Y warnings, Z errors
  Next steps: [actionable recommendations]
```

**What You Learn:**

- In the release context, a failed version check blocks instead of only warning
- You see the plan and confirm it before anything runs
- The summary ends with next steps

---

## Try It Yourself

Now that you've seen how commands work, try these challenges:

!!! example "Challenge 1: Discovery"
    Run `/craft:hub` and pick 3 commands that sound interesting. Try them!

!!! example "Challenge 2: Automation"
    Run `/craft:do "improve my error handling"` and watch AI route it automatically

!!! example "Challenge 3: Workflow"
    Run `/craft:check` → fix any issues → run again until it passes

!!! example "Challenge 4: Documentation"
    With the folio plugin installed, run `/folio:docs:sync` to see if your docs are stale

---

## Common Patterns

### Before Every Commit

```bash
/craft:check                  # Quick validation
# Fix any issues that appear
git add .
git commit -m "message"
```

### After Adding a Feature

```bash
/craft:docs:update            # Update all docs
/craft:check                  # Validate everything
```

### Before a Release

```bash
/craft:check --for release    # Full audit
/craft:docs:changelog         # Generate changelog
# Create release when checks pass
```

### When Stuck

```bash
/craft:smart-help                   # Context-aware suggestions
/craft:do "what you want"     # Let AI figure it out
```

---

## What's Next?

You've seen individual commands in action. Now learn how they work together:

<div class="grid cards" markdown>

- :bar_chart:{ .lg .middle } **[Visual Workflows](workflows/index.md)**

    See 5 complete workflows with diagrams

- :books:{ .lg .middle } **[Commands Overview](commands/overview.md)**

    Explore all 48 commands organized by category

- :rocket:{ .lg .middle } **[Quick Reference](REFCARD.md)**

    Command cheat sheet for quick lookup

- :brain:{ .lg .middle } **[ADHD Guide](ADHD-QUICK-START.md)**

    Optimized learning path (under 2 minutes)

</div>
