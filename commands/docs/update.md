---
description: Smart documentation generator with interactive category-level updates
category: docs
tags: [documentation, interactive, automation, validation]
flags:
  - name: interactive
    alias: -i
    description: Interactive mode with category-level prompts
    default: "false"
  - name: dry-run
    alias: -n
    description: Preview changes without writing
    default: "false"
  - name: category
    alias: -C
    description: Update only a specific category
  - name: auto-yes
    description: Apply all updates without prompts
    default: "false"
  - name: post-merge
    description: Post-merge pipeline
    default: "false"
  - name: force
    description: Full cycle regardless of detection
    default: "false"
  - name: no-check
    description: Skip validation phase
    default: "false"
  - name: no-changelog
    description: Skip changelog update
    default: "false"
  - name: no-guide
    description: Skip guide generation
    default: "false"
  - name: no-demo
    description: Skip VHS demo generation
    default: "false"
  - name: verbose
    description: Detailed output
    default: "false"
  - name: json
    description: JSON output
    default: "false"
  - name: with-tutorial
    description: Force tutorial generation
    default: "false"
  - name: with-help
    description: Force help page generation
    default: "false"
  - name: with-workflow
    description: Force workflow doc generation
    default: "false"
  - name: with-quickstart
    description: Force quickstart generation
    default: "false"
  - name: all
    description: Generate all doc types
    default: "false"
  - name: threshold
    description: Override scoring threshold
    default: "3"
examples:
  - command: /craft:docs:update --interactive
    description: Interactive mode with category-level prompts
  - command: /craft:docs:update --interactive --dry-run
    description: Preview interactive workflow without changes
  - command: /craft:docs:update --category=version_refs
    description: Update only version references
  - command: /craft:docs:update --auto-yes
    description: Apply all updates without prompts
  - command: /craft:docs:update --post-merge
    description: Post-merge pipeline — auto-fix safe categories, prompt for manual ones
---

# /craft:docs:update - Smart Documentation Generator

You are an ADHD-friendly documentation generator. Detect what's needed, generate it all, validate, done.

## Purpose

**The ONE command for documentation:**

- Detects what changed in your code
- Figures out what docs are needed (guide? refcard? demo?)
- Generates everything automatically
- Validates and fixes issues
- Updates changelog if commits present
- **NEW:** Interactive category-level prompts for precise control

## Philosophy

> **"Just run it. It figures out what's needed, then does it."**

```text
┌─────────────────────────────────────────────────────────────┐
│  /craft:docs:update                                         │
│                                                             │
│  1. sync (detect changes, classify docs needed)             │
│  2. generate (guide, demo, refcard - as needed)             │
│  3. check (validate + auto-fix)                             │
│  4. changelog (if commits present)                          │
│  5. summary                                                 │
└─────────────────────────────────────────────────────────────┘
```

## Execution Behavior (MANDATORY)

When this command runs, Claude MUST follow these steps in order. Do NOT skip
the detection-first preview or proceed without showing what will be updated.

### Step -1: Dev-Branch Staleness Warning (H3)

Docs deploy is `main`-gated (`.github/workflows/docs.yml` triggers only on push
to `main`) — the live site tracks releases, not `dev`. Before doing anything
else, check the current branch:

```bash
git branch --show-current
```

If NOT `main`, print this warning before proceeding (do not skip it — this is
the fix for the false-green failure mode where `docs:update` reports success
locally but the live site never changes until the next `dev→main` release):

```text
⚠️  Changes made now won't reach the live site until the next dev→main release.
    Preview locally instead: mkdocs serve
```

### Step 0: Detection-First Preview

Before making ANY changes, scan and display what needs updating:

```text
Documentation Update Plan:
  Project: <project-name>
  Version: <current> → <target> (if applicable)
  Mode: <interactive|auto-yes|dry-run>

  Categories detected:
  1. Version references — <N> files need updating
  2. Command counts — <N> files outdated
  3. Broken links — <N> links need fixing
  ...

  Total: <N> updates across <M> files
```

### Step 0.5: Confirm Approach

After showing the detection results, ask how to proceed:

