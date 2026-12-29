# Tutorial: CLAUDE.md Management Workflows

> **Complete guide** to creating, maintaining, and optimizing CLAUDE.md files with craft's `claude-md-lifecycle` skill.

**Table of Contents:**

1. [Getting Started](#getting-started)
2. [Workflow 1: New Project Setup](#workflow-1-new-project-setup)
3. [Workflow 2: Maintenance & Updates](#workflow-2-maintenance-and-updates)
4. [Workflow 3: Section Editing](#workflow-3-section-editing)
5. [Workflow 4: Template Customization](#workflow-4-template-customization)
6. [Workflow 5: Layered Architecture](#workflow-5-layered-architecture)
7. [Advanced Patterns](#advanced-patterns)
8. [Troubleshooting](#troubleshooting)

---

## Getting Started

### What is CLAUDE.md?

CLAUDE.md is a knowledge file that provides Claude Code with project-specific context:

- Project structure and key files
- Custom commands and workflows
- Development conventions
- Build/test/deployment instructions
- Current status and progress

### The claude-md-lifecycle Skill

You manage CLAUDE.md with plain requests. Type the request in Claude Code and the skill picks the matching phase:

| Say | What it does |
|-----|--------------|
| "create a CLAUDE.md for this project" | Create the file from a template |
| "sync CLAUDE.md" | Update version and counts, then audit; fix or optimize if you ask |
| "edit the Testing section of CLAUDE.md" | Edit one section, with a preview |

The skill previews new files and section edits before it writes them.

---

## Workflow 1: New Project Setup

**Goal:** Create a well-structured CLAUDE.md from scratch in 5 minutes.

### Step 1: Navigate to Project

```bash
cd ~/projects/dev-tools/my-craft-plugin
```

### Step 2: Scaffold from Template

```text
create a CLAUDE.md for this project
```

**What happens:**

1. **Project Type Detection**

```text
Detecting project type...

Found indicators:
  .claude-plugin/plugin.json  (craft plugin)
  commands/ directory         (51 commands)
  skills/ directory           (8 skills)
  agents/ directory           (3 agents)
  tests/ directory            (127 test files)

Detected: craft-plugin

Template: plugin-template.md
```

2. **Variable Auto-Population**

```text
Extracting variables from project...

From plugin.json:
  name: my-craft-plugin
  version: 1.0.0
  description: Development workflow automation

From filesystem:
  commands: 51
  skills: 8
  agents: 3
  tests: 127

From git:
  repo: github.com/user/my-craft-plugin
  branch: main

Auto-populated: 18/18 variables (100%)
```

3. **Preview Generated File**

```text
Preview: CLAUDE.md (142 lines)

# CLAUDE.md - My Craft Plugin

> Development workflow automation

**51 commands** · **8 skills** · **3 agents** · [Docs](https://user.github.io/my-craft-plugin)

## Quick Commands

| Task | Shell | Craft |
|------|-------|-------|
| Run tests | `python3 -m pytest` | `/craft:test` |
| Lint code | `ruff check .` | `/craft:code:lint` |
...

  Proceed with file creation?
  y            - Create the file
  n            - Cancel without creating
  edit         - Modify before creating
  preview-full - Show the complete content
```

4. **Confirmation and Creation**

```text
Created: CLAUDE.md (142 lines)

Summary:
  18 variables populated automatically
  3 sections: Quick Commands, Project Structure, Git Workflow
  0 TODOs (all auto-filled)

Next steps:
  1. Review: cat CLAUDE.md
  2. Customize: ask "edit the Quick Commands section of CLAUDE.md"
  3. Validate: ask "sync CLAUDE.md"
```

### Step 3: Customize Key Sections

```text
edit CLAUDE.md sections
```

**Interactive section selection:**

```text
CLAUDE.md sections (8 total):

1. Quick Commands (12 commands)
2. Project Structure (5 directories)
3. Git Workflow (3 sections)
4. Development (2 sections)
5. Testing (1 section)
6. Troubleshooting (5 items)
7. Integration (2 sections)
8. Links (4 links)

Which section to edit? (1-8, all, cancel): 1
```

**Edit in preferred editor:**

```text
Opening section: Quick Commands

Editor: iA Writer (default)
Tip: To use VS Code, say "open it in VS Code"

[Opens in iA Writer...]

When done:
  - Save file (⌘S)
  - Return to Claude Code
  - Type "done"
```

### Step 4: Validate

```text
sync CLAUDE.md
```

**Validation results:**

```text
AUDIT RESULTS

File: CLAUDE.md (142 lines)
Last modified: 30 seconds ago

Checks:
  Version sync         (from plugin.json)
  Command coverage     (51/51 documented)
  Required sections    (8/8 present)
  Broken links         (0 found)
  Status alignment     (matches .STATUS)

Results:
  0 errors
  0 warnings

Status: PASSED
```

### Step 5: Commit

```bash
git add CLAUDE.md
git commit -m "docs: add CLAUDE.md with auto-populated template"
```

**Complete workflow time:** ~5 minutes

---

## Workflow 2: Maintenance and Updates

**Goal:** Keep CLAUDE.md current as project evolves.

### When to Run

- After adding/removing commands
- After version bumps
- Before releases
- Weekly maintenance

### Step 1: Check Current Status

```text
sync CLAUDE.md, preview only
```

**Typical results after active development:**

```text
AUDIT RESULTS

File: CLAUDE.md (142 lines)
Last modified: 2 weeks ago

Issues Found:

ERRORS (2):
  Line 45: Command `/craft:old-command` no longer exists
  Line 78: Broken link to docs/removed-guide.md

WARNINGS (3):
  Version mismatch: CLAUDE.md says v1.0.0, plugin.json says v1.2.0
  Progress drift: CLAUDE.md says 60%, .STATUS says 85%
  Missing commands: 3 new commands not documented

INFO (1):
  File length: 142 lines (budget: 150)
```

### Step 2: Auto-Fix Common Issues

```text
sync CLAUDE.md and fix the issues you find
```

**Fix process:**

```text
Auto-fixing issues...

Fix 1/5: Remove stale command reference
  Line 45: `/craft:old-command`
  Action: Remove from Quick Commands table
  Status: FIXED

Fix 2/5: Remove broken link
  Line 78: docs/removed-guide.md
  Action: Remove link reference
  Status: FIXED

Fix 3/5: Update version
  Current: v1.0.0
  Actual: v1.2.0 (from plugin.json)
  Action: Update version number
  Status: FIXED

Fix 4/5: Sync progress
  Current: 60%
  Actual: 85% (from .STATUS)
  Action: Update progress percentage
  Status: FIXED

Fix 5/5: Add new commands (MANUAL)
  Missing: /craft:new-feature, /craft:validate, /craft:analyze
  Action: Ask Claude to add them to Quick Commands
  Status: SKIPPED (manual)

Summary:
  4 fixed automatically
  1 requires manual action
```

### Step 3: Update with New Commands

```text
add the new commands to the Quick Commands section of CLAUDE.md, then sync CLAUDE.md
```

**Update process with preview:**

```text
CLAUDE.md Update Plan

Changes Detected:

1. Version Sync (already fixed)
   v1.0.0 → v1.2.0

2. New Commands (3)
   + /craft:new-feature
   + /craft:validate
   + /craft:analyze

3. Updated Metrics
   Commands: 51 → 54 (+3)
   Tests: 127 → 145 (+18)

4. Documentation Status
   Current: 85% complete
   Actual: 92% complete (+7%)

Net changes: +5 lines, -0 lines

  Apply these changes? [y/n/edit-again]
```

**After applying:**

```text
CLAUDE.MD UPDATED

Applied:
  Version synced: v1.0.0 → v1.2.0
  Added 3 new commands to Quick Commands table
  Updated command count: 51 → 54
  Updated test count: 127 → 145
  Updated documentation status: 85% → 92%

File changes:
  Lines: 142 → 147 (+5)
  Sections: 8 (unchanged)

Post-Update Validation:
  All required sections present
  Version matches plugin.json
  All commands documented
  No broken links detected

Next steps:
  1. Review: git diff CLAUDE.md
  2. Commit: git add CLAUDE.md && git commit -m "docs: update CLAUDE.md for v1.2.0"
```

### Step 4: Verify and Commit

```bash
# Review changes
git diff CLAUDE.md

# Verify: ask Claude to "sync CLAUDE.md, preview only"

# Commit
git add CLAUDE.md
git commit -m "docs: update CLAUDE.md for v1.2.0"
```

**Complete workflow time:** ~3 minutes

---

## Workflow 3: Section Editing

**Goal:** Edit specific sections without touching entire file.

### Use Cases

- Update troubleshooting tips
- Add integration notes
- Refine command descriptions
- Update architecture diagrams

### Step 1: List Sections

```text
edit CLAUDE.md sections
```

**Section overview:**

```text
CLAUDE.md sections (8 total):

1. Quick Commands           (22 lines, 12 commands)
2. Project Structure        (20 lines, 5 directories)
3. Git Workflow             (26 lines, 3 subsections)
4. Development              (17 lines, 2 subsections)
5. Testing                  (14 lines, 1 subsection)
6. Troubleshooting          (20 lines, 5 items)
7. Integration              (14 lines, 2 subsections)
8. Links                    (8 lines, 4 links)

Which section to edit? (1-8, all, cancel):
```

### Step 2: Select and Edit Section

**Input:** `6` (Troubleshooting)

```text
Selected: Section 6 - Troubleshooting (20 lines)

Current content preview:
  ## Troubleshooting

  | Issue | Solution |
  |-------|----------|
  | Tests failing | Run /craft:test debug |
  | Lint errors | Run /craft:code:lint debug |
  | Build issues | Check dependencies with /craft:code:deps-check |
  ...

Opening in iA Writer...

Edit instructions:
  1. Make your changes
  2. Save (⌘S)
  3. Return to Claude Code and type "done"
  4. Review diff before applying

[Opens iA Writer with section content...]
```

### Step 3: Preview Changes

**After editing and saving:**

```text
Changes detected in section: Troubleshooting

Diff preview:

  ## Troubleshooting

  | Issue | Solution |
  |-------|----------|
  | Tests failing | Run /craft:test debug |
  | Lint errors | Run /craft:code:lint debug |
  | Build issues | Check dependencies with /craft:code:deps-check |
+ | Slow tests | Use /craft:test optimize for parallel execution |
+ | Coverage gaps | Run /craft:test --coverage to identify untested code |
  ...

Change statistics:
  Lines added: 2
  Lines removed: 0
  Net change: +2 lines

  Apply these changes? [y/n/edit-again]
```

### Step 4: Apply and Validate

```text
Applied changes to section: Troubleshooting

Updated:
  CLAUDE.md (147 → 149 lines)
  Section 6: Troubleshooting (20 → 22 lines)

Backup created: .CLAUDE.md.bak

Validation:
  Structure intact
  No broken formatting
  All sections present

Next steps:
  1. Review full file: cat CLAUDE.md
  2. Edit another section: ask "edit the <section> section of CLAUDE.md"
  3. Validate: ask "sync CLAUDE.md"
  4. Commit: git add CLAUDE.md && git commit -m "docs: expand troubleshooting section"
```

**Complete workflow time:** ~2 minutes per section

---

## Workflow 4: Template Customization

**Goal:** Customize templates for organization-specific needs.

### When to Customize

- Organization has standard CLAUDE.md structure
- Need project-type-specific sections
- Want consistent branding/formatting

### Templates Location

```bash
ls templates/claude-md/
```

**Output:**

```text
plugin-template.md        (craft plugins)
teaching-template.md      (Quarto course sites)
r-package-template.md     (R packages)
```

### Step 1: Copy Template

```bash
# Copy existing template as starting point
cp templates/claude-md/plugin-template.md templates/claude-md/my-org-plugin.md
```

### Step 2: Edit Template

```bash
# Open in editor
code templates/claude-md/my-org-plugin.md
```

**Template structure with variables:**

```markdown
# CLAUDE.md - {plugin_name}

> {tagline}

**{command_count} commands** · **{skill_count} skills** · **{agent_count} agents**

## Quick Commands

{command_table}

## Organization Standards

### Code Review Process

All changes require:
- [ ] PR review by 2+ team members
- [ ] CI passing (lint + tests + security)
- [ ] Documentation updated
- [ ] CHANGELOG entry added

### Deployment Workflow

...
```

**Available variables:**

- `{plugin_name}` - From plugin.json
- `{version}` - From plugin.json
- `{tagline}` - From plugin.json description
- `{command_count}` - Auto-detected
- `{skill_count}` - Auto-detected
- `{agent_count}` - Auto-detected
- `{test_count}` - Auto-detected
- `{command_table}` - Auto-generated table
- `{repo_url}` - From plugin.json `repository`
- `{docs_url}` - From plugin.json `repository`

### Step 3: Use Custom Template

**Option 1: Default for project type**

Replace the template for that project type:

```bash
mv templates/claude-md/my-org-plugin.md templates/claude-md/plugin-template.md
```

**Option 2: Explicit template selection**

Name the template in your request:

```text
create a CLAUDE.md for this project from templates/claude-md/my-org-plugin.md
```

### Step 4: Test Template

```bash
# Open Claude Code in a sample project
cd ~/projects/test-plugin
claude

# Ask: "create a CLAUDE.md for this project"

# Then verify variables populated correctly
cat CLAUDE.md
```

**Complete workflow time:** ~15-30 minutes (one-time setup)

---

## Workflow 5: Layered Architecture

**Goal:** Keep CLAUDE.md lean (under 150 lines) by separating behavioral rules from reference material.

> **v2.22.0:** CLAUDE.md now uses a layered system that loads only behavioral rules every session. Reference material lives in `.claude/reference/` and loads on-demand.

### The Principle

| Layer | Loads | Contains | Budget |
|-------|-------|----------|--------|
| CLAUDE.md | Every session | Behavioral rules, workflow, troubleshooting | < 150 lines |
| `.claude/rules/` | Every session | Imperatives (spec-only, brainstorm) | As needed |
| `.claude/reference/` | On-demand | Agents, tests, project structure | Unlimited |

### Step 1: Generate Reference Files

```bash
# Auto-generate from filesystem state
PYTHONPATH=. python3 utils/claude_md_sync.py --generate-reference
```

This creates:

- `.claude/reference/agents.md` — Agent inventory with model and description
- `.claude/reference/test-suite.md` — Test files with type classification
- `.claude/reference/project-structure.md` — Directory tree, counts, version

### Step 2: Keep CLAUDE.md Behavioral

CLAUDE.md should answer "how should Claude behave?" not "what tools exist?"

**Keep in CLAUDE.md:**

- Git workflow rules and constraints
- Quick command reference (what to run)
- Execution modes
- Troubleshooting

**Move to `.claude/reference/`:**

- Agent tables with descriptions
- Full test file listings
- Project structure trees
- Version history

### Step 3: Auto-Maintain with Workflow

```bash
# Session end: auto-syncs counts and version (craft repo only)
/craft:finish

# Pre-flight: validates instruction health
/craft:check
```

Both commands now include CLAUDE.md accuracy checks automatically.

---

## Advanced Patterns

### Pattern 1: Dry-Run Before Commit

Always preview changes before committing:

```text
sync CLAUDE.md, preview only
```

Review what would change, then apply it:

```text
sync CLAUDE.md
```

### Pattern 2: Interactive Section Updates

Update only one part of the file. Sync can be limited to the status, commands, or testing section:

```text
sync only the testing section of CLAUDE.md
```

### Pattern 3: Optimization Pass

Condense verbose CLAUDE.md files:

```text
sync CLAUDE.md and optimize it to fit the line budget
```

**Optimization actions:**

```text
CLAUDE.md is 280 lines (budget: 150). Found cuts:

  Release History (174 lines)
    Move to docs/VERSION-HISTORY.md, leave a pointer line

  Per-test breakdown (25 lines)
    Collapse to a summary

  Apply optimizations? [y/n]
```

### Pattern 4: Pre-Release Validation

Before releases, ensure CLAUDE.md is pristine:

1. Ask "sync CLAUDE.md, preview only" to see what is out of date.
2. Ask "sync CLAUDE.md and fix the issues you find".
3. Ask "sync CLAUDE.md, preview only" again and confirm that no issues remain.

### Pattern 5: Cross-Project Consistency

For monorepo or multiple related projects:

**Create shared base template:**

```markdown
# templates/claude-md/org-base.md

## Organization Standards

[Shared content across all projects...]
```

**Copy it into each project template:**

Templates have no include syntax, so paste the shared section into `plugin-template.md` and the other templates that need it.

### Pattern 6: Git Worktree Integration

When creating feature branches with worktrees:

```bash
# Create worktree
git worktree add ~/.git-worktrees/craft/feature-xyz -b feature/xyz dev

# Navigate to worktree
cd ~/.git-worktrees/craft/feature-xyz

# Start Claude Code there
claude
```

Then ask as you go:

- No CLAUDE.md yet: "create a CLAUDE.md for this project"
- During development: "sync CLAUDE.md"
- Before merging: "sync CLAUDE.md, preview only"

---

## Troubleshooting

### Issue: "Could not detect project type"

**Symptoms:**

```text
You: create a CLAUDE.md for this project

Error: Could not detect project type
No valid project indicators found
```

**Solutions:**

1. **Check for indicator files:**

```bash
# Craft plugin
ls .claude-plugin/plugin.json

# Teaching site
ls _quarto.yml course.yml

# R package
ls DESCRIPTION NAMESPACE
```

2. **Force template:**

```text
create a CLAUDE.md for this project with the plugin template
```

3. **Use generic template:**

```text
create a CLAUDE.md for this project with a generic template
```

### Issue: "Version mismatch not auto-fixing"

**Symptoms:**

```text
You: sync CLAUDE.md and fix the issues you find

Warning: Version mismatch
  CLAUDE.md: v1.0.0
  plugin.json: v1.2.0
  Status: NOT FIXED (file not found)
```

**Solutions:**

1. **Check version source exists:**

```bash
# For plugins
cat .claude-plugin/plugin.json | grep version

# For Node
cat package.json | grep version

# For Python
cat pyproject.toml | grep version
```

2. **Manual update:**

```text
sync only the status section of CLAUDE.md
```

Or edit the version line in CLAUDE.md yourself.

### Issue: "New commands not being added"

**Symptoms:**

```text
You: sync CLAUDE.md

Detected 3 new commands:
  /craft:new-feature
  /craft:validate
  /craft:analyze

But Quick Commands table not updated
```

**Solutions:**

1. **Check command detection:**

```bash
# Verify commands exist
ls commands/new-feature.md
ls commands/validate.md
ls commands/analyze.md
```

2. **Check frontmatter:**

```yaml
# Each command file needs frontmatter
---
description: Command description
category: code
---
```

3. **Ask for them by name:**

```text
add the new commands to the Quick Commands section of CLAUDE.md
```

### Issue: "Section editing changes entire file"

**Symptoms:**

```text
You: edit the Quick Commands section of CLAUDE.md

Selected section: Quick Commands
But diff shows changes across entire file
```

**Solutions:**

1. **Check section headers:**

```markdown
# Must use top-level headers (##) for sections
## Quick Commands   ← Correct
### Quick Commands  ← Wrong (subsection)
```

2. **Verify section boundaries:**

```bash
# List all sections
grep "^## " CLAUDE.md
```

3. **Re-scaffold if structure broken:**

```bash
# Backup first
cp CLAUDE.md CLAUDE.md.manual-backup
```

Then ask Claude to overwrite the file, and merge your manual changes back:

```text
create a new CLAUDE.md for this project and overwrite the existing one
```

### Issue: "Template variables not populating"

**Symptoms:**

```text
You: create a CLAUDE.md for this project

Created CLAUDE.md with TODOs:
  {plugin_name} not populated
  {version} not populated
```

**Solutions:**

1. **Check source files exist:**

```bash
# For plugin template
cat .claude-plugin/plugin.json

# For teaching template
cat _quarto.yml

# For R package template
cat DESCRIPTION
```

2. **Check file format:**

```json
// plugin.json must be valid JSON
{
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "Plugin description"
}
```

3. **Manual population:**

```text
edit CLAUDE.md sections and fill in the remaining {placeholders}
```

---

## See Also

- **Skill Reference:** [`claude-md-lifecycle`](https://github.com/Data-Wise/craft/blob/main/skills/docs/claude-md/SKILL.md)
- **Quick Reference:** [REFCARD-CLAUDE-MD](../reference/REFCARD-CLAUDE-MD.md)
- **Interactive Commands Guide:** [Interactive Commands](../guide/interactive-commands.md)
- **Templates:** `templates/claude-md/`

---

**Tutorial Version:** 1.1.0
**Last Updated:** 2026-02-19
**Craft Version:** v2.22.0+
