# /craft:finish

> **Session completion and context capture - never lose progress at session boundaries.**

---

## Synopsis

```bash
/craft:finish
```

---

## Description

ADHD-friendly session completion command that captures what you accomplished before you forget. Analyzes git changes, updates `.STATUS`, generates commit messages, and preserves context for next session.

**Key features:**

1. **Gather Activity** - Detect commits, changed files, current .STATUS
2. **Spec Check** - Find implementing specs for archival
3. **Doc Health** - Run documentation detectors for staleness
4. **Project Files** - Check CLAUDE.md, AGENTS.md and memory; update .STATUS and the roadmap, in any repo
5. **Memory Capture** - Save session learnings to MEMORY.md (v2.31.0)
6. **Insights Capture** - Write friction facet JSON for analysis (v2.31.0)
7. **Worktree Status** - Show branch ahead/behind, ORCHESTRATE progress (v2.31.0)
8. **Interactive Summary** - Present findings, confirm with user
9. **Auto-Git** - Commit + push after confirmation (v2.31.0)

**ADHD Insight:** Most context loss happens at session boundaries. This command prevents that.

---

## Interactive Summary

```
+---------------------------------------------------------+
| SESSION SUMMARY                                         |
|---------------------------------------------------------|
|                                                         |
| COMPLETED:                                              |
|    - [Inferred from commits/changes]                    |
|                                                         |
| IN PROGRESS:                                            |
|    - [Uncommitted changes detected]                     |
|                                                         |
| SYNCED: [if CLAUDE.md counts changed]                   |
|    - CLAUDE.md: commands 106->107, tests 109->112       |
|                                                         |
| PROJECT FILES: [one line per file, if not current]      |
|    - CLAUDE.md: 1 fix (version), 1 to ask (dead link)   |
|    - docs/ROADMAP.md: 1 item finished, v1.4.0 to add    |
|                                                         |
| MEMORY: [if learnings captured]                         |
|    - Saved 2 learnings to MEMORY.md                     |
|                                                         |
| FRICTION: [if 3+ events]                                |
|    - wrong_approach (2), buggy_code (1)                 |
|    -> ask "generate insights report" for full analysis   |
|                                                         |
| WORKTREE: [if in worktree]                              |
|    - Branch: feature/my-feature (+12 ahead, -0 behind)  |
|    - ORCHESTRATE: 8/15 increments complete               |
|                                                         |
| FILES CHANGED:                                          |
|    - [file1.py] - [brief description]                   |
|                                                         |
|---------------------------------------------------------|
| A) Yes - Full auto: .STATUS + commit + push + sync      |
| B) Let me edit what was completed                        |
| C) Skip .STATUS update (just suggest commit)             |
| D) Cancel (don't save anything)                          |
+---------------------------------------------------------+
```

---

## Options

| Option | What It Does |
|--------|-------------|
| **A) Full auto** | Fix the project files (asks once for anything but mechanical facts), update .STATUS, commit this session's files, push to remote |
| **B) Edit** | Manually describe accomplishments, then auto-update |
| **C) Skip .STATUS** | Only generate commit message suggestion; change no project file |
| **D) Cancel** | Exit without changes |

---

## Auto-Git (v2.31.0)

After Option A, automatically commits and pushes:

- Commits only the files changed in this session (never `git add -A`); other staged files stay staged
- Generates commit message from session summary
- Pushes to current branch with `-u` flag
- Pushes only when that commit is the only one going out, or when the branch is new on the remote. If you have
  earlier unpushed commits, or the remote changed, it keeps the commit on your machine, lists the differences
  and asks you

**Safety constraints:**

- Never force-pushes, and never rebases, merges or pulls: combining the two sides is your decision
- Skips entirely on `main` and `master` (in any letter case), and when no branch is checked out
- Skips while a merge, cherry-pick, revert or `git am` is not finished
- Does not create a branch again that was deleted on the remote
- Never pushes when the commit failed
- Only pushes current branch
- Reports errors gracefully without blocking .STATUS update