```json
{
  "questions": [{
    "question": "How should I handle these documentation updates?",
    "header": "Approach",
    "multiSelect": false,
    "options": [
      {
        "label": "Interactive - category by category (Recommended)",
        "description": "Prompt for each category. You approve/skip each one."
      },
      {
        "label": "Auto-apply safe categories",
        "description": "Auto-fix version refs, counts, links. Prompt for manual categories."
      },
      {
        "label": "Preview only",
        "description": "Show detailed diff for each category without applying."
      },
      {
        "label": "Cancel",
        "description": "Exit without making changes."
      }
    ]
  }]
}
```

### Steps 1-N: Execute Per Category

For each category, show what will change and apply (or prompt in interactive mode):

```text
  [1/N] Version references... ✅ updated 12 files
  [2/N] Command counts... ✅ updated 4 files
  [3/N] Broken links... ⚠️ 3 links need manual review
  ...
```

### Step N+1: Summary with Validation

```text
  Results: X categories updated, Y skipped
  Files changed: Z
  Validation: lint ✅ | links ✅ | counts ✅
  Next steps: [commit, review changes, etc.]
```

### Safe vs Manual Categories

| Category | Safe (auto-fix) | Manual (prompt) |
|----------|-----------------|-----------------|
| Version references | ✅ Find-replace | |
| Command counts | ✅ Recalculate | |
| Navigation entries | ✅ Add to mkdocs.yml | |
| Broken links | ✅ Update paths | |
| Help files | | ✅ New content needed |
| Tutorials | | ✅ Content review |
| Changelog | | ✅ Draft from commits |
| GIF regeneration | | ✅ Manual recording |
| Feature status | | ✅ Completion judgment |

## Usage

```bash
# DEFAULT: Smart detection → Full execution of what's needed
/craft:docs:update                    # Detect changes → generate all needed docs

# INTERACTIVE: Category-level prompts for each update type
/craft:docs:update --interactive      # Prompt for version refs, counts, links, etc.
/craft:docs:update -i                 # Short form

# CATEGORY-SPECIFIC: Update only specific categories
/craft:docs:update --category=version_refs    # Only version references
/craft:docs:update --category=broken_links    # Only fix broken links
/craft:docs:update -C missing_help            # Only help file updates

# FEATURE-SPECIFIC: Full cycle scoped to a feature
/craft:docs:update "sessions"         # Document the "sessions" feature
/craft:docs:update "auth system"      # Document the "auth system" feature

# FORCE: Do everything regardless of detection
/craft:docs:update --force            # Full cycle even if nothing changed

# DRY-RUN: Preview what would happen
/craft:docs:update --dry-run          # Show plan without executing
/craft:docs:update --interactive --dry-run   # Preview interactive prompts

# SKIP PHASES
/craft:docs:update --no-check         # Skip validation phase
/craft:docs:update --no-changelog     # Skip changelog update

# AUTO-YES: Non-interactive mode (apply all updates)
/craft:docs:update --auto-yes         # Auto-approve all updates (use with caution)
```

## Interactive Mode (NEW in v2.6.0)

Interactive mode provides category-level control over documentation updates:

### Detection Categories

| Category | What It Updates | Example |
|----------|-----------------|---------|
| **badges** | Version/CI badge URLs in README & docs | 3 badges outdated (version, branch) |
| **version_refs** | Version numbers in docs (v2.5.0 → v2.6.0) | 12 files need version update |
| **command_counts** | "99 commands" → "101 commands" | 4 files with outdated counts |
| **broken_links** | Internal links, file refs | 47 broken internal links |
| **missing_help** | Command YAML frontmatter | 5 commands need help updates |
| **outdated_status** | Status markers that no longer match the code | 3 features marked WIP but done |
| **inconsistent_terms** | Terms written in more than one way | 6 spelling variants of one term |
| **missing_xrefs** | Pages without links to related pages | 4 pages need a See Also link |
| **stale_examples** | Examples that use old commands | 2 examples need updates |
| **outdated_diagrams** | Mermaid diagrams with removed commands or old steps | 1 diagram to review |

`badges` comes from the badge check; the other 9 come from `utils/docs_detector.py`. The
`--post-merge` pipeline uses its own list of 9 (see Phase 1 below).

### Interactive Workflow

