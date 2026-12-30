# Quick Reference: CLAUDE.md Commands

> **Fast lookup** for creating, syncing, and editing `CLAUDE.md`.

> **Note (2026-07 v4 consolidation):** `/craft:docs:claude-md:init`, `:sync`, and `:edit` were folded into the `claude-md-lifecycle` skill, so there are no slash commands. Ask in plain words ("create a CLAUDE.md", "sync CLAUDE.md", "edit CLAUDE.md"). See [`skills/docs/claude-md/SKILL.md`](https://github.com/Data-Wise/craft/blob/dev/skills/docs/claude-md/SKILL.md) for the full reference.

**3 Phases** · **3 Templates** · **Show Steps First Pattern**

---

## Summary

| Ask | Purpose | Options |
|-----|---------|---------|
| "create a CLAUDE.md" | Create from a template | `--type`, `--force`, `--dry-run`, `--global` |
| "sync CLAUDE.md" | Update metrics, audit, fix, optimize | `--fix`, `--optimize`, `--section`, `--dry-run`, `--global` |
| "edit CLAUDE.md" | Edit sections in your editor | `--section`, `--editor`, `--optimize`, `--no-hints`, `--no-validate`, `--global` |

Add an option to the request, for example "sync CLAUDE.md --fix".

---

## Quick Start

```text
# New project - create CLAUDE.md
"create a CLAUDE.md"

# Existing project - update metrics and audit
"sync CLAUDE.md"

# Sync with auto-fix
"sync CLAUDE.md --fix"
```

---

## init - Create from Template

### Basic Usage

```text
# Auto-detect project type
"create a CLAUDE.md"

# Force a specific project type
"create a CLAUDE.md --type plugin"
"create a CLAUDE.md --type teaching"
"create a CLAUDE.md --type r-package"

# Overwrite existing
"create a CLAUDE.md --force"

# Preview without creating
"create a CLAUDE.md --dry-run"
```

If `CLAUDE.md` already exists and `--force` is not set, the skill points you to sync instead.

### Templates

| Type | For | Auto-Detected When |
|------|-----|---------------------|
| `plugin` | Craft plugins | `.claude-plugin/plugin.json` exists |
| `teaching` | Quarto course sites | `_quarto.yml` + `course.yml` exist |
| `r-package` | R packages | `DESCRIPTION` exists |

### Auto-Populated Variables

**Plugin template (18 variables):**

- Name, version, description from `plugin.json`
- Command/skill/agent counts from directory scan
- Repository URL from git remote
- Documentation URL from `plugin.json`

**Teaching template (21 variables):**

- Course name/code from `course.yml`
- Semester, instructor from `course.yml`
- Week/assignment/exam counts from filesystem

**R package template (14 variables):**

- Package metadata from `DESCRIPTION`
- Function/test/vignette counts from directories
- Dependencies from `DESCRIPTION`

---

## sync - Unified Sync Pipeline

### Basic Usage

```text
# Update metrics and audit all sections
"sync CLAUDE.md"

# Specific section only
"sync CLAUDE.md --section status"
"sync CLAUDE.md --section commands"
"sync CLAUDE.md --section testing"

# Sync + auto-fix
"sync CLAUDE.md --fix"

# Sync + optimize
"sync CLAUDE.md --optimize"

# Preview without applying
"sync CLAUDE.md --dry-run"
```

### Phases

| Phase | What | Runs |
|-------|------|------|
| Detect | Project type, version source | Always |
| Update Metrics | Version, counts, tests, docs% | Always |
| Audit | Checks below + anti-patterns + line budget | Always |
| Fix | Auto-fix fixable issues | With `--fix` |
| Optimize | Enforce the line budget, move detail to other files | With `--optimize` |

### Checks Performed

| Check | Severity | Auto-fix | Description |
|-------|----------|----------|-------------|
| Version sync | Warning | Updated in the metrics phase, no `--fix` needed | CLAUDE.md version vs source |
| Stale commands | Error | Yes | Commands that no longer exist |
| Undocumented commands | Info | No | Commands missing from CLAUDE.md |
| Broken links | Error | Yes | Dead internal links |
| Missing sections | Warning | No | Required sections absent |
| Status alignment | Warning | Only with `--scope warnings` | Progress vs `.STATUS` |

`--fix` repairs errors only. To repair warnings too, run the script: `PYTHONPATH=. python3 utils/claude_md_sync.py --fix --scope warnings`.

### Output Format

```text
Phase 1: Detect
  Project type: craft-plugin
  Version source: .claude-plugin/plugin.json

Phase 2: Update Metrics
  Version: v2.11.0 → v2.12.0

Phase 3: Audit
  ❌ 2 stale command references (fixable)

Phase 4: Fix
  ✅ Removed 2 stale command references
```

---

## edit - Section Editing

### Basic Usage

```text
# Interactive section selection
"edit CLAUDE.md"

# Edit a specific section by name
"edit CLAUDE.md --section testing"

# Skip the TODO hints
"edit CLAUDE.md --no-hints"
```

### Interactive Flow

```text
1. List sections with line ranges
2. Pick a section (number, all, or cancel)
3. Insert TODO hints (unless --no-hints)
4. Open in editor (iA Writer default)
5. Make changes, save, and say "done"
6. Strip TODO hints and run the audit (unless --no-validate)
7. Preview the diff and confirm
```

### Editors

| `--editor` / `-e` | Opens |
|-------------------|-------|
| `ia` (default) | iA Writer |
| `code` | VS Code |
| `sublime` | Sublime Text |
| `cursor` | Cursor |

---

## Common Workflows

### New Project Setup

```text
1. "create a CLAUDE.md"
2. "edit CLAUDE.md"          # Customize
3. "sync CLAUDE.md"          # Validate
4. git add CLAUDE.md && git commit -m "docs: add CLAUDE.md"
```

### Weekly Maintenance

```text
1. "sync CLAUDE.md --fix"
2. git add CLAUDE.md && git commit -m "docs: update CLAUDE.md"
```

### Pre-Release

```text
1. "sync CLAUDE.md --fix"
2. "sync CLAUDE.md --optimize"
3. git add CLAUDE.md && git commit -m "docs: prepare CLAUDE.md for release"
```

---

## Options

| Option | Short | Phases | Purpose |
|--------|-------|--------|---------|
| `--dry-run` | `-n` (sync) | init, sync | Preview without applying |
| `--global` | `-g` | all | Target `~/.claude/CLAUDE.md` |
| `--type` | - | init | Set the project type |
| `--force` | - | init | Overwrite existing file |
| `--fix` | - | sync | Auto-fix fixable issues |
| `--optimize` | `-o` (sync) | sync, edit | Condense to the line budget |
| `--section` | `-s` (sync) | sync, edit | Sync: `status`, `commands`, `testing`, `all`. Edit: section name |
| `--editor` | `-e` | edit | Choose the editor |
| `--no-hints` | - | edit | Skip the TODO hints |
| `--no-validate` | - | edit | Skip the audit after editing |

---

## Project Type Detection

If several project types match, the skill uses the one with the highest confidence. Override it with `--type`:

```text
"create a CLAUDE.md --type r-package"
```

---

## Layered Architecture (v2.22.0)

CLAUDE.md uses a layered system to minimize per-session token cost.

### Token Budget Breakdown

| Layer | Loaded | Lines | Purpose |
|-------|--------|-------|---------|
| `CLAUDE.md` | Always | ~82 | Quick commands, workflow constraints, troubleshooting |
| `~/.claude/rules/*.md` | Always | ~221 | Behavioral imperatives (spec-only-mode, brainstorm-mode, etc.) |
| `MEMORY.md` | Always | ~28 | Cross-session learnings (capped at 200 lines) |
| **Total always-loaded** | | **~330 lines** | **~4000 tokens/session** |

| Layer | Loaded | Purpose |
|-------|--------|---------|
| `~/.claude/reference/` | On-demand | Global: MCP servers, plugins, shell workflow, release automation |
| `.claude/reference/` | On-demand | Project: agents, test suite, project structure |

**On-demand loading trigger:** Claude Code loads reference files when it encounters a pointer in CLAUDE.md (e.g., "see `.claude/reference/`") and the user's question relates to that topic. The files are NOT loaded every session — only when contextually relevant.

### Budget Enforcement

The `scripts/claude-md-budget-check.sh` script (also runs as a pre-commit hook) enforces:

- CLAUDE.md stays under the configured line budget (default: 150 lines)
- Budget reads from `.claude-plugin/config.json`, then the default of 150. The sync also reads `package.json`

### Generate Reference Files

```bash
# Auto-generate from filesystem state
PYTHONPATH=. python3 utils/claude_md_sync.py --generate-reference
```

Creates/refreshes `.claude/reference/` with current agent inventory, test file classification, and project structure counts.

### Session-End Auto-Sync

`/craft:finish` automatically:

1. Checks CLAUDE.md for stale counts, in the craft repo only (Step 1.7)
2. Updates `.STATUS` (Step 1.8)
3. Syncs CLAUDE.md before it commits, never on `main` or `master` (Step 1.10)

---

## Integration Points

### With /craft:check

```bash
# Includes the CLAUDE.md health check
/craft:check --for pr
```

### With worktrees

```bash
git worktree add ~/.git-worktrees/project/feature-xyz -b feature/xyz dev
cd ~/.git-worktrees/project/feature-xyz

# If CLAUDE.md is missing, ask: "create a CLAUDE.md"
```

### With /craft:docs:update

Run `/craft:docs:update`, then ask "sync CLAUDE.md".

---

## Troubleshooting

| Issue | Quick Fix |
|-------|-----------|
| "Could not detect project type" | Ask "create a CLAUDE.md --type plugin" (or `teaching`, `r-package`) |
| Version mismatch | Ask "sync CLAUDE.md" |
| Stale commands | Ask "sync CLAUDE.md --fix" |
| File over the line budget | Ask "sync CLAUDE.md --optimize" |
| Section not found | Ask "edit CLAUDE.md" to list the sections |
| Changes not applying | Check file permissions |

---

## Tips & Best Practices

1. **Preview First** - Add `--dry-run` before applying changes
2. **Frequent Syncs** - Sync after major changes
3. **Keep Concise** - Use `--optimize` to stay within the line budget
4. **Section Editing** - Edit one section instead of the entire file
5. **Git Integration** - Commit CLAUDE.md changes separately

---

## See Also

- **Tutorial:** [CLAUDE.md Workflows](../tutorials/claude-md-workflows.md)
- **Skill:** `skills/docs/claude-md/` (init/sync/edit folded into this skill in the v4 consolidation)
- **Guide:** [Interactive Commands](../guide/interactive-commands.md)
- **Templates:** `templates/claude-md/`

---

**Version:** 1.1.0
**Last Updated:** 2026-02-18
**Craft Version:** v2.22.0+
