<!--
Canonical body for the ADHD-workflow "Session Completion" operation.
Source of truth for /done. Loaded by:
  - skills/workflow/adhd-workflow/SKILL.md (operation 1, NL-triggered)
  - commands/finish.md (the /craft:finish slash shim)
Do not duplicate this content into the command shim — edit it here.
See docs/adr/ADR-002-done-command-skill-consolidation.md for the rationale.
-->

# Session Completion & Context Capture (the `/done` procedure)

The ADHD-friendly session-completion flow: capture progress before it is
forgotten. Follow these steps when the user wraps up a session (via the
`adhd-workflow` skill's natural-language match or the `/craft:finish`
slash shim).

## Table of Contents

- [Purpose](#purpose)
- [When invoked](#when-invoked)
  - [Step 1: Gather Session Activity](#step-1-gather-session-activity)
  - [Step 1.5: Check for Completed Specs](#step-15-check-for-completed-specs)
  - [Step 1.6: Check Documentation Health](#step-16-check-documentation-health)
  - [Step 1.7: CLAUDE.md and AGENTS.md Check](#step-17-claudemd-and-agentsmd-check)
  - [Step 1.8: .STATUS and Roadmap](#step-18-status-and-roadmap)
  - [Step 1.9: Doc Drift Detection](#step-19-doc-drift-detection)
  - [Step 1.10: CLAUDE.md Auto-Sync](#step-110-claudemd-auto-sync)
  - [Step 1.10.5: Claude Settings Sync](#step-1105-claude-settings-sync)
  - [Step 1.11: Memory Capture](#step-111-memory-capture)
  - [Step 1.12: Memory Optimize](#step-112-memory-optimize)
  - [Step 1.13: Insights Capture](#step-113-insights-capture)
  - [Step 1.14: Worktree Status Summary](#step-114-worktree-status-summary)
  - [Step 2: Interactive Session Summary](#step-2-interactive-session-summary)
  - [Step 3: Handle User Choice](#step-3-handle-user-choice)
- [Special Cases](#special-cases)
- [ADHD-Optimized Behaviors](#adhd-optimized-behaviors)
- [Integration with Other Commands](#integration-with-other-commands)
- [Output Formats](#output-formats)
- [Error Handling](#error-handling)
- [Examples](#examples)
- [Related Commands](#related-commands)
- [Shell Integration](#shell-integration)
- [Success Criteria](#success-criteria)

---

## Purpose

The "end session" procedure:

- Captures what was accomplished (before forgetting)
- Checks `CLAUDE.md`, `AGENTS.md` and memory, and updates `.STATUS` and the roadmap
- Suggests a git commit with a generated message
- Preserves context for the next session

**ADHD Insight:** Most context loss happens at session boundaries. This flow prevents that.

---

## When invoked

### Rules for project files

These hold for every step that reads or changes `CLAUDE.md`, `AGENTS.md`, memory,
`.STATUS` or the roadmap, in any repo:

- **Only this repo and its own memory folder.** Never another repo, and never the
  global `CLAUDE.md` or `AGENTS.md`, also when a file in the repo is a link to one.
- **Only files that exist.** Never create one here. Exception: `.STATUS`, if the user
  accepts the offer under [Special Cases](#no-status-file-exists).
- **Steps 1.7, 1.8, 1.10 and 1.12 collect; Step 3 changes.** So "Cancel" leaves the
  files as they are.
- **Fix without asking: mechanical facts.** A version the manifest proves, a count the
  files themselves prove, a path whose new place
  git history shows (`git log --follow --name-status -- <new path>`).
- **Ask first: everything else.** Changed wording, removed lines, merged or deleted
  memory notes. Collect them and ask once (Step 3), never one by one.
- **On `main` or `master`: report only.** Change no tracked file there.
- **One fact, one place.** Project state goes in `.STATUS`, conventions in `CLAUDE.md`,
  lasting lessons in memory, plans in the roadmap; elsewhere point to it.
- **No change, no edit.** Never bump a date on a file where nothing else changed.
- **Quiet when current.** No output for a clean file, otherwise one line per file.

`SKIP_PROJECT_FILES_CHECK=1` skips the checker in all three steps, with the checks by
hand and the roadmap update. The older `SKIP_*` switches still work.

### Step 1: Gather Session Activity

Analyze what happened this session:

1. **Git changes** (uncommitted and recent commits)

   ```bash
   # Uncommitted changes
   git status --short 2>/dev/null

   # Recent commits (last 4 hours)
   git log --oneline --since="4 hours ago" --author="$(git config user.name)" 2>/dev/null
   ```

2. **Files modified**

   ```bash
   git diff --name-status 2>/dev/null
   git diff --cached --name-status 2>/dev/null
   ```

3. **Current .STATUS file** (if exists)
   - Read current "🎯 Next Action"
   - Check "🔴 Blockers"

4. **Stashes** (none of the checks above show them)

   ```bash
   stash_count=$(git stash list 2>/dev/null | wc -l | tr -d ' ')
   if [ "$stash_count" -gt 0 ]; then
       echo "$stash_count stash(es) on this machine only"
   fi
   ```

   Show the count in the Step 2 summary. Worktrees share one stash list, so a stash may
   belong to another branch or session: report it, never pop or drop it.

### Step 1.5: Check for Completed Specs

Check if any specs were being implemented this session:

```bash
# Find specs with status: implementing
find docs/specs -name "SPEC-*.md" -exec grep -l "Status: implementing" {} \;

# Check if current work matches any spec topics
for spec in docs/specs/SPEC-*.md; do
    topic=$(basename "$spec" | sed 's/SPEC-//;s/-[0-9].*\.md//')
    if git log --oneline -5 | grep -qi "$topic"; then
        echo "Spec match: $spec"
    fi
done
```

If implementing specs found, offer archival in summary (Step 2).

### Step 1.6: Check Documentation Health

Run documentation detectors to identify gaps and staleness. The detector library
is optional and is not part of this plugin; when it is missing, do the generic checks
below by hand instead of reporting a clean result:

```bash
WORKFLOW_LIB="$HOME/.claude/commands/workflow/lib"
if [ -f "$WORKFLOW_LIB/run-all-detectors.sh" ]; then
    source "$WORKFLOW_LIB/run-all-detectors.sh"
    doc_warnings=$(run_all_detectors)
else
    echo "Detector library not installed ($WORKFLOW_LIB/run-all-detectors.sh); run the generic checks by hand."
fi
```

**Generic checks (any repo, when the library is missing):** the project's own
claims in `CLAUDE.md` still match the files they name; relative links in tracked
`.md`/`.qmd` files resolve; a generated README matches its source; the changelog
covers the commits since the last tag. Report only what you actually ran.

**What gets checked:**

1. CLAUDE.md staleness (features added but not documented)
2. Orphaned docs (files not linked in mkdocs.yml or README)
3. README/docs divergence (inconsistent content)
4. Missing CHANGELOG entries (undocumented commits)

**Output format:**

```
🔍 Checking documentation health...

⚠️  2 DOCUMENTATION WARNING(S):

🔴 HIGH Priority: 2
🟡 MEDIUM Priority: 0

─────────────────────────────────────────────────
🔴 HIGH: 7 orphaned documentation file(s) found
   Type: orphaned-page
   💡 Add orphaned files to mkdocs.yml navigation or remove if obsolete
─────────────────────────────────────────────────
```

**Severity levels:**

- 🔴 **HIGH**: Block flow, require acknowledgment
- 🟡 **MEDIUM**: Show in summary, don't block
- 🟢 **LOW**: Mention count only

**ADHD-Friendly approach:**

- Fast scan (< 500ms total)
- Visual hierarchy (severity colors)
- Actionable suggestions
- Optional - can skip with environment variable: `SKIP_DOC_CHECK=1`

### Step 1.7: CLAUDE.md and AGENTS.md Check

**In craft only**, run the sync pipeline to detect stale counts in CLAUDE.md:

```bash
# Only the craft repo ships utils/claude_md_sync.py; elsewhere there is nothing to run.
if [ -f utils/claude_md_sync.py ]; then
    # Run staleness check (detect + report only; --dry-run writes nothing)
    PYTHONPATH=. python3 utils/claude_md_sync.py --dry-run 2>/dev/null
fi
```

**What gets checked:**

1. Command count matches filesystem (`commands/` directory)
2. Skill count matches filesystem (`skills/` directory)
3. Agent count matches filesystem (`agents/` directory)
4. Spec count matches filesystem (`docs/specs/` directory, including `_archive/`)
5. Test count matches latest test run output

**Output format:**

```
🔍 Checking CLAUDE.md accuracy...

  Commands: 107 ✅ (matches)
  Skills:   25 ✅ (matches)
  Agents:   8 ✅ (matches)
  Specs:    30 ✅ (matches)
  Tests:    ~1575 ⚠️ (CLAUDE.md says ~1504, actual ~1575)
```

**Behavior:**

- Runs silently if all counts match (no output unless stale)
- Writes nothing: Step 3 applies the fix (Step 1.10), without asking
- Reports stale counts in session summary (Step 2)

**In every repo**, check `CLAUDE.md`, `.claude/CLAUDE.md` and `AGENTS.md`:

```bash
# FINISH_DIR: absolute path of the adhd-workflow skill folder, i.e. the parent of the
# references/ folder this file was read from.
if [ -f "$FINISH_DIR/scripts/project_files_check.py" ]; then
    python3 "$FINISH_DIR/scripts/project_files_check.py" instructions
else
    echo "project_files_check.py not found: do these checks by hand."
fi
```

It reports links and paths that do not exist, `make` targets and `npm` scripts that do
not exist, versions that differ from the manifest, and versions or counts on which
`CLAUDE.md` and `AGENTS.md` differ. Findings are candidates: read the line first. A path
named as removed, or made by a build, is not a fault. Two counts that differ may count
different things, and neither proves the other wrong: ask before changing one. "Same name" is a hint, not proof
that the file moved.

Then judge what no script can, against what changed this session:

1. **Statements this session made untrue**: a renamed command, a retired hook, a
   changed workflow step.
2. **Contradictions between `CLAUDE.md` and `AGENTS.md`**: the same rule stated two ways,
   such as a different integration branch or test command. Differences that exist
   because the readers differ (Claude or Codex paths, tools, product names) are
   intended: leave them.

`SKIP_CLAUDE_MD_SYNC=1` skips this check too.

### Step 1.8: .STATUS and Roadmap

Update `.STATUS` with current session data:

```bash
# Read current branch
current_branch=$(git branch --show-current 2>/dev/null)

# Read current version from source of truth. Anchor to the `version:`
# frontmatter field, not the first bare vX.Y.Z string — .STATUS
# accumulates historical "vX.Y.Z SHIPPED" session-recap prose below the
# frontmatter, which an unanchored grep could match instead (same bug
# class fixed in PR #308 for docs/index.md).
current_version=$(grep -m1 '^version:' .STATUS 2>/dev/null | grep -o '[0-9]\+\.[0-9]\+\.[0-9]\+' | head -1)

# Update last_session timestamp
today=$(date +%Y-%m-%d)
```

**Auto-updates:**

1. `last_session` → today's date
2. Branch status table → current branch and status
3. `🎯 Next Action` → derived from session context (prompted in Step 2)

**Note:** These are written in Step 3 (Option A), in the file's own format: many repos
keep dated sections and have no `last_session` field or status table. Do not add them.

**Check the version in `.STATUS` and the roadmap** (`ROADMAP.md` in the root, `docs/` or
`docs/specs/`):

```bash
# FINISH_DIR: absolute path of the adhd-workflow skill folder, i.e. the parent of the
# references/ folder this file was read from.
if [ -f "$FINISH_DIR/scripts/project_files_check.py" ]; then
    python3 "$FINISH_DIR/scripts/project_files_check.py" status roadmap
else
    echo "project_files_check.py not found: do these checks by hand."
fi
```

It reports a `version:` that differs from the manifest, a last release that a roadmap
listing releases does not mention, and open items that match a recent commit. Compare the
other open items with this session's work yourself. Then plan these roadmap updates:

1. **Items finished this session**: mark them the way the file marks others (`[x]`, ✅,
   or moved to its "Done" section). Only with evidence: a merged PR, a commit, a passing
   test. Partly done stays open.
2. **Released versions**: add the missing one in the file's own table or list.
3. **Reordering or moving items**: only if this session's work decided it, and ask first.

### Step 1.9: Doc Drift Detection

Check if files changed this session have documentation that may need updating:

```bash
# Get files changed this session (uncommitted + recent commits)
changed_files=$(git diff --name-only 2>/dev/null; git log --oneline --since="4 hours ago" --name-only --format="" 2>/dev/null)

# Cross-reference against documentation
for file in $changed_files; do
    basename=$(basename "$file" .md)
    # Check if a matching doc page exists
    if [ -d "docs/" ]; then
        doc_matches=$(find docs/ -name "*${basename}*" -o -name "*.md" -exec grep -l "$basename" {} \; 2>/dev/null)
        if [ -n "$doc_matches" ]; then
            echo "⚠  $file changed → docs may need update: $doc_matches"
        fi
    fi
done
```

**Output format (integrated into session summary):**

```
📖 DOC DRIFT CHECK:
  ⚠  commands/check.md changed → docs/commands/check.md may need update
  ⚠  scripts/version-sync.sh added → consider adding docs reference
  ✅ commands/finish.md → docs already up to date

  Run /folio:docs:sync to update? [Y/n]
```

**Behavior:**

- If drift detected: offer to run `/folio:docs:sync` before committing
- If no drift: show green checkmark, proceed normally
- Skippable with `SKIP_DOC_DRIFT=1` environment variable

### Step 1.10: CLAUDE.md Auto-Sync

Sync CLAUDE.md counts and version before committing. **Run this block in Step 3, Option A
(item 1), not here**, so that "Cancel" changes nothing. On `main` or `master` it does nothing:

**Opt-out:** Set `SKIP_CLAUDE_MD_SYNC=1` to skip this step.

```bash
# Guard: skip if SKIP_CLAUDE_MD_SYNC is set, and on main or master
branch=$(git branch --show-current 2>/dev/null)
if [ -n "$SKIP_CLAUDE_MD_SYNC" ] || printf '%s\n' "$branch" | grep -qixE 'main|master'; then
    :
elif [ -f utils/claude_md_sync.py ]; then
    # Run sync pipeline (fix mode — updates counts in-place)
    PYTHONPATH=. python3 utils/claude_md_sync.py --fix 2>/dev/null
fi
```

**What gets synced (mechanical only — never rewrite prose):**

1. **Command count** — matches `commands/` directory discovery
2. **Skill count** — matches `skills/` directory
3. **Agent count** — matches `agents/` directory
4. **Test count** — matches latest test run output
5. **Version** — matches `.STATUS` version if different

**Behavior:**

- Runs silently if all counts already match (zero output)
- If counts were updated: include CLAUDE.md in the session commit (Step 3.5), NOT as a separate commit
- Step 2's summary lists the counts Step 1.7 found under "SYNCED"

**Display in Step 2 summary (only if changes made):**

```
│ SYNCED:                                                     │
│    • CLAUDE.md: commands 106→107, tests 109→112             │
```

If nothing changed, omit the SYNCED section entirely.

### Step 1.10.5: Claude Settings Sync

Detect drift between global and project-level Claude settings, and flag rules files updated since the last session.

**Opt-out:** Set `SKIP_SETTINGS_SYNC=1` to skip this step.

**What to check:**

1. **Allowlist drift** — compare `~/.claude/settings.json` `permissions.allow[]` vs. project `.claude/settings.json` (if it exists). Count entries in global but missing from project.

2. **Rules staleness** — find `~/.claude/rules/*.md` files modified more recently than `.STATUS` (proxy for "since last session"). List which rules changed.

3. **Memory/`.remember/` staleness** — compare the auto-memory store
   (`~/.claude/projects/<slug>/memory/*.md`) and the project's `.remember/`
   directory (`today-*.md`/`recent.md`/`archive.md`) mtimes against a
   14-day threshold. Report count of stale files + the single oldest one;
   never auto-prune.

```python
# Example detection logic (Python for portability)
import json, os, pathlib, re, subprocess, time

global_settings = pathlib.Path.home() / '.claude/settings.json'
project_settings = pathlib.Path('.claude/settings.json')

if global_settings.exists():
    global_allow = set(json.loads(global_settings.read_text()).get('permissions', {}).get('allow', []))
    if project_settings.exists():
        project_allow = set(json.loads(project_settings.read_text()).get('permissions', {}).get('allow', []))
        missing_from_project = global_allow - project_allow  # drift count
    else:
        missing_from_project = set()  # no project settings — skip allowlist check

# Rules staleness check
rules_dir = pathlib.Path.home() / '.claude/rules'
status_mtime = pathlib.Path('.STATUS').stat().st_mtime if pathlib.Path('.STATUS').exists() else 0
updated_rules = [f.name for f in rules_dir.glob('*.md') if f.stat().st_mtime > status_mtime]

# Memory/.remember/ staleness check (14-day threshold)
STALE_DAYS = 14
now = time.time()
threshold = now - STALE_DAYS * 86400

# Claude Code names the folder after the main checkout, also in a worktree or subfolder.
# A folder that has a MEMORY.md wins, in the order Step 1.12's script uses.
config_dir = pathlib.Path(os.environ.get('CLAUDE_CONFIG_DIR') or pathlib.Path.home() / '.claude')
def memory_folder(place):
    return config_dir / 'projects' / re.sub(r'[^a-zA-Z0-9]', '-', place) / 'memory'

worktrees = subprocess.run(['git', 'worktree', 'list', '--porcelain'], capture_output=True, text=True).stdout
main_checkout = worktrees.partition('\n')[0].replace('worktree ', '', 1)
toplevel = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.rstrip('\n')
cwd = str(pathlib.Path.cwd())
# In a submodule the first entry is a folder inside .git, not a checkout
is_checkout = main_checkout and pathlib.Path(main_checkout, '.git').exists()
default_root = main_checkout if is_checkout else toplevel or cwd
memory_dir = next((memory_folder(p) for p in (main_checkout, toplevel, cwd)
                   if p and (memory_folder(p) / 'MEMORY.md').is_file()), memory_folder(default_root))
remember_dir = pathlib.Path('.remember')

candidates = []
if memory_dir.exists():
    candidates += list(memory_dir.glob('*.md'))
if remember_dir.exists():
    candidates += list(remember_dir.glob('today-*.md'))
    candidates += [p for p in (remember_dir / 'recent.md', remember_dir / 'archive.md') if p.exists()]

stale_files = [f for f in candidates if f.stat().st_mtime < threshold]
oldest = min(stale_files, key=lambda f: f.stat().st_mtime) if stale_files else None
```

**Output (only if drift, updated rules, or stale memory found):**

```
⚙️  SETTINGS CHECK:
  Allowlist: 3 entries in global not in project settings
  Rules updated since last session: response-style.md, no-unrequested-branch-switch.md
  → Ask Claude to sync CLAUDE.md (docs/claude-md skill) to pull in updated rules
  Memory: 2 files not updated in 12+ days (oldest: recent.md)
```

**Key behaviors:**

- Never log full settings.json content — log key counts only (entries may contain tokens)
- Skips gracefully if no project `.claude/settings.json` (not all projects have one)
- Memory/`.remember/` check skips gracefully if neither directory exists
- Report only — never auto-prune or auto-update stale memory/`.remember/` files
- If no drift, no updated rules, and no stale memory files: silent (zero output)
- Stores drift count for display in Step 2 summary

### Step 1.11: Memory Capture

Scan the session for learnings worth persisting to MEMORY.md:

**Opt-out:** Set `SKIP_MEMORY_UPDATE=1` to skip this step.

**What to scan for:**

1. **Errors with workarounds** — commands that failed then succeeded with a different approach
2. **Repeated friction** (2+ occurrences) — same mistake made twice in one session
3. **User-stated learnings** — phrases like "remember", "always", "never", "note to self"

**Deduplication check:**

```bash
# Read existing MEMORY.md Key Learnings section. Claude Code names the folder after
# the main checkout, also in a worktree or subfolder; outside git, after this folder.
main_checkout=$(git worktree list --porcelain 2>/dev/null | sed -n '1s/^worktree //p')
toplevel=$(git rev-parse --show-toplevel 2>/dev/null)
# In a submodule the first entry is a folder inside .git, not a checkout
memory_root=$main_checkout
[ -e "$main_checkout/.git" ] || memory_root=$toplevel
# A folder that has a MEMORY.md wins, in the order Step 1.12's script uses
for place in "$main_checkout" "$toplevel" "$(pwd -P)"; do
    slug=$(printf '%s\n' "$place" | sed 's|[^a-zA-Z0-9]|-|g')
    if [ -n "$slug" ] && [ -f "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/$slug/memory/MEMORY.md" ]; then
        memory_root=$place
        break
    fi
done
memory_file="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/$(printf '%s\n' "${memory_root:-$(pwd -P)}" | sed 's|[^a-zA-Z0-9]|-|g')/memory/MEMORY.md"
if [ -f "$memory_file" ]; then
    existing_headings=$(grep '^### ' "$memory_file" | tr '[:upper:]' '[:lower:]')
fi

# For each candidate learning:
# 1. Extract key terms (3-5 words)
# 2. Check if any existing heading shares >60% word overlap
# 3. If duplicate: skip with note "Similar learning already captured"
# 4. If new: format as candidate
```

**Candidate format:**

```
### [Title] ([date])
[2-3 sentence explanation of what was learned and why it matters]
```

**User confirmation:**

```
AskUserQuestion:
  question: "Save these learnings to MEMORY.md?"
  header: "Memory"
  multiSelect: true
  options:
    - label: "[Learning 1 title]"
      description: "[First sentence of explanation]"
    - label: "[Learning 2 title]"
      description: "[First sentence of explanation]"
    - label: "Skip all"
      description: "Don't save any learnings this session"
```

**After confirmation:**

- Append confirmed entries to `## Key Learnings` section in MEMORY.md
- If `## Key Learnings` section doesn't exist, create it
- Memory is **append-only**: never delete or modify existing entries programmatically

**Size guard:**

```bash
# Check Key Learnings section length
learnings_lines=$(sed -n '/^## Key Learnings/,/^## /p' "$memory_file" | wc -l)
if [ "$learnings_lines" -gt 200 ]; then
    echo "⚠️  Key Learnings exceeds 200 lines. Consider archiving older entries."
fi
```

**If no learnings detected:** Skip silently (zero output, zero overhead).

### Step 1.12: Memory Optimize

Audit and optionally rebuild the memory index for this project. Runs every time, also when Step 1.11 saved nothing, unless opted out.

**Opt-out:** Set `SKIP_MEMORY_OPTIMIZE=1` to skip this step.

**Run the audit** (read-only; silent when all is well or the project has no memory):

```bash
# FINISH_DIR: absolute path of the adhd-workflow skill folder, i.e. the parent of the
# references/ folder this file was read from.
if [ -f "$FINISH_DIR/scripts/project_files_check.py" ]; then
    python3 "$FINISH_DIR/scripts/project_files_check.py" memory
else
    echo "project_files_check.py not found: do these checks by hand."
fi
```

It uses the active profile's folder (`CLAUDE_CONFIG_DIR`, otherwise `~/.claude`), only
under this project's exact name (the main checkout's, also in a linked worktree or subfolder; the
current checkout's or folder's only if that has no memory), and prints the folder first when it finds something.
Use that path as `memory_dir` below.

**Audit checks:**

1. **Index audit** — Compare filenames in dir vs. link targets in MEMORY.md
   - Orphaned files (in dir, not referenced in index) → list them. Notes listed in an
     indexed `ARCHIVE*.md` were moved there on purpose and are not orphans
   - Ghost entries (referenced in index, file missing) → list them

2. **Frontmatter validation** — Every `.md` must have `name:`, `description:`, `metadata.type:` fields
   - Flag files missing any field; do NOT auto-fix

3. **Staleness check** — `metadata.type: project` entries older than 90 days
   - Compare file mtime to now; flag as "may be stale"

4. **Duplicate suspects** — Files whose `description:` values share > 80% word overlap (Jaccard)
   - List pairs for manual review; never auto-merge

**Output format:**

```
🧹 MEMORY AUDIT (N files, N index entries):
  Orphans: N  (files in dir, missing from index)
  Ghosts:  N  (index entries pointing to missing files)
  Stale:   N  (type=project, >90 days since last edit)
  Dupes:   N  suspected pairs

```

Do not ask here: fixes to the index are part of the one question in Step 3.

**If no issues found (0 orphans, 0 ghosts, 0 stale, 0 dupes):** Skip silently.

**Index rebuild (only after the yes in Step 3):**

- Write updated MEMORY.md to a temp file first; validate it has exactly the expected entry count; then atomic rename
- Sort entries by type: `feedback` → `user` → `project` → `reference`
- Keep headings, notes between entries and the link to an `ARCHIVE*.md`; never pull
  archived entries back into the index
- Remove ghost entries (missing files)
- Add orphan files to index: auto-generate one-line entry from frontmatter `description:` field
- Never auto-delete orphan files — only index them
- Never auto-fix frontmatter — flag files with missing fields for manual review

```python
# Safe atomic rebuild (never in-place sed)
import tempfile, os, shutil

tmp = memory_dir / 'MEMORY.md.tmp'
tmp.write_text(rebuilt_content)
# Validate entry count before committing
entry_count_after = ('\n' + rebuilt_content).count('\n- [')
if entry_count_after != expected_entries:
    tmp.unlink()
    raise RuntimeError(f"Entry count sanity check failed: {entry_count_after} vs expected {expected_entries}")
shutil.move(str(tmp), str(memory_dir / 'MEMORY.md'))
```

**Feeds into Step 2 summary:** orphan/ghost counts appear as "🧹 MEMORY AUDIT" line.

### Step 1.13: Insights Capture

Analyze the session for friction signals and write a facet JSON file:

**Opt-out:** Set `SKIP_INSIGHTS=1` to skip this step.

**Friction signals to detect:**

1. **Wrong branch/directory** — git operations on unexpected branch
2. **Undo-then-redo** — commands that were reverted and retried differently
3. **Test-then-fix cycles** — test failures followed by code edits (3+ cycles = friction)
4. **Tool limitations** — commands that errored due to environment constraints
5. **Misunderstood requests** — user corrections like "no, I meant..." or "that's wrong"

**Facet JSON schema:**

```json
{
  "session_id": "<uuid>",
  "timestamp": "<ISO-8601>",
  "project": "<repo-name>",
  "branch": "<current-branch>",
  "duration_minutes": "<estimated-from-git-timestamps>",
  "goal_category": "<feature|bugfix|docs|refactor|release|other>",
  "outcome": "<completed|partial|blocked|abandoned>",
  "friction_events": [
    {
      "type": "<wrong_approach|buggy_code|tool_limitation|misunderstood_request>",
      "description": "<1-sentence summary>",
      "resolution": "<how it was resolved>"
    }
  ],
  "learnings_captured": "<count-from-step-1.11>",
  "commits": "<count>",
  "files_changed": "<count>"
}
```

**Write facet file:**

```bash
# Ensure directory exists
mkdir -p ~/.claude/usage-data/facets/

# Write facet JSON
cat > ~/.claude/usage-data/facets/session-$(date +%Y%m%d-%H%M%S).json << 'FACET'
{...facet data...}
FACET
```

**Cleanup (run after write):**

```bash
# Delete facets older than 90 days
find ~/.claude/usage-data/facets/ -name "session-*.json" -mtime +90 -delete 2>/dev/null
```

**Friction summary (only if 3+ friction events):**

```
│ ⚠️  FRICTION: 4 events detected this session                  │
│    • wrong_approach (2): pushed to wrong branch, wrong file   │
│    • buggy_code (2): lint failures, missing import            │
│    → Run /craft:workflow:insights for full analysis            │
```

**If fewer than 3 friction events:** Silent (no output in summary). Facet is still written for aggregate analysis.

### Step 1.14: Worktree Status Summary

Detect if the session is in a git worktree and gather worktree context:

```bash
# Detect worktree vs main working tree
main_worktree=$(git worktree list --porcelain 2>/dev/null | head -1 | sed 's/worktree //')
current_toplevel=$(git rev-parse --show-toplevel 2>/dev/null)
current_branch=$(git branch --show-current 2>/dev/null)

in_worktree=false
if [ -n "$main_worktree" ] && [ "$main_worktree" != "$current_toplevel" ]; then
    in_worktree=true
fi
```

**If in worktree:**

```bash
# Show branch and distance from dev
ahead=$(git rev-list --count dev..HEAD 2>/dev/null || echo "?")
behind=$(git rev-list --count HEAD..dev 2>/dev/null || echo "?")

# List other active worktrees
git worktree list 2>/dev/null
```

**If in worktree and ORCHESTRATE-*.md exists:**

```bash
# Check how many increments are marked done
orchestrate_file=$(ls ORCHESTRATE-*.md 2>/dev/null | head -1)
if [ -n "$orchestrate_file" ]; then
    total_tasks=$(grep -c '^\- \[ \]' "$orchestrate_file" 2>/dev/null || echo 0)
    # If total_tasks == 0 (all checked off), suggest PR creation
fi
```

- If all ORCHESTRATE increments are complete (`- [ ]` count is 0): suggest `gh pr create --base dev`
- If some remain: show progress (e.g., "8/15 increments complete")

**If not in worktree but worktrees exist:**

```bash
# List worktrees with staleness (last commit date)
git worktree list --porcelain 2>/dev/null | grep "^worktree " | while read _ path; do
    last_commit=$(git -C "$path" log -1 --format="%cr" 2>/dev/null || echo "unknown")
    branch=$(git -C "$path" branch --show-current 2>/dev/null || echo "detached")
    echo "$path ($branch) — last commit: $last_commit"
done
```

**If not a git repo or no worktrees:** Skip silently (graceful degradation).

**Opt-out:** Set `SKIP_WORKTREE_STATUS=1` to skip this step.

### Step 2: Interactive Session Summary

Present findings and ask user to confirm/edit:

```
┌─────────────────────────────────────────────────────────────┐
│ 📝 SESSION SUMMARY                                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ What I detected you worked on:                             │
│                                                             │
│ ✅ COMPLETED:                                               │
│    • [Inferred from commits/changes]                        │
│    • [Item 2 if applicable]                                 │
│                                                             │
│ 🔄 IN PROGRESS:                                             │
│    • [Uncommitted changes detected]                         │
│                                                             │
│ 📦 STASHES: [if any, omit if none]                          │
│    • 2 stashes on this machine only (git stash list)        │
│                                                             │
│ ⚠️  DOCUMENTATION WARNINGS: [if any detected]               │
│    • 🔴 CLAUDE.md outdated (3 features since last update)   │
│    • 🔴 7 orphaned docs not in mkdocs.yml                  │
│    • 🟡 README/docs divergence (version mismatch)           │
│                                                             │
│ SYNCED: [if CLAUDE.md counts changed — omit if no changes]  │
│    • CLAUDE.md: commands 106→107, tests 109→112             │
│                                                             │
│ 🩺 PROJECT FILES: [one line per file — omit if all current] │
│    • CLAUDE.md: 1 fix (version), 1 to ask (dead link)       │
│    • AGENTS.md: 1 to ask (test command differs)             │
│    • docs/ROADMAP.md: 1 item finished, v1.4.0 to add        │
│                                                             │
│ ⚙️  SETTINGS: [if drift found — omit if none]               │
│    • 3 allowlist entries in global missing from project     │
│    • 2 rules files modified since last session              │
│    → Ask Claude to sync CLAUDE.md (docs/claude-md skill) to pull in updates      │
│                                                             │
│ 🧠 MEMORY: [if learnings captured — omit if none]            │
│    • Saved 2 learnings to MEMORY.md                          │
│                                                               │
│ 🧹 MEMORY AUDIT: [if issues found — omit if clean]           │
│    • 3 orphans, 1 ghost, 2 stale, 0 duplicate suspects      │
│    → Fixes are part of the one question after this summary  │
│                                                               │
│ ⚠️  FRICTION: [if 3+ events — omit if fewer]                  │
│    • wrong_approach (2), buggy_code (1), tool_limitation (1) │
│    → Run /craft:workflow:insights for full analysis           │
│                                                               │
│ 🌳 WORKTREE: [if in worktree — omit if not]                 │
│    • Branch: feature/my-feature (+12 ahead, -0 behind dev) │
│    • ORCHESTRATE: 8/15 increments complete                  │
│    • Other worktrees: [list if any]                         │
│    → Ready for PR? (shown if all increments done)           │
│                                                             │
│ 📋 SPECS: [if implementing specs found]                     │
│    • SPEC-auth-system-2025-12-30.md (status: implementing)  │
│      → Archive as complete?                                 │
│                                                             │
│ 📁 FILES CHANGED:                                           │
│    • [file1.py] - [brief description of change]            │
│    • [file2.md] - [brief description]                      │
│                                                             │
│ ⏱️  Session duration: [estimate from git timestamps]        │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│ Does this look right?                                       │
│                                                             │
│ A) Yes - Full auto: .STATUS + commit + push + sync         │
│ B) Let me edit what was completed                          │
│ C) Skip .STATUS update (just suggest commit)               │
│ D) Cancel (don't save anything)                            │
└─────────────────────────────────────────────────────────────┘
```

### Step 3: Handle User Choice

#### Option A: Full Update (Default)

0. **Archive completed specs** (if any found with status: implementing)

   If specs were being implemented this session:

   ```
   AskUserQuestion:
     question: "Archive spec as complete?"
     header: "Spec"
     multiSelect: false
     options:
       - label: "Yes - Implementation complete"
         description: "Move to docs/specs/_archive/, status → done"
       - label: "No - Still in progress"
         description: "Keep as implementing"
       - label: "No - Needs more work"
         description: "Revert to approved, note what's missing"
   ```

   If "Yes":
   - Move spec to `docs/specs/_archive/`
   - Update status to `done`
   - Add completion timestamp
   - Link to commit/PR if available

1. **Update the project files** (unless on `main` or `master`; see
   [Rules for project files](#rules-for-project-files))

   Apply the mechanical fixes, in craft with the block of Step 1.10. If anything needs a yes, ask once, naming each change
   with its file and line:

   ```
   AskUserQuestion:
     question: "Make these changes to the project files?"
     header: "Files"
     multiSelect: true
     options: one per change, or one per file when there are more than four;
              the description quotes the old and the new text
   ```

   Then update the roadmap as planned in Step 1.8. With no answer (headless), leave
   these changes out and list them.

2. **Update .STATUS file** (if exists)

   ```
   Move current "🎯 Next Action" → "✅ Just Completed"
   Add session accomplishments to "✅ Just Completed"
   Update "🔄 Current Work" with in-progress items and what is still open
   Prompt for new "🎯 Next Action" (what's next?)
   Update timestamp
   ```

   A `.STATUS` without these headings keeps its own format: record what was done, what
   is next and what is open the way its latest entries do.

3. **Generate commit message**

   ```
   Suggest commit based on changes:

   "feat: [main accomplishment]

   - [change 1]
   - [change 2]
   - [change 3]

   Session: [X minutes/hours]
   Next: [from updated .STATUS]"
   ```

4. **Present next steps**

   ```
   ┌─────────────────────────────────────────────────────────────┐
   │ ✅ SESSION CAPTURED                                         │
   ├─────────────────────────────────────────────────────────────┤
   │ Updated: .STATUS                                            │
   │ Next action: [what you said is next]                       │
   │                                                             │
   │ 💡 SUGGESTED COMMIT:                                        │
   │    Message: [generated commit message]                     │
   │                                                             │
   │    Run this:                                                │
   │    git add [files] && git commit -m "[message]"            │
   │                                                             │
   │ 📋 NEXT SESSION:                                            │
   │    Start with: /craft:restore                             │
   │    To restore this context                                 │
   └─────────────────────────────────────────────────────────────┘
   ```

#### Step 3.5: Auto-Git

After Option A completes (summary confirmed, .STATUS updated), automatically commit and push:

**Safety constraints (MANDATORY):**

- Never force-push (`git push` only, never `--force`)
- Skip entirely if on `main` or `master` in any letter case (protected), or if no branch is checked out
- Only add and commit specific changed files (never `git add -A` or `git add .`); other files the
  user staged earlier stay staged
- Only push current branch (never push to other branches)
- Never push when the commit failed
- Push only when the new commit is the only one going out, or when the branch is new on origin. Otherwise show
  the block's message and list, and do not push it yourself: ask the user, and push only on a clear yes
- Never rebase, merge or pull. Skip while a merge, cherry-pick, revert or `git am` is not finished

**Opt-out:** Set `SKIP_GIT_SYNC=1` to skip this step entirely.

Run the block as one piece: every git write is in the last `else`, so a skip really skips.
In the file list, write each name from the top folder of the repo, in single quotes. Give both the old
and the new name of a renamed file, and the name of a deleted one. List `.STATUS` and the project files
only if this session changed them (from Step 1 detection); memory lives outside the repo and is never staged.

```bash
(
set -- <list-of-changed-files>
current_branch=$(git branch --show-current 2>/dev/null)
if [ -n "$SKIP_GIT_SYNC" ]; then
    echo "Skipping auto-git (SKIP_GIT_SYNC set)"
elif [ -z "$current_branch" ]; then
    echo "Skipping auto-git (no branch checked out)"
elif printf '%s\n' "$current_branch" | grep -qixE 'main|master'; then
    echo "Skipping auto-git (on $current_branch, protected)"
elif [ $# -eq 0 ]; then
    echo "Skipping auto-git (no files to commit)"
elif git rev-parse --verify --quiet MERGE_HEAD >/dev/null ||
    git rev-parse --verify --quiet CHERRY_PICK_HEAD >/dev/null ||
    git rev-parse --verify --quiet REVERT_HEAD >/dev/null ||
    [ -d "$(git rev-parse --git-path rebase-apply)" ] ||
    [ -n "$(git diff --name-only --diff-filter=U)" ]; then
    echo "Skipping auto-git (a merge or similar step is not finished: finish or abort it first)"
elif ! cd "$(git rev-parse --show-toplevel)"; then
    echo "Skipping auto-git (cannot open the top folder of the repo)"
else
    remote_ref="refs/remotes/origin/${current_branch}"
    staged=yes
    # Check every file before the first one is staged, so that a stop here changes nothing.
    for f in "$@"; do
        if [ -e "$f" ] && [ ! -d "$f" ] &&
            [ -n "$(git diff --cached --name-only --diff-filter=D --no-renames -- ":(literal)$f")" ]; then
            echo "⚠️  $f is removed from git but still on disk: commit that change yourself."
            staged=no
        fi
    done
    for f in "$@"; do
        [ "$staged" = yes ] || break
        # The loop reads the first list; behind it, this builds the same names as literal paths.
        shift
        set -- "$@" ":(literal)$f"
        # A deleted file cannot be added; the commit below records the deletion by its name.
        if [ -e "$f" ] || [ -L "$f" ]; then
            git add -- ":(literal)$f" || staged=no
        fi
    done
    # The quoted SESSION_MSG keeps the shell from running anything in the message.
    if [ "$staged" = no ]; then
        echo "⚠️  Could not stage every file. Nothing was committed or pushed."
    elif ! git commit -F - -- "$@" <<'SESSION_MSG'
<generated-session-summary>
SESSION_MSG
    then
        echo "⚠️  No commit was made (the reason is above). Nothing was pushed."
    else
        # Ask the place that the push goes to; it can differ from the one that a fetch reads.
        push_url=$(git remote get-url --push origin)
        # 0: origin has the branch. 2: it does not. Anything else: origin did not answer.
        git ls-remote --exit-code "$push_url" "refs/heads/${current_branch}" >/dev/null
        on_origin=$?
        # By name, because a plain fetch skips this branch in a single-branch clone.
        if [ "$on_origin" -eq 0 ] &&
            ! git fetch "$push_url" "+refs/heads/${current_branch}:${remote_ref}"; then
            on_origin=1
        fi
        if [ "$on_origin" -ne 0 ] && [ "$on_origin" -ne 2 ]; then
            echo "⚠️  Could not reach origin. The commit is saved locally, not pushed."
        elif [ "$on_origin" -eq 2 ] && {
            git show-ref --verify --quiet "$remote_ref" ||
                [ "$(git config "branch.${current_branch}.merge")" = "refs/heads/${current_branch}" ]
        }; then
            echo "⚠️  ${current_branch} is no longer on origin, or was never pushed there."
            echo "   The commit is saved locally, not pushed."
        # Push only when the new commit is all that goes out. Any other commit may be one that
        # somebody removed from origin on purpose, and git keeps no reliable record of that.
        elif [ "$on_origin" -eq 0 ] &&
            [ "$(git rev-parse --verify --quiet "HEAD^")" != "$(git rev-parse "$remote_ref")" ]; then
            echo "⚠️  The commit is saved locally, not pushed: your branch and origin's differ by more than it."
            echo "   git log --oneline --left-right HEAD...origin/${current_branch}   (< yours, > origin's)"
            git --no-pager log --oneline --left-right -n 20 "HEAD...${remote_ref}"
        # Full names on both sides: a branch called +topic would otherwise be a forced push of topic.
        elif ! git push --no-follow-tags --recurse-submodules=check -u origin \
            "refs/heads/${current_branch}:refs/heads/${current_branch}"; then
            echo "⚠️  Push failed (the reason is above). The commit is saved locally, not pushed."
        fi
    fi
fi
)
# Whatever happened, continue with the next step
```

**Update Option A label:**

```
A) Yes - Full auto: .STATUS + commit + push + sync
```

**Output in SESSION CAPTURED:**

```
┌─────────────────────────────────────────────────────────────┐
│ ✅ SESSION CAPTURED                                         │
├─────────────────────────────────────────────────────────────┤
│ Updated: .STATUS                                            │
│ Committed: feat: [session summary] (abc1234)               │
│ Pushed: origin/feature/my-feature                          │
│ Next action: [what you said is next]                       │
└─────────────────────────────────────────────────────────────┘
```

If the push failed or was held back, show committed hash but note push status:

```
│ Committed: feat: [session summary] (abc1234)               │
│ Push: ⚠️  Not pushed (changes saved locally)                │
```

#### Option B: Edit Accomplishments

Ask user to describe what they completed:

```
Tell me what you accomplished this session:
(I'll update .STATUS and generate commit message)

You can list multiple items:
• Item 1
• Item 2
```

Then proceed with update as in Option A.

#### Option C: Skip .STATUS, Just Commit

Only generate commit message suggestion, don't update .STATUS or the other project files.

#### Option D: Cancel

Exit without changes.

---

## Special Cases

### No .STATUS file exists

```
📝 No .STATUS file found.

I can still help you commit your work!

Generated commit message:
[based on git changes]

💡 Want better session tracking?
   Create a .STATUS file: new.stat
   Or copy: ~/projects/.templates/.STATUS-template-enhanced
```

Then suggest commit only.

### No git changes detected

```
⚠️  No uncommitted changes or recent commits detected.

Did you:
• Forget to save files?
• Already commit everything?
• Just browse code without changes?

What did you accomplish? (I'll still update .STATUS)
```

### .STATUS file but no git repo

```
✅ Updated .STATUS with your session progress

📝 Note: No git repository detected
   Consider initializing: git init
```

---

## ADHD-Optimized Behaviors

### 1. **Fast Default Path**

- Pressing Enter accepts auto-detected summary
- Generates everything automatically
- No decision paralysis

### 2. **Prevent "I'll Remember"**

- Always captures, even if user thinks they'll remember
- Makes it harder to skip than to do
- 30-second max interaction time

### 3. **Momentum Preservation**

- Asks "what's next?" while context is fresh
- Updates .STATUS immediately
- Makes it easy to resume later

### 4. **Forgiveness Mode**

```
If user says "I don't remember what I did":

No problem! Let me check git...

[Show detected changes]

These changes suggest you worked on:
• [Inference 1]
• [Inference 2]

Sound right? (Y/n)
```

---

## Integration with Other Commands

**Typical Session:**

```
START:  /craft:restore      # "Where was I?"
        [work happens]
END:    /workflow:done       # "Save context"
        git commit           # Save code
        /git:sync           # Push to remote
```

**Quick Capture Pattern:**

```
DURING: [idea pops up]
        /workflow:brain-dump # Quick save
        [continue work]
END:    /workflow:done       # Captures brain-dumps too
```

**Emergency Exit:**

```
Must stop NOW:
  /workflow:done
  → A (accept auto-summary)
  → [30 seconds total]
```

---

## Output Formats

### For .STATUS Update

Add to "✅ Just Completed" section:

```
✅ Just Completed:
- [Session date/time]: [Accomplishment 1]
- [Accomplishment 2]
- [Accomplishment 3]
```

Update "🔄 Current Work":

```
🔄 Current Work:
- [In-progress item from uncommitted changes]
```

Update "🎯 Next Action":

```
🎯 Next Action:
A) [User's stated next task] ⚡ (recommended)
B) [Alternative if provided]
```

### For Commit Message

```
[type]: [brief description]

Changes:
- [file1]: [what changed]
- [file2]: [what changed]

Session: [duration]
Status: [link to .STATUS if exists]
Next: [next action from .STATUS]
```

---

## Error Handling

### User interrupts mid-command

```
⚠️  Looks like you stopped partway through.

What I captured before interruption:
[show partial data]

Options:
A) Continue where we left off
B) Start over
C) Cancel (lose progress)
```

### .STATUS file is malformed

```
⚠️  .STATUS file exists but format unclear.

I'll backup current .STATUS and help you fix it.

Backed up to: .STATUS.backup.[timestamp]

Create new .STATUS? (Y/n)
```

### Git operations fail

```
⚠️  Git command failed

Still updating .STATUS (that worked fine)

Git error: [error message]
Fix: [suggestion based on error]
```

---

## Examples

### Example 1: Successful Session Capture

**Input:** User runs `/workflow:done` after 2 hours of work

**Detected:**

- 3 git commits
- 2 uncommitted files
- Modified test file
- Updated documentation

**Interaction:**

```
📝 SESSION SUMMARY

✅ COMPLETED:
   • Implemented user authentication (commit: abc123)
   • Added password validation (commit: def456)
   • Fixed login button styling (commit: ghi789)

🔄 IN PROGRESS:
   • Writing tests for auth module (uncommitted)

📁 FILES CHANGED:
   • auth.py - Added login/logout functions
   • test_auth.py - Started test coverage
   • README.md - Updated installation section

⏱️  Session: ~2 hours

Does this look right?
A) Yes ←  [ENTER]
B) Let me edit
C) Skip .STATUS
D) Cancel

> [User presses Enter]

✅ SESSION CAPTURED

Updated: .STATUS
Next action: Complete auth module tests

💡 SUGGESTED COMMIT:

git add .STATUS auth.py && git commit -m "feat: implement user authentication

- Add login/logout functions (auth.py)
- Add password validation with bcrypt
- Fix login button styling
- Start test coverage for auth module

Session: 2 hours
Next: Complete test coverage"

📋 NEXT SESSION: Start with /craft:restore
```

### Example 2: Quick Exit (Forgot to Save)

**Input:** User runs `/workflow:done`, no changes detected

**Interaction:**

```
⚠️  No git changes detected

Did you:
• Forget to save files? ←
• Already commit everything?
• Just browse code without changes?

What did you accomplish? (or type 'nothing')

> I added the login function but forgot to save

Got it! Please save your files, then run /workflow:done again.

💡 Quick tip: Enable auto-save in your editor to prevent this
```

### Example 3: User Edits Summary

**Input:** User chooses option B (edit)

**Interaction:**

```
Tell me what you accomplished:

> Fixed the bug with email validation
> Added dark mode toggle
> Updated dependencies

✅ Captured!

Generated commit:
"fix: email validation and dark mode

- Fix email validation regex bug
- Add dark mode toggle to settings
- Update dependencies to latest versions

Session: [detected from git]"

Update .STATUS? (Y/n)
> y

✅ All set! Run /craft:restore next time to restore context.
```

---

## Related Commands

- **`/craft:restore`** - Start session (restore context)
- **`/workflow:next`** - Decide what to do next
- **`/git:commit`** - Actually run the suggested commit
- **`/git:sync`** - Push changes to remote

---

## Shell Integration

Works with your shell aliases:

```bash
# DT's shell workflow
work <project>     # Start session → auto-runs /craft:restore
finish [message]   # End session → runs /workflow:done + commits
```

The `finish` alias can delegate to this procedure for the capture part.

---

## Success Criteria

✅ **Fast** - 30 seconds max for default path
✅ **Smart** - Auto-detects accomplishments from git
✅ **Forgiving** - Works even if user forgot what they did
✅ **Preserving** - Updates .STATUS for next session
✅ **Actionable** - Generates ready-to-use commit message

**ADHD Win:** Never lose context at session boundaries again!