```text
╭─────────────────────────────────────────────────────────────╮
│ Step 1/5: DETECTING CHANGES (Interactive Mode)              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Scanning documentation for outdated content...             │
│                                                             │
│ Found:                                                      │
│   • 12 version references (v2.5.1 → v2.6.0)                 │
│   • 4 command count updates (99 → 101 commands)             │
│   • 3 broken internal links                                 │
│   • 2 examples with old commands                            │
│   • 5 commands missing help documentation                   │
│                                                             │
│ ───────────────────────────────────────────────────────────│
│                                                             │
│ Category 1/5: Version References (12 items)                 │
│                                                             │
│ Update version from v2.5.1 to v2.6.0 in:                    │
│   • README.md (line 8)                                      │
│   • CLAUDE.md (line 4)                                      │
│   • docs/guide/installation.md (line 15)                    │
│   ... and 9 more files                                      │
│                                                             │
│ Apply these updates? [y/N/preview]                          │
│ > y                                                         │
│                                                             │
│ ✓ Updated 12 version references                             │
│                                                             │
╰─────────────────────────────────────────────────────────────╯
```

### Interactive Prompts

Each category gets a single prompt with options:

- **y** - Apply all updates in this category
- **N** - Skip this category (default, silent skip)
- **preview** - Show detailed preview before deciding
- **details** - Show detailed file list and changes

### GIF Regeneration Workflow

When the post-merge pipeline finds outdated GIFs:

```text
╭─────────────────────────────────────────────────────────────╮
│ Category: GIF Regeneration (2 items)                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ hub-demo.gif (outdated)                                     │
│   Command changed:                                          │
│   OLD: /craft:do "task"                                     │
│   NEW: /craft:do "task" --orch=default                      │
│   Last updated: 2026-01-15                                  │
│                                                             │
│ brainstorm-demo.gif (outdated)                              │
│   Command changed:                                          │
│   OLD: /craft:brainstorm --save-spec                        │
│   NEW: /craft:brainstorm save                               │
│   Last updated: 2026-01-18                                  │
│                                                             │
│ Regenerate these GIFs? [y/N/one-by-one]                     │
│ > one-by-one                                                │
│                                                             │
│ GIF 1/2: hub-demo.gif                                       │
│ Regenerate this GIF? [y/N]                                  │
│ > y                                                         │
│                                                             │
│ Recording... (press Ctrl+D when done)                       │
│ ✓ GIF saved: docs/demos/hub-demo.gif                        │
│                                                             │
╰─────────────────────────────────────────────────────────────╯
```

### Help File Validation

Comprehensive validation with per-command prompts:

```text
╭─────────────────────────────────────────────────────────────╮
│ Category: Help Files (5 commands with issues)               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Issue 1/5: Missing Flag Documentation                       │
│                                                             │
│ Command: /craft:do                                          │
│ File: commands/do.md                                        │
│                                                             │
│ Flag in code but not documented:                            │
│   --orch-mode                                               │
│                                                             │
│ Detected from implementation:                               │
│   Name: orch-mode                                           │
│   Type: string                                              │
│   Options: default|debug|optimize|release                   │
│   Default: null                                             │
│                                                             │
│ Suggested YAML:                                             │
│   - name: orch-mode                                         │
│     description: "Orchestration mode selection"             │
│     required: false                                         │
│     default: null                                           │
│                                                             │
│ Add this flag to arguments array? [y/N/edit]                │
│ > y                                                         │
│                                                             │
│ ✓ Updated commands/do.md                                    │
│                                                             │
╰─────────────────────────────────────────────────────────────╯
```

### Lint Integration

Auto-triggered after updates:

```text
╭─────────────────────────────────────────────────────────────╮
│ Step 3/5: LINTING (Auto-triggered)                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Running markdown linter on updated files...                 │
│                                                             │
│ Found violations in 3 files:                                │
│                                                             │
│ File 1/3: CLAUDE.md                                         │
│   • 2 MD030 violations (list spacing)                       │
│   • 1 MD004 violation (list style)                          │
│                                                             │
│ Auto-fix these violations? [y/N/preview]                    │
│ > y                                                         │
│                                                             │
│ ✓ Fixed CLAUDE.md (3 violations)                            │
│                                                             │
│ File 2/3: README.md                                         │
│   • 1 MD032 violation (blank lines around lists)            │
│                                                             │
│ Auto-fix this violation? [y/N]                              │
│ > N                                                         │
│                                                             │
│ Skipped README.md                                           │
│                                                             │
╰─────────────────────────────────────────────────────────────╯
```

