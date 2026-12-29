
# CLAUDE.md sync phase - Unified CLAUDE.md Sync

## Table of Contents

<!-- Sections in this reference; keep in sync. -->

Synchronize CLAUDE.md with project state. Runs a 4-phase pipeline: detect project type → update metrics → audit for issues → optionally fix and optimize.

Audit always runs after updates. Fix and optimize are flag-controlled.

## What It Does

1. **Detect** - Project type, version source, counts
2. **Update Metrics** - Version, command/skill/agent counts, test count, docs%
3. **Audit** - 5 validation checks + anti-pattern detection + budget check
4. **Fix** (with `--fix`) - Auto-fix fixable issues
5. **Optimize** (with `--optimize`) - Enforce < 150 line budget, move bloat to detail files

## Anti-Pattern Blocking

Sync **refuses** to add these to CLAUDE.md:

| Pattern | Detection | Action |
|---------|-----------|--------|
| Release notes | `^### v\d+\.\d+` or `Released \d{4}` | Block → redirect to VERSION-HISTORY.md |
| Diffstats | `Files Changed:.*+.*/-` | Block → delete |
| "What Shipped" | `What Shipped\|Merged PR` | Block → redirect |
| Completed features | `Status.*Complete\|Released ✅` | Block → redirect |
| Phase details | `^### Phase \d` | Block → redirect |

## --global Flag

When `--global` is passed, targets `~/.claude/CLAUDE.md` instead of the project-local file.

```python
import os
from pathlib import Path

if "--global" in args or "-g" in args:
    target_path = Path.home() / ".claude" / "CLAUDE.md"
else:
    target_path = Path.cwd() / "CLAUDE.md"
```

## Show Steps First Pattern

### Default Flow (no flags)

```
ask "sync CLAUDE.md"

Phase 1: Detect
  Project type: craft-plugin
  Version source: .claude-plugin/plugin.json

Phase 2: Update Metrics
  Version: v2.11.0 → v2.12.0 (changed)
  Commands: 104 (unchanged)
  Tests: 1111 (unchanged)

Phase 3: Audit
  ✅ Version now matches source
  ✅ Commands documented
  ✅ Links valid
  ⚠️ File is 280 lines (budget: 150)
  ⚠️ Contains release history (174 lines)
  ⚠️ 21 anti-patterns detected

2 warnings found. Run with --optimize to enforce budget.
```

### With --fix flag

```
ask "sync CLAUDE.md --fix"

[Phase 1-2 same as above; Phase 2 already updated the version]

Phase 3: Audit
  ❌ 2 stale command references (fixable)

Phase 4: Fix
  ✅ Removed 2 stale command references

Applied 2 fixes.
```

By default `--fix` repairs errors only (stale commands, broken links). Warnings are reported, not fixed.

### With --optimize flag

```
ask "sync CLAUDE.md --optimize"

[Phase 1-2 same as above]

Phase 3: Audit
  ⚠️ File is 280 lines (budget: 150)

Phase 4: Optimize
  CLAUDE.md is 280 lines (budget: 150). Found cuts:

  ✂️ Release History (174 lines)
     → Move to docs/VERSION-HISTORY.md
     → Replace with: "-> Release history: [VERSION-HISTORY.md](...)"

  ✂️ Feature Matrix (40 lines)
     → Move to docs/VERSION-HISTORY.md
     → Replace with: "-> Feature status: [VERSION-HISTORY.md](...)"

  ✂️ Per-test breakdown (25 lines)
     → Collapse to summary (8 lines)

  Result: 280 → 138 lines (-142, -51%)

  Apply optimizations? [y/n]
```

### With --dry-run flag

```
ask "sync CLAUDE.md --dry-run"

Phase 1: Detect
  Project type: craft-plugin

Phase 2: Would update:
  Version: v2.11.0 → v2.12.0

Phase 3: Would report:
  2 warnings, 0 errors

(Dry run - no changes applied)
```

### With --section flag

```
ask "sync CLAUDE.md --section status"

Phase 1: Detect
  Project type: craft-plugin

Phase 2: Update Metrics (section: status)
  Version: v2.11.0 → v2.12.0 (changed)
  Documentation: 98% (unchanged)

(Skipped: commands, testing)
```

## Phased Output

Sync always shows progress through each phase:

```
Phase 1: Detect ─────────────────────────
  Type: craft-plugin
  Source: .claude-plugin/plugin.json

Phase 2: Update Metrics ─────────────────
  [1/6] Version... v2.11.0 → v2.12.0 ✓
  [2/6] Commands... 104 (unchanged) ✓
  [3/6] Skills... 21 (unchanged) ✓
  [4/6] Agents... 8 (unchanged) ✓
  [5/6] Tests... 1111 (unchanged) ✓
  [6/6] Docs%... 98% (unchanged) ✓

Phase 3: Audit ──────────────────────────
  [✓] Version sync
  [✓] Command coverage
  [✓] Links valid
  [✓] Required sections
  [✓] Status alignment
  [⚠] Budget: 280/150 lines (OVER)
  [⚠] Anti-patterns: 21 detected

Summary: 1 metric updated, 0 errors, 2 warnings
```

## Execution

```python
#!/usr/bin/env python3
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from utils.claude_md_sync import CLAUDEMDSync, sync_claude_md

# Determine target path
if "--global" in sys.argv or "-g" in sys.argv:
    target = Path.home() / ".claude" / "CLAUDE.md"
else:
    target = Path.cwd() / "CLAUDE.md"

if not target.exists():
    print("❌ CLAUDE.md not found. Ask \"create CLAUDE.md\" to create it.")
    sys.exit(1)

# Parse flags
fix = "--fix" in sys.argv
optimize = "--optimize" in sys.argv or "-o" in sys.argv
dry_run = "--dry-run" in sys.argv or "-n" in sys.argv

# Determine section
section = "all"
if "--section" in sys.argv or "-s" in sys.argv:
    flag = "--section" if "--section" in sys.argv else "-s"
    idx = sys.argv.index(flag)
    if idx + 1 < len(sys.argv):
        section = sys.argv[idx + 1]

# Run sync
result, report = sync_claude_md(
    path=target,
    fix=fix,
    optimize=optimize,
    dry_run=dry_run,
    section=section,
)

print(report)

# If --optimize requested, invoke optimizer after sync
if optimize and not dry_run:
    from utils.claude_md_optimizer import CLAUDEMDOptimizer
    optimizer = CLAUDEMDOptimizer(target)
    opt_result = optimizer.optimize(dry_run=dry_run)
    print(optimizer.generate_report(opt_result))

sys.exit(0 if not result.has_errors else 1)
```

## Budget Enforcement

When CLAUDE.md exceeds the 150-line budget, sync reports it as a warning:

```
⚠️ CLAUDE.md is 280 lines (budget: 150)
   Run with --optimize to enforce budget
   Or edit manually: ask "edit CLAUDE.md"
```

The budget is resolved from:

1. `.claude-plugin/config.json` → `claude_md_budget`
2. `package.json` → `claudeMd.budget`
3. Default: 150 lines

> **Note:** Do NOT put `claude_md_budget` in `plugin.json` — Claude Code's strict schema rejects unrecognized keys and breaks plugin loading.

## Section-Specific Updates

```text
# Update only version/status
ask "sync CLAUDE.md --section status"

# Update only commands
ask "sync CLAUDE.md --section commands"

# Update only testing
ask "sync CLAUDE.md --section testing"
```

## Pointer Architecture

When `--optimize` moves content, it uses pointer lines:

```markdown
-> Release history: [VERSION-HISTORY.md](docs/VERSION-HISTORY.md)
-> Architecture: [ARCHITECTURE.md](docs/ARCHITECTURE.md)
-> Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
-> Command reference: [COMMANDS.md](docs/COMMANDS.md)
```

Claude Code naturally follows markdown links when users ask about those topics.

## Integration

### Pre-Commit Workflow

```text
# Before committing
ask "sync CLAUDE.md"
# Shows any drift

# If issues found
ask "sync CLAUDE.md --fix"
# Auto-fixes what it can

# If over budget
ask "sync CLAUDE.md --optimize"
# Moves bloat to detail files
```

### With /craft:check

The check command calls sync internally as part of its validation pipeline.

## Error Handling

### CLAUDE.md Not Found

```
❌ CLAUDE.md not found.
Ask "create CLAUDE.md" to create one.
```

### Project Type Unknown

```
⚠️ Could not detect project type.
Sync will check basic structure only (version, links, sections).
```

## Related Phases

| Ask | Purpose |
|---------|---------|
| "create CLAUDE.md" | Create new CLAUDE.md from lean template |
| "edit CLAUDE.md" | Interactive editing with iA Writer |