---

## Project Files

In whichever repo you run it, `/craft:finish` looks at the files that exist and skips the rest:

| File | What it finds | What it changes |
|------|---------------|-----------------|
| `CLAUDE.md`, `.claude/CLAUDE.md`, `AGENTS.md` | Missing links, paths, `make` targets and `npm` scripts; wrong versions; statements this session made untrue; contradictions between the two files | Versions, counts and moved paths directly; the rest after one question |
| Memory (active profile) | Notes missing from the index, index entries without a file, bad frontmatter, stale and duplicate notes | The index, after the same question |
| `.STATUS` | A `version:` that differs from the manifest | What was done, what is next, what is open |
| `ROADMAP.md` in the root, `docs/` or `docs/specs/` | Finished items, a released version it does not mention | Marks items, adds the version |

It says nothing when all is current, never creates a missing file, never touches another repo or
a global file, and on `main` it only reports. The mechanical part is a report-only script you can
also run alone, from the repo you want to check:

```bash
python3 <craft>/skills/workflow/adhd-workflow/scripts/project_files_check.py
```

---

## Learning Loop (v2.31.0)

### Memory Capture (Step 1.11)

Scans the session for learnings worth persisting:

- Errors with workarounds
- Repeated friction (2+ occurrences)
- User-stated learnings ("remember", "always", "never")

Deduplicates against existing MEMORY.md entries (60% word overlap). User confirms which learnings to save via multiSelect prompt.

### Insights Capture (Step 1.13)

Writes session metadata to `~/.claude/usage-data/facets/session-<timestamp>.json`:

- Friction events (wrong branch, undo-redo, test-fix cycles)
- Session outcome and duration
- Goal category and file count

If 3+ friction events: shows summary and suggests asking "generate insights report" (`brainstorm-insights` skill).

---

## Env Var Opt-Outs

| Variable | Default | Effect |
|----------|---------|--------|
| `SKIP_DOC_CHECK` | unset (runs) | Skip documentation health check |
| `SKIP_DOC_DRIFT` | unset (runs) | Skip doc drift detection |
| `SKIP_PROJECT_FILES_CHECK` | unset (runs) | Skip all project-file checks and the roadmap update |
| `SKIP_CLAUDE_MD_SYNC` | unset (runs) | Skip the CLAUDE.md and AGENTS.md check and count sync |
| `SKIP_SETTINGS_SYNC` | unset (runs) | Skip the check for drift between global and project Claude settings |
| `SKIP_MEMORY_UPDATE` | unset (runs) | Skip memory capture |
| `SKIP_MEMORY_OPTIMIZE` | unset (runs) | Skip the memory audit |
| `SKIP_INSIGHTS` | unset (runs) | Skip insights facet write |
| `SKIP_WORKTREE_STATUS` | unset (runs) | Skip worktree status |
| `SKIP_GIT_SYNC` | unset (runs) | Skip auto-commit and push |

---

## Special Cases

| Scenario | Behavior |
|----------|----------|
| No .STATUS file | Suggest commit only, offer to create .STATUS |
| No git changes | Ask what was accomplished, update .STATUS only |
| No git repo | Update .STATUS only, note missing repo |
| On main branch | Report only: no project-file changes, no auto-git |
| Implementing specs found | Offer to archive as complete |

---

## Typical Session Flow

```
        [work happens]
END:    /craft:finish       # "Save context"
```

**Emergency exit (30 seconds):**

```
/craft:finish → A (accept auto-summary) → done
```

---

## See Also

- **Decision support:** `/craft:next` - What to do next (renamed from `/workflow:next`, v4)
- **Insights:** ask "generate insights report" (`brainstorm-insights` skill) - Friction analysis (renamed from `/craft:workflow:insights`, v4)