## Post-Merge Pipeline (NEW)

When invoked with `--post-merge`, runs a specialized pipeline designed to
update documentation after a PR is merged to `dev` or `main`.

### Usage

```bash
/craft:docs:update --post-merge                  # Full post-merge pipeline
/craft:docs:update --post-merge --dry-run        # Preview what would change
```

### Pipeline Flow

```text
PR merged
  → Phase 1: Auto-detect (9 categories)
  → Phase 2: Auto-fix safe categories (no prompts)
  → Phase 3: Prompt for manual categories (AskUserQuestion)
  → Phase 4: Lint + validate
  → Phase 5: Summary
```

### Phase 1: Auto-Detection

Scans the merged changes to classify what documentation needs updating:

```text
Post-Merge Documentation Scan:
  Merge: PR #<N> "<title>" → <base-branch>
  Changed files: <N>
  New commands: <N>
  Version bump: <old> → <new> (if applicable)

  Detected categories:
  [AUTO]   Version references — <N> files
  [AUTO]   Command counts — <N> files
  [AUTO]   Navigation entries — <N> new pages
  [AUTO]   Broken links — <N> links
  [MANUAL] Help files — <N> new commands
  [MANUAL] Tutorial updates — <N> tutorials
  [MANUAL] Changelog draft — from PR description
  [MANUAL] GIF regeneration — <N> changed commands
  [SKIP]   Feature status — no changes detected
```

### Phase 2: Auto-Fix Safe Categories

These categories are fixed automatically without prompts:

| Category | Action | Method |
|----------|--------|--------|
| Version references | Find-replace version strings | Regex across all docs |
| Command counts | Recalculate from file system | Count `commands/**/*.md` |
| Navigation entries | Add new pages to mkdocs.yml | Parse and insert |
| Broken links | Update changed file paths | Path resolution |

Output:

```text
  Auto-fixing safe categories...
  [1/4] Version references... ✅ updated 12 files (v2.8.1 → v2.9.0)
  [2/4] Command counts... ✅ updated 4 files (100 → 103 commands)
  [3/4] Navigation entries... ✅ added 2 pages to mkdocs.yml
  [4/4] Broken links... ✅ fixed 3 links
```

### Phase 3: Manual Categories (Interactive)

Categories requiring human judgment prompt via AskUserQuestion:

```json
{
  "questions": [{
    "question": "3 new commands need help documentation. How should I handle them?",
    "header": "Help files",
    "multiSelect": false,
    "options": [
      {
        "label": "Generate all (Recommended)",
        "description": "Create help files for: /craft:new-cmd-1, /craft:new-cmd-2, /craft:new-cmd-3."
      },
      {
        "label": "Generate one at a time",
        "description": "Review each help file before creating the next."
      },
      {
        "label": "Skip for now",
        "description": "Leave help files for manual creation later."
      }
    ]
  }]
}
```

Each manual category gets its own prompt:

| Category | Prompt Question |
|----------|----------------|
| Help files | "N new commands need help docs. Generate?" |
| Tutorials | "N tutorials reference changed APIs. Update?" |
| Changelog | "Draft changelog from PR description?" |
| GIF regeneration | "N GIFs show changed commands. Regenerate?" |
| Feature status | "Update feature matrix for completed work?" |

### Phase 4: Lint + Validate

After all updates applied:

```text
  Validation:
  [1/3] Markdown lint... ✅ 0 issues
  [2/3] Internal links... ✅ all resolved
  [3/3] Count validation... ✅ matches
```

### Phase 4.5: Staleness Check

After validation, run the docs staleness check to report remaining drift:

```bash
./scripts/docs-staleness-check.sh --non-interactive
```

Display the traffic light summary inline:

```text
  Staleness:
  Phase 6: Nav Completeness ............ GREEN (0 issues)
  Phase 7: Count Consistency ........... GREEN (0 issues)
  Phase 8: Skill/Agent/Cmd Coverage .... GREEN (0 issues)
  Phase 9: Cross-Doc Freshness ......... GREEN (0 issues)
  Status: GREEN
```

If any phases are YELLOW or RED, mention them in the summary as items needing attention.

### Phase 5: Summary

```text
  Post-Merge Documentation Update Complete:

  Auto-fixed: 4 categories (21 files changed)
  Manual: 2 categories (3 files created)
  Skipped: 3 categories (no changes needed)
  Validation: ✅ all checks passed

  Next: Review changes and commit
```

## When Invoked

### Step 1: Smart Detection (sync)

**Standard Mode:**

```bash
# Analyze recent changes
git diff --name-only HEAD~10
git log --oneline -10

# Classify what docs are needed
# (uses utils/complexity_scorer.py)
```

**Interactive Mode:**

```bash
# Run all 9 detection categories
python3 utils/docs_detector.py
python3 utils/help_file_validator.py

# Group results by category
# Prepare prompts with counts and examples
```

```text
┌─────────────────────────────────────────────────────────────┐
│ Step 1/5: DETECTING CHANGES                                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Analyzing 15 recent commits...                              │
│                                                             │
│ Detected:                                                   │
│   • 5 new CLI commands (src/aiterm/cli/sessions.py)         │
│   • 2 new hooks (session-register, session-cleanup)         │
│   • 1 new module (src/aiterm/sessions/)                     │
│                                                             │
│ Classification:                                             │
│   Guide needed:   ✓ (score: 8) - New module with commands   │
│   Refcard needed: ✓ (score: 5) - 5 new commands             │
│   Demo needed:    ✓ (score: 6) - User-facing CLI workflow   │
│   Mermaid needed: ✓ (score: 7) - Hook-based event system    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Step 2: Generate Documentation

For each doc type that scored >= 3:

```text
┌─────────────────────────────────────────────────────────────┐
│ Step 2/5: GENERATING DOCS                                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ✓ Guide: docs/guide/sessions.md (275 lines)                 │
│   - Overview, Quick Start, How It Works                     │
│   - Commands (5), Configuration, Troubleshooting            │
│                                                             │
│ ✓ Refcard: docs/reference/REFCARD-SESSIONS.md (85 lines)    │
│   - Essential commands, Common workflows                    │
│                                                             │
│ ✓ Demo: docs/demos/sessions.tape (34 lines)                 │
│   - VHS tape for GIF recording                              │
│                                                             │
│ ✓ Mermaid: embedded in guide                                │
│   - Hook workflow diagram                                   │
│                                                             │
│ ✓ CLI epilogs: Updated 5 commands                           │
│ ✓ commands.md: +45 lines                                    │
│ ✓ REFCARD.md: +8 lines (sessions section)                   │
│ ✓ README.md: Added to features list                         │
│ ✓ CLAUDE.md: Updated "Just Completed"                       │
│ ✓ mkdocs.yml: Added 2 nav entries                           │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Step 3: Validate & Fix (check)

```text
┌─────────────────────────────────────────────────────────────┐
│ Step 3/5: CHECKING DOCS                                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ✓ Fixed: 2 broken links (auto-fixed)                        │
│ ✓ Fixed: 1 nav entry (auto-added)                           │
│ ✓ All new docs validated                                    │
│                                                             │
│ No manual fixes needed.                                     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Step 4: Update Changelog (if commits)

```text
┌─────────────────────────────────────────────────────────────┐
│ Step 4/5: UPDATING CHANGELOG                                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Found 15 commits since last changelog update.               │
│                                                             │
│ Added to CHANGELOG.md:                                      │
│   ### Added                                                 │
│   - Session coordination feature                            │
│   - `ait sessions live/current/task/conflicts/history`      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Step 5: Summary

