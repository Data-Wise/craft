# Tutorial: Session Wrap with Memory Optimization & Settings Sync

**Commands covered:** `/craft:finish`  
**Added in:** v2.49.0  
**Time:** ~10 minutes

---

## Overview

When you run `/craft:finish` at the end of a session, two extra steps run automatically:

1. **Step 1.10.5 — Claude Settings Sync**: detects drift between your global `~/.claude/settings.json` and the project's `.claude/settings.json`, and flags rules files that changed since the last session.

2. **Step 1.12 — Memory Optimize**: audits your project's memory directory for orphaned files, ghost index entries, stale project memories, and suspected duplicate entries — then offers to rebuild the index.

---

## Step-by-step

### 1. Run `/craft:finish` as usual

```
/craft:finish
```

The earlier steps run first (CLAUDE.md check, `.STATUS`, doc drift). Then you'll see the new output.

### 2. Settings Sync output (Step 1.10.5)

If drift is found between your global and project settings, you'll see:

```
⚙️  SETTINGS CHECK:
  Allowlist: 3 entries in global not in project settings
  Rules updated since last session: response-style.md
  → Ask Claude to sync CLAUDE.md (docs/claude-md skill) to pull in updated rules
```

**No output = no drift.** The step is silent when everything is in sync.

Settings sync is **read-only** — it never modifies `settings.json`. It reports; you decide what to do.

### 3. Memory Optimize output (Step 1.12)

After memory capture, the audit runs:

```
🧹 MEMORY AUDIT (95 files, 92 index entries):
  Orphans: 3  (files in dir, missing from index)
  Ghosts:  1  (index entries pointing to missing files)
  Stale:   2  (type=project, >90 days since last edit)
  Dupes:   0  suspected pairs
```

**No output = clean.** The step is silent when 0 issues are found.

### 4. Accept or leave the memory fixes

The audit does not ask by itself. After the summary, one question lists every change to the
project files that needs your yes, the memory index among them:

| Choice | Effect |
|--------|--------|
| **Accept the index fixes** | Writes a new MEMORY.md (sorted by type: feedback → user → project → reference). Removes ghost entries. Adds orphaned files to the index using their `description:` frontmatter. Archived entries stay in their `ARCHIVE*.md`. **Never deletes files.** |
| **Leave them out** | Nothing changes. You can fix the list by hand. |

### 5. Index rebuild safety

The rebuild writes to a temp file first, validates the entry count, then atomically renames it over the existing `MEMORY.md`. If the sanity check fails (the new count is not exactly the expected count), the original file is left untouched and you'll see an error.

---

## Opt-out

Both steps respect opt-out environment variables. Set these before starting Claude Code:

```bash
export SKIP_MEMORY_OPTIMIZE=1   # skip memory optimization
export SKIP_SETTINGS_SYNC=1     # skip settings sync
claude
```

---

## Common questions

**Why do I have orphaned memory files?**  
Orphans happen when you write a memory file but forget to add it to `MEMORY.md`, or when `MEMORY.md` is synced between sessions and the new files haven't been indexed yet. Accepting the index fixes adds them.

**Why does the settings drift check exist?**  
The global `~/.claude/settings.json` accumulates allowlist entries as you add permissions across projects. These don't automatically propagate to project-level settings files. The check surfaces the gap so you can decide whether to sync them.

**What's a "ghost" entry?**  
A ghost entry is a line in `MEMORY.md` that links to a `.md` file that no longer exists in the memory directory. This can happen after manual cleanup. The rebuild removes ghost entries; it never recreates the missing files.

---

## See also

- [Memory Optimization Reference](../help/memory-optimization.md)
- [CLAUDE.md Sync tutorial](claude-md-workflows.md)
- `/craft:finish` command reference