```text
┌─────────────────────────────────────────────────────────────┐
│ ✅ DOCUMENTATION UPDATE COMPLETE                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Feature: Session Tracking                                   │
│                                                             │
│ Generated:                                                  │
│   • docs/guide/sessions.md (NEW - 275 lines)                │
│   • docs/reference/REFCARD-SESSIONS.md (NEW - 85 lines)     │
│   • docs/demos/sessions.tape (NEW - VHS demo)               │
│                                                             │
│ Updated:                                                    │
│   • docs/reference/commands.md (+45 lines)                  │
│   • docs/REFCARD.md (+8 lines)                              │
│   • README.md (features list)                               │
│   • CLAUDE.md (status)                                      │
│   • mkdocs.yml (navigation)                                 │
│   • CHANGELOG.md (session coordination)                     │
│                                                             │
│ Interactive Updates (Category-level):                       │
│   • Version refs: 12 updated                                │
│   • Command counts: 4 updated                               │
│   • Broken links: 3 fixed                                   │
│   • GIFs: 2 regenerated                                     │
│   • Help files: 5 updated                                   │
│                                                             │
│ Validated:                                                  │
│   • 3 issues auto-fixed                                     │
│   • 0 manual fixes needed                                   │
│                                                             │
│ ─────────────────────────────────────────────────────────── │
│                                                             │
│ NEXT STEPS:                                                 │
│                                                             │
│ 1. Review changes:                                          │
│    git diff                                                 │
│                                                             │
│ 2. Preview docs:                                            │
│    mkdocs serve                                             │
│                                                             │
│ 3. Commit:                                                  │
│    git add docs/ mkdocs.yml CLAUDE.md README.md CHANGELOG.md│
│    git commit -m "docs: add session tracking documentation" │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Feature-Specific Mode

When a feature name is provided, the cycle is scoped:

```bash
/craft:docs:update "auth"
```

```text
┌─────────────────────────────────────────────────────────────┐
│ /craft:docs:update "auth"                                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Feature: Authentication                                     │
│                                                             │
│ Scope: Files matching "auth" in name/path                   │
│   • src/auth/                                               │
│   • src/**/auth*                                            │
│   • tests/**/test_auth*                                     │
│                                                             │
│ Detected: 3 commands, 1 module, OAuth integration           │
│                                                             │
│ Generated:                                                  │
│   • docs/guide/auth.md (NEW)                                │
│   • docs/reference/REFCARD-AUTH.md (NEW)                    │
│   • Updated 4 existing docs                                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Flags Reference

| Flag | Effect |
|------|--------|
| (none) | Smart detection → generate needed → check → changelog |
| `"feature"` | Scope to specific feature |
| `--interactive`, `-i` | **NEW:** Category-level prompts for each update type |
| `--category=NAME`, `-C` | **NEW:** Update only specific category (see categories above) |
| `--auto-yes` | **NEW:** Non-interactive, auto-approve all updates |
| `--force` | Full cycle regardless of detection |
| `--post-merge` | Post-merge pipeline: auto-fix safe categories, prompt for the rest |
| `--dry-run`, `-n` | Preview plan without executing |
| `--no-check` | Skip validation phase |
| `--no-changelog` | Skip changelog update |
| `--no-guide` | Skip guide generation |
| `--no-demo` | Skip VHS demo generation |
| `--verbose` | Detailed output |
| `--json` | JSON output |

### Force Generation Flags

Force specific doc types regardless of scoring:

| Flag | Effect |
|------|--------|
| `--with-tutorial` | Force tutorial generation |
| `--with-help` | Force help page generation |
| `--with-workflow` | Force workflow doc generation |
| `--with-quickstart` | Force quickstart generation |
| `--all` | Generate all doc types |
| `--threshold N` | Override scoring threshold (default: 3) |

**Example:**

```bash
/craft:docs:update "auth" --with-tutorial    # Auth docs + forced tutorial
/craft:docs:update --all                      # Generate everything
/craft:docs:update --threshold 2              # Lower threshold for more docs
/craft:docs:update --interactive --category=missing_help  # Only help file prompts
```

## Scoring Algorithm

Doc types are generated based on classification scores:

| Factor | Guide | Refcard | Demo | Mermaid | Tutorial | Help | Workflow |
|--------|-------|---------|------|---------|----------|------|----------|
| New command (each) | +1 | +1 | +0.5 | +0 | +1 | +2 | +0.5 |
| New module | +3 | +1 | +1 | +2 | +2 | +1 | +1 |
| New hook | +2 | +1 | +1 | +3 | +1 | +0 | +2 |
| Multi-step workflow | +2 | +0 | +3 | +2 | +3 | +0 | +4 |
| Config changes | +0 | +2 | +0 | +0 | +1 | +1 | +0 |
| Architecture change | +1 | +0 | +0 | +3 | +0 | +0 | +1 |
| User-facing CLI | +1 | +1 | +2 | +0 | +2 | +1 | +2 |
| Complex setup | +0 | +0 | +0 | +0 | +3 | +2 | +0 |

**Thresholds:**

- Guide, Refcard, Demo, Mermaid: Score >= 3
- Tutorial, Help, Workflow: Score >= 2 (lower for better coverage)

## Integration

**Orchestrates these commands internally:**

- `/folio:docs:sync` - Change detection and classification (moved to folio)
- `/craft:docs:changelog` - Changelog updates
- `claude-md-lifecycle` skill - CLAUDE.md updates (folded into a skill, v4 consolidation)
- `/folio:docs:guide` / `tutorial` / `demo` / `mermaid` / `check` / `lint` - generation,
  validation, and linting (moved to `folio`)

**Uses utilities:**

- `utils/docs_detector.py` - **NEW:** 9 category detection system
- `utils/help_file_validator.py` - **NEW:** Comprehensive help validation
- `utils/complexity_scorer.py` - Task complexity scoring

**Uses templates from:** `templates/docs/`

- `TUTORIAL-TEMPLATE.md` - Progressive learning structure
- `WORKFLOW-TEMPLATE.md` - Multi-step process docs
- `HELP-PAGE-TEMPLATE.md` - Command help pages
- `QUICK-START-TEMPLATE.md` - 5-minute quickstart
- `REFCARD-TEMPLATE.md` - Quick reference cards
- `GETTING-STARTED-TEMPLATE.md` - First-time setup
- `GIF-GUIDELINES.md` - Terminal recording standards

**Replaces:**

- `/craft:docs:feature` - Use `update "feature-name"` instead
- `/craft:docs:generate` - Use `update --force` instead (single-page generation is `/folio:docs:generate`)

## ADHD-Friendly Design

1. **One command** - No multi-step process to remember
2. **Smart defaults** - Detects what's needed automatically
3. **Visual progress** - See each phase completing
4. **Clear summary** - Know exactly what was done
5. **Next steps** - Always shows what to do next
6. **Interactive control** - **NEW:** Category-level prompts for transparency
7. **Batch operations** - **NEW:** Group identical changes, single prompt per category
8. **Preview mode** - **NEW:** See changes before applying

---

## Implementation Instructions

When this command is invoked with `--interactive` or `-i`:

### Phase 1: Detection

Run both utilities to detect issues:

```bash
# Run detector
python3 utils/docs_detector.py . v2.5.1

# Run validator
python3 utils/help_file_validator.py .
```

Or use Python API:

```python
from utils.docs_detector import DocsDetector
from utils.help_file_validator import HelpFileValidator, IssueType

# Initialize
detector = DocsDetector('.')
validator = HelpFileValidator('.')

# Run detection
current_version = "v2.5.1"  # Get from .STATUS or args
detection_results = detector.detect_all(current_version)
validation_issues = validator.validate_all()
```

### Phase 2: Group Categories

Group detected issues for interactive prompts:

```python
# Detection results structure:
# detection_results = {
#     'version_refs': DetectionResult(...),
#     'command_counts': DetectionResult(...),
#     'broken_links': DetectionResult(...),
#     'stale_examples': DetectionResult(...),
#     'missing_help': DetectionResult(...),
#     'outdated_status': DetectionResult(...),
#     'inconsistent_terms': DetectionResult(...),
#     'missing_xrefs': DetectionResult(...),
#     'outdated_diagrams': DetectionResult(...)
# }

# Group by priority
high_priority = ['version_refs', 'command_counts', 'broken_links']
medium_priority = ['missing_help', 'outdated_status', 'inconsistent_terms']
low_priority = ['stale_examples', 'missing_xrefs', 'outdated_diagrams']

# Filter categories with issues
categories_with_issues = [
    (key, result) for key, result in detection_results.items()
    if result.found and result.count > 0
]
```

### Phase 3: Interactive Prompts

Use `AskUserQuestion` for each category group (max 4 questions per prompt):

```python
# Example: Version references category
version_result = detection_results['version_refs']

if version_result.found:
    # Prepare summary
    summary = f"Found {version_result.count} version references to update"
    examples = version_result.items[:3]  # Show first 3

    # Build question
    question = f"{summary}\n\nUpdate version from X to {current_version} in:\n"
    for item in examples:
        question += f"  • {item['file']} (line {item['line']})\n"
    if version_result.count > 3:
        question += f"  ... and {version_result.count - 3} more files\n"

    # Use AskUserQuestion tool
    response = AskUserQuestion({
        "questions": [{
            "question": "Should I update these version references?",
            "header": "Version Refs",
            "multiSelect": false,
            "options": [
                {
                    "label": "Yes, update all",
                    "description": f"Update {version_result.count} files to {current_version}"
                },
                {
                    "label": "Preview changes first",
                    "description": "Show detailed diff before applying"
                },
                {
                    "label": "Skip this category",
                    "description": "Leave version references unchanged"
                }
            ]
        }]
    })
```

**Grouping Strategy:**

Group related categories into single prompts (max 4 questions):

- **Prompt 1:** Version refs + Command counts (metadata updates)
- **Prompt 2:** Broken links + Missing cross-refs (link issues)
- **Prompt 3:** Missing help + Outdated status (documentation completeness)
- **Prompt 4:** Stale examples + Inconsistent terminology (content quality)

### Phase 4: Apply Updates

Based on user responses, apply selected updates:

```python
# Example: Apply version reference updates
if user_selected_version_refs:
    for item in version_result.items:
        file_path = item['file']
        old_version = item['old_version']
        new_version = item['new_version']

        # Read file
        content = read_file(file_path)

        # Replace old version with new
        updated = content.replace(old_version, new_version)

        # Write back
        write_file(file_path, updated)
```

**Update Strategies by Category:**

| Category | Update Method |
|----------|---------------|
| `version_refs` | String replacement (regex: `v?\d+\.\d+\.\d+`) |
| `command_counts` | String replacement (e.g., "99 commands" → "101 commands") |
| `broken_links` | Fix file paths, update anchors |
| `missing_help` | Add YAML frontmatter to command files |
| `outdated_status` | Change status markers (WIP → Complete) |
| `inconsistent_terms` | Replace with canonical form |
| `missing_xrefs` | Add related command links |
| `stale_examples` | Update code snippets |
| `outdated_diagrams` | Regenerate Mermaid diagrams |

### Phase 5: Summary Report

Generate ADHD-friendly summary:

```text
╭─────────────────────────────────────────────────────────────╮
│ ✅ DOCUMENTATION UPDATE COMPLETE (Interactive Mode)         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Categories Updated:                                         │
│   ✓ Version references: 12 files updated                    │
│   ✓ Command counts: 4 files updated                         │
│   ✓ Broken links: 3 fixed                                   │
│   ⊘ Missing help: Skipped by user                           │
│                                                             │
│ Files Modified: 19                                          │
│ Total Changes: 35 updates                                   │
│                                                             │
│ Next Steps:                                                 │
│   1. Review changes: git diff                               │
│   2. Run tests: /craft:test                                  │
│   3. Commit: git add . && git commit                        │
│                                                             │
╰─────────────────────────────────────────────────────────────╯
```

### Flags Handling

- `--interactive`, `-i`: Enable interactive mode (described above)
- `--category=NAME`, `-C NAME`: Filter to single category
- `--auto-yes`: Skip prompts, apply all updates
- `--dry-run`: Show what would be updated without applying

### Error Handling

```python
try:
    # Run detection
    results = detector.detect_all(current_version)
except Exception as e:
    print(f"⚠️ Detection failed: {e}")
    print("Run manually: python3 utils/docs_detector.py . v2.5.1")
    return

# Validate results
if not results:
    print("✅ No documentation issues found")
    return

# Continue with interactive prompts...
```

### Testing

Before deploying, test with:

```bash
# Test detection
python3 utils/docs_detector.py . v2.5.1

# Test validation
python3 utils/help_file_validator.py .

# Test integration
python3 tests/test_docs_utilities.py
```

All 7 integration tests should pass.
