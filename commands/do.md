---
description: Universal command that intelligently routes to appropriate craft commands
arguments:
  - name: task
    description: Natural language description of what you want to do
    required: true
  - name: dry-run
    description: Preview routing plan without executing commands
    required: false
    default: false
    alias: -n
  - name: orch
    description: Enable orchestration mode
    required: false
    default: false
  - name: orch-mode
    description: "Orchestration mode (default|debug|optimize|release) — canonical definitions in skills/modes/SKILL.md"
    required: false
    default: null
  - name: refine
    description: "Runs the prompt-refiner by default (deliberation-entry command — see prompt-refiner SKILL.md Default Policy); pass --no-refine to skip"
    required: false
    default: true
  - name: no-refine
    description: Skip the prompt-refiner (opt out of the default refinement step)
    required: false
    default: false
  - name: brief
    description: After execution, append 3-line action block (Next step / Watch out for / Connects to)
    required: false
    default: false
  - name: plan
    description: "Pure sugar: forwards to /craft:plan <task> instead of routing (alias, not a mode — see SPEC-planning-refactor-2026-06-22.md §4 rule 4)"
    required: false
    default: false
---

# /craft:do - Universal Command

Intelligently analyze your task and execute the right craft commands.

## Usage

```bash
/craft:do <task description>
/craft:do <task description> --dry-run    # Preview routing plan
/craft:do <task description> -n           # Preview routing plan
```

## --refine / --no-refine (prompt pre-processing)

Runs the prompt-refiner **by default** to pre-process your input. Pass `--no-refine` to skip.
Under `--yes`, the refiner auto-accepts **Execute now** (no confirm prompt).

Do NOT act on the raw argument. First invoke the
`prompt-refiner` skill with the argument and project context. Follow that
skill's canonical flow (before/after box → fenced refined-prompt block →
4-way confirm: Execute now / Copy for elsewhere / Edit first / Skip; `--yes`
or auto mode auto-accepts Execute now). **If the user picks "Copy for
elsewhere," stop here — do not start `/craft:do`'s own routing analysis.**
Otherwise proceed using the prompt the skill returns. On no-argument
interactive commands, refine AFTER the topic is captured.

## Dry-Run Mode

Preview which commands will be executed without actually running them:

```
┌───────────────────────────────────────────────────────────────┐
│ 🔍 DRY RUN: Smart Routing Analysis                            │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│ ✓ Task Analysis:                                              │
│   - Input: "add user authentication"                          │
│   - Category: Feature Development                             │
│   - Complexity: 4/10 (Medium)                                 │
│   - Spec check: No matching spec found                        │
│                                                               │
│ ✓ Complexity Breakdown:                                       │
│   - Multi-step task: +2 (design → implement → test)          │
│   - Requires planning: +2 (auth architecture needed)          │
│   Total score: 4 → Command sequencing (medium complexity)     │
│                                                               │
│ ✓ Routing Decision: Feature category command sequence         │
│   - Reason: Medium complexity (4/10), feature development     │
│   - Commands: /craft:arch:plan → /craft:code:test-gen →       │
│     dev/git skill (create branch)                              │
│   - Estimated: ~15 minutes                                    │
│                                                               │
│ ✓ Alternative Routes:                                         │
│   1. Simpler command routing (if complexity < 4)               │
│      → /craft:arch:plan → /craft:code:test-gen               │
│   2. Orchestration (if complexity > 7)                        │
│      → /craft:orch "add user authentication"          │
│                                                               │
│ ⚠ Notes:                                                      │
│   • Consider creating spec first: /craft:brainstorm  │
│                                                               │
│ 📊 Summary: Command sequence for feature category (~15 min)   │
│                                                               │
├───────────────────────────────────────────────────────────────┤
│ Run without --dry-run to execute                              │
└───────────────────────────────────────────────────────────────┘
```

### Simple Task Dry-Run (Complexity < 4)

```
┌───────────────────────────────────────────────────────────────┐
│ 🔍 DRY RUN: Smart Routing Analysis                            │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│ ✓ Task Analysis:                                              │
│   - Input: "lint the code"                                    │
│   - Category: Code Quality                                    │
│   - Complexity: 0/10 (Simple)                                 │
│                                                               │
│ ✓ Complexity Breakdown:                                       │
│   - Single-step task: 0 (no multi-step)                      │
│   - No planning needed: 0                                     │
│   Total score: 0 → Command routing                            │
│                                                               │
│ ✓ Routing Plan (1 command):                                   │
│   1. /craft:code:lint default                                 │
│      Purpose: Check code style and quality                    │
│      Estimated: ~3 seconds                                    │
│                                                               │
│ 📊 Summary: 1 command, ~3 seconds                             │
│                                                               │
├───────────────────────────────────────────────────────────────┤
│ Run without --dry-run to execute                              │
└───────────────────────────────────────────────────────────────┘
```

**Note**: Dry-run shows routing decision based on complexity score. Medium-complexity tasks
(4-7) route via category-based command sequencing (same fallback as simple tasks, just a
longer command chain); complex tasks (8-10) delegate to the `orchestrator-v2` agent.

## Branch-Aware Routing (NEW in v2.16.0, UPDATED in v2.31.0)

Before routing, check branch protection status. **Skip this step entirely if `skip_branch_protection=true`** (worktree on feature/* detected in Step 0.5). When on `dev` or `main` and the task involves code changes:

### On `dev` (block-new-code)

If task involves creating new files or writing code:

```json
{
  "questions": [{
    "question": "You're on dev (protected). How should I handle this code task?",
    "header": "Branch",
    "multiSelect": false,
    "options": [
      {
        "label": "Create worktree (Recommended)",
        "description": "Auto-create feature branch and worktree from task description."
      },
      {
        "label": "Write spec only",
        "description": "Create a spec file on dev (allowed) without code changes."
      },
      {
        "label": "Analyze only",
        "description": "Read and analyze code without making edits."
      }
    ]
  }]
}
```

### On `main` (block-all)

```
Cannot route code tasks on main. All changes go through PRs.

Switch to dev: git checkout dev
Then retry: /craft:do <task>
```

### On `feature/*` (including worktrees)

Route directly without branch intervention — no restrictions. If in a worktree with an `ORCHESTRATE-*.md` file, include the orchestration context in routing decisions (e.g., route to the relevant increment).

## --plan (Sugar Forwarding to /craft:plan)

`--plan` is pure sugar, not a routing mode: `/craft:do --plan <task>` forwards the task
verbatim to `/craft:plan <task>` and stops — no complexity scoring, no branch-aware
routing, no agent delegation. This exists only so a `/do`-first habit still reaches the
deliberate-planning entry point without remembering the separate `/craft:plan` command
name. It is one-directional: `/craft:plan` never invokes `/craft:do` in return (avoids
routing cycles — see `SPEC-planning-refactor-2026-06-22.md` §4 rule 4).

```bash
/craft:do --plan "redesign the auth flow"
# Forwards to: /craft:plan "redesign the auth flow"
```

## How It Works

1. **Check Branch** - Verify branch protection status (NEW in v2.16.0)
2. **Check Spec** - Look for existing spec matching task (NEW in v1.1.0)
3. **Analyze** - Parse task description for intent and category
4. **Score Complexity** - Calculate 0-10 score based on 5 factors (NEW in v1.23.0)
5. **Route Decision** - Choose execution strategy:
   - **Score 0-3**: Route to craft commands (category-based sequence)
   - **Score 4-7**: Route to craft commands (same category-based sequence, longer chain)
   - **Score 8-10**: Delegate to orchestrator-v2 (NEW)
   - **Skill match**: Direct skill invocation for guard-audit, insights-apply
6. **Execute** - Run commands, or invoke orchestrator-v2 with forked context for Score 8-10
7. **Synthesize** - Gather results and report to user
8. **Report** - Summarize what was done

## Medium-Complexity Routing (Score 4-7)

Score 4-7 tasks route through the **same category-based command-sequencing fallback**
used by Score 0-3 tasks (see Step 6 in Implementation below) — just a longer command
chain for the detected category. There is no separate agent-delegation step for this tier.

### Step 1: Complexity Analysis

```
User: /craft:do "add OAuth login to the app"

Claude analyzes:
- Multi-step task: +2 (design → implement → test)
- Requires planning: +2 (auth architecture)
- Total score: 4/10 (Medium)
→ Decision: Route via feature-category command sequence
```

### Step 2: Category-Based Command Sequence

```
Keywords: "add", "OAuth", "login"
Category: Feature Development
Score: 4/10
→ Commands: /craft:arch:plan → /craft:code:test-gen → dev/git skill (create branch)
```

### Step 3: Result Synthesis

```
Claude receives command results and presents:
✓ Architecture designed (OAuth 2.0 + PKCE)
✓ Test stubs generated (12 test cases)
✓ Branch created (feature/oauth-login)

Ready to implement? (y/n)
```

## Routing Rules

### Execution Strategy by Score

| Condition                     | Action                              | Reason                            |
| ------------------------------ | ------------------------------------ | ---------------------------------- |
| Score < 4                      | Route to commands                    | Simple, fast execution             |
| Score 4-7                      | Route to commands (longer sequence)  | Medium complexity, same fallback   |
| Score 8-10                     | Delegate to orchestrator-v2 agent    | Complex, multi-agent coordination  |
| User says "no orchestration"   | Force command routing                | Explicit user preference           |

### Orchestrator-v2 Forked Context Benefits (Score 8-10 only)

- **Isolation**: Orchestrator failures don't corrupt main conversation
- **Parallelization**: Multiple sub-agents can run simultaneously
- **Resource Control**: Own context budget
- **Clean Results**: Only final synthesis appears in main conversation

### Fallback Strategy (Score 8-10)

If orchestrator-v2 delegation fails or is denied:

```
1. Attempt orchestrator-v2 delegation
   ↓ (if permission denied or delegation fails)
2. Fall back to command routing
   ↓
3. Execute traditional command sequence
   ↓
4. Report with note: "Completed without orchestrator delegation"
```

## Examples

### Feature Development

```bash
/craft:do add user authentication

# Routes to:
# 1. /craft:arch:plan - Design the feature
# 2. /craft:code:test-gen - Generate tests
# 3. dev/git skill - Create feature branch (folded from /craft:git:branch, 2026-07 v4)
```

### Bug Fixing

```bash
/craft:do fix the login redirect issue

# Routes to:
# 1. /craft:code:debug - Analyze the issue
# 2. /craft:test - Run related tests
# 3. dev/git skill - Commit fix (ask naturally)
```

### Code Quality

```bash
/craft:do improve code quality

# Routes to:
# 1. /craft:code:lint - Check style
# 2. /craft:test --coverage - Check coverage
# 3. /craft:code:refactor - Suggest improvements
```

### Documentation

```bash
/craft:do update documentation

# Routes to:
# 1. /craft:docs:changelog - Update changelog
# (docs building/linting/tutorials moved to /folio:docs:*)
```

### Guard Audit

```bash
/craft:do audit guard config
/craft:do guard friction
/craft:do tune guard

# Routes to:
# 1. guard-audit skill - Analyze guard config, find false positives (ask naturally, not a slash command)
```

### Insights

```bash
/craft:do show session insights
/craft:do generate insights report

# Routes to:
# 1. brainstorm-insights skill - Generate insights report from session data (ask naturally, not a slash command)

/craft:do apply insights to rules
/craft:do update rules from insights

# Routes to:
# 1. insights-apply skill - Apply insights suggestions to CLAUDE.md (ask naturally, not a slash command)
```

### Autonomous Release

```bash
/craft:do auto release
/craft:do release without prompts

# Routes to:
# 1. /release --autonomous - Fully automated release pipeline
```

### Session Context

```bash
/craft:do show session context
/craft:do check context

# Routes to:
# 1. /craft:check --context - Output session context header
```

### Worktree Validation

```bash
/craft:do validate worktree

# Routes to:
# 1. dev/git skill - Verify CWD matches expected worktree
```

### Release Preparation

```bash
/craft:do prepare for release

# Routes to:
# 1. /craft:code:deps-audit - Security scan
# 2. /craft:test release - Full tests
# 3. /craft:code:lint release - Full lint
# 4. /craft:docs:changelog - Update changelog
# 5. /craft:code:release - Release workflow
```

## Examples with --orch Flag (NEW in v2.5.0)

### Quick Orchestration

```bash
/craft:do "add user authentication" --orch=optimize

# ORCHESTRATOR v2.1 — OPTIMIZE MODE
Spawning orchestrator...
   Task: add user authentication
   Mode: optimize

Executing: /craft:orch 'add user authentication' optimize
```

### Mode Selection Prompt

```bash
/craft:do "add payment" --orch

 Orchestration Mode Selection
==================================================

Available modes:
  default   - Quick tasks (2 agents max, 70% compression)
  debug     - Sequential troubleshooting (1 agent, 90% compression)
  optimize  - Fast parallel work (4 agents, 60% compression)
  release   - Pre-release audit (4 agents, 85% compression)

[AskUserQuestion prompt appears]
```

### Preview Orchestration

```bash
/craft:do "refactor auth" --orch=release --dry-run

+---------------------------------------------------------------------+
| DRY RUN: Orchestration Preview                                      |
+---------------------------------------------------------------------+
| Task: refactor auth |
| Mode: release       |
| Max Agents: 4       |
| Compression: 85%    |
+---------------------------------------------------------------------+
| This would spawn the orchestrator with the above settings. |
| Remove --dry-run to execute.                               |
+---------------------------------------------------------------------+
```

### Orchestrate Complex Task

```bash
/craft:do "redesign database layer with migrations and tests" --orch=release

# Complex task automatically suggests orchestration
# Score: 8 → orchestrator-v2 with release mode for thorough validation
```

## Task Categories

Keywords are canonically defined in
[`task-analyzer/SKILL.md`](../skills/orchestration/task-analyzer/SKILL.md)'s Intent
Recognition table (D5, 2026-07-04 — single source, no longer duplicated here). Commands
Used is `/craft:do`-specific routing, kept here since it's this command's own execution
mapping, not a general intent classification:

| Category         | Commands Used                            |
| ---------------- | ----------------------------------------- |
| **Feature**      | arch:plan, code:test-gen, dev/git skill  |
| **Bug**          | code:debug, test, test debug             |
| **Quality**      | code:lint, test --coverage, code:refactor|
| **Docs**         | docs:changelog (build/lint/tutorial moved to `folio`) |
| **Test**         | test, test --coverage, test debug        |
| **Release**      | deps-audit, lint, test, code:release     |
| **Architecture** | arch:analyze, arch:plan, arch:diagram    |

## Complexity Analysis (NEW in v1.23.0)

Before routing, `/craft:do` analyzes task complexity to determine execution strategy:

### Complexity Scoring

| Score | Task Type   | Routing Decision                | Example                |
| ----- | ----------- | -------------------------------- | ---------------------- |
| 0-3   | **Simple**  | Route to commands               | "lint the code"        |
| 4-7   | **Medium**  | Route to commands (longer chain)| "add OAuth login"      |
| 8-10  | **Complex** | orchestrator-v2 delegation      | "prepare v2.0 release" |

### Scoring Factors

Each factor adds +2 to complexity score:

- **Multi-step task** - Requires 3+ distinct operations
  - Example: "add auth" → design + implement + test
- **Cross-category task** - Spans multiple categories
  - Example: "refactor and document API" → architecture + docs
- **Requires planning** - Needs design/architecture phase
  - Example: "redesign authentication system"
- **Requires research** - Needs investigation/exploration
  - Example: "investigate performance bottleneck"
- **Multi-file changes** - Affects 5+ files
  - Example: "refactor database layer"

### Routing Decision Flow

```
Task Input
    ↓
Complexity Score (0-10)
    ↓
├─ Score 0-3: Simple → Route to commands (category-based sequence)
├─ Score 4-7: Medium → Route to commands (same category-based sequence,
│                       longer chain — no agent delegation for this tier)
└─ Score 8-10: Complex → Delegate to orchestrator-v2
```

### Complex-Task Delegation (Score 8-10 only)

Only Score 8-10 delegates to an agent — Score 4-7 stays on command routing:

| Agent             | Triggers | Max Complexity | Use Case                 |
| ----------------- | -------- | --------------- | ------------------------ |
| `orchestrator-v2` | (any)    | 10              | Multi-step orchestration |

### Example Complexity Scores

| Task                   | Factors                                | Score | Decision                              |
| ---------------------- | --------------------------------------- | ----- | -------------------------------------- |
| "lint the code"        | None                                    | 0     | → /craft:code:lint                     |
| "fix login bug"        | Multi-step                              | 2     | → /craft:code:debug                    |
| "add OAuth login"      | Multi-step, Planning                    | 4     | → arch:plan → test-gen → dev/git skill |
| "refactor DB layer"    | Multi-step, Planning, Multi-file        | 6     | → arch:analyze → arch:plan → refactor  |
| "prepare v2.0 release" | Multi-step, Cross-category, Planning, Multi-file | 8     | → orchestrator-v2 agent                |

## Output Format

```
╭─ /craft:do "add user authentication" ───────────────╮
│ Task Type: Feature Development                      │
│ Commands: 4                                         │
├─────────────────────────────────────────────────────┤
│ Step 1: /craft:arch:plan                           │
│   ✓ Architecture designed                          │
│                                                     │
│ Step 2: /craft:code:test-gen                       │
│   ✓ 12 test cases generated                        │
│                                                     │
│ Step 3: dev/git skill (branch creation)             │
│   ✓ Branch 'feature/user-auth' created             │
│                                                     │
│ Step 4: Ready to implement                         │
│   Next: Start coding in feature/user-auth          │
├─────────────────────────────────────────────────────┤
│ ✓ Task setup complete                              │
╰─────────────────────────────────────────────────────╯
💡 /craft:brief --plan to plan next steps.
```

## Integration

Works with all craft commands and skills:

- Routes to appropriate category commands
- Uses skills for specialized analysis
- Chains commands for complex workflows

## Spec Integration (NEW in v1.1.0)

Before routing, `/craft:do` checks for existing specs that match the task.

### Spec Check Flow

```bash
# Check for specs in project
find docs/specs -name "SPEC-*.md" 2>/dev/null | while read spec; do
    # Extract topic from filename
    topic=$(basename "$spec" | sed 's/SPEC-//;s/-[0-9].*\.md//')

    # Check if task matches topic
    if [[ "$task" == *"$topic"* ]]; then
        # Found matching spec
        show_spec_prompt "$spec"
    fi
done
```

### Spec Found Prompt

```
AskUserQuestion:
  question: "Found spec for this task. How should we proceed?"
  header: "Spec"
  multiSelect: false
  options:
    - label: "Review spec, then implement"
      description: "Show spec summary first"
    - label: "Implement with spec context"
      description: "Use spec as implementation guide"
    - label: "Skip spec"
      description: "Proceed without spec reference"
    - label: "Create new spec first"
      description: "Current spec may be outdated"
```

### Example: Spec-Aware Execution

```
User: /craft:do implement user authentication

Claude: Found spec: SPEC-auth-system-2025-12-30.md (status: approved)

        [AskUserQuestion: Review/Implement/Skip/New?]

User: Selects "Implement with spec context"

Claude: Loading spec context...
        - User Stories: 1 primary, 2 secondary
        - Acceptance Criteria: 3 items
        - Technical Requirements: OAuth2, JWT tokens
        - Dependencies: auth0 SDK

        Proceeding with implementation...
        Step 1: /craft:arch:plan (using spec requirements)
        Step 2: /craft:code:test-gen (from acceptance criteria)
        ...
```

### No Spec Found

If no matching spec exists and task is a feature:

```
Note: No spec found for "user authentication"
      Consider: /craft:brainstorm save "user authentication" (renamed from /workflow:brainstorm, v4)
      Proceeding with standard routing...
```

---

## Implementation (NEW in v1.23.0, UPDATED in v2.5.0)

When `/craft:do` is invoked, follow these steps:

### Step 0: Check for --orch Flag (NEW in v2.5.0)

```python
from utils.orch_flag_handler import handle_orch_flag, show_orchestration_preview, spawn_orchestrator

task = args.task
orch_flag = args.orch
mode_flag = args.orch_mode
dry_run = args.dry_run

if orch_flag:
    should_orchestrate, mode = handle_orch_flag(task, orch_flag, mode_flag)

    if dry_run:
        show_orchestration_preview(task, mode)
        return

    spawn_orchestrator(task, mode)
    return

# Otherwise, continue with complexity-based routing...
```

### Step 0.5: Worktree Detection (NEW in v2.31.0)

Before analyzing the task, detect if we're inside a git worktree:

```bash
# Check if CWD is inside a worktree (not the main working tree)
main_worktree=$(git worktree list --porcelain 2>/dev/null | head -1 | sed 's/worktree //')
current_toplevel=$(git rev-parse --show-toplevel 2>/dev/null)
current_branch=$(git branch --show-current 2>/dev/null)

in_worktree=false
if [ -n "$main_worktree" ] && [ "$main_worktree" != "$current_toplevel" ]; then
    in_worktree=true
fi
```

**If in worktree on `feature/*` branch:**

1. Set `skip_branch_protection=true` — do NOT show the "You're on dev" or "create worktree" prompts in Step 2
2. Check for `ORCHESTRATE-*.md` in CWD:

   ```bash
   orchestrate_file=$(ls ORCHESTRATE-*.md 2>/dev/null | head -1)
   ```

   If found, load it as additional routing context — the orchestrate file contains the implementation plan and can inform which increment or phase the task relates to.
3. Do NOT suggest "Create worktree" as a routing option (already in one)

**If not in worktree:** Proceed normally (existing behavior unchanged).

### Step 1.0: Memory Lookup (NEW in v2.31.0)

Check MEMORY.md for relevant learnings before routing:

```python
# Extract key terms from task description
task_terms = extract_keywords(task)  # 3-5 key terms

# Locate project memory file
import os
cwd_slug = os.getcwd().replace("/", "-")  # Claude uses hyphens: -Users-dt-projects-...
memory_file = os.path.expanduser(f"~/.claude/projects/{cwd_slug}/memory/MEMORY.md")

if os.path.exists(memory_file):
    with open(memory_file) as f:
        memory_content = f.read()

    # Search Key Learnings section for matching headings (case-insensitive)
    import re
    headings = re.findall(r'^### (.+)$', memory_content, re.MULTILINE)
    for heading in headings:
        heading_lower = heading.lower()
        if any(term in heading_lower for term in task_terms):
            # Extract the 1-2 sentences following the heading
            pattern = rf'### {re.escape(heading)}\n(.+?)(?=\n### |\n## |\Z)'
            match = re.search(pattern, memory_content, re.DOTALL)
            if match:
                first_sentence = match.group(1).strip().split('\n')[0]
                # Display: "Memory note: {heading} — {first_sentence}"
                # Adjust routing hints if the learning suggests a specific approach
```

**Behavior:**

- If match found: show `"Memory note: [title] — [first sentence]"` before routing
- If no match: zero overhead, proceed normally (no output)
- Read-only: never modifies MEMORY.md
- Surfaced as a note, not a forced override

### Step 1.5: Insights Check (NEW in v2.31.0)

Check recent session facets for friction patterns relevant to this task:

```python
import json, glob, os, sys

facets_dir = os.path.expanduser("~/.claude/usage-data/facets/")
project_name = os.path.basename(os.getcwd())

# Read last 5 facet files (most recent first)
facet_files = sorted(glob.glob(f"{facets_dir}/session-*.json"), reverse=True)[:5]

relevant_friction = []
for fpath in facet_files:
    try:
        with open(fpath, encoding="utf-8") as f:
            facet = json.load(f)
    except (json.JSONDecodeError, KeyError, TypeError,
            FileNotFoundError, UnicodeDecodeError, OSError) as exc:
        # Defensive parsing contract — see
        # skills/workflow/brainstorm-insights/references/insights.md.
        print(
            f"warning: skipping malformed facet {fpath}: "
            f"{type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        continue

    # Filter for current project
    if facet.get("project") != project_name:
        continue

    # Check if friction events match task type
    task_category = determine_category(task)  # from Step 1
    for event in facet.get("friction_events", []):
        if event.get("type") in ["wrong_approach", "buggy_code"]:
            relevant_friction.append(event)

if relevant_friction:
    # Show: "Recent friction: {description} — consider: {resolution}"
    # Add guardrail to routing: e.g., "Previous session had lint failures
    # with this type of change. Run /craft:code:lint before committing."
    pass
```

**Behavior:**

- If relevant friction found: show note and add guardrail hint to routing context
- If no relevant friction: zero overhead, proceed normally (no output)
- If no facets directory exists: skip silently (graceful degradation)
- Read-only: never modifies facet data
- Both steps are **advisory only** — surface as notes, not forced overrides

### Step 1: Analyze Task and Calculate Complexity

```
1. Parse task description for keywords and intent (category keywords: see
   task-analyzer/SKILL.md's Intent Recognition table — do not restate them here)
2. Calculate complexity score (0-10):

   score = 0
   if multi-step task (3+ operations):           score += 2
   if cross-category (spans multiple domains):   score += 2
   if requires planning (design/architecture):   score += 2
   if requires research (investigation):          score += 2
   if multi-file changes (5+ files):             score += 2

3. Determine category (Feature / Bug / Quality / Docs / Test / Release / Architecture
   — canonical keywords in task-analyzer/SKILL.md, this command's routing-tier decision
   below is /craft:do-specific and distinct from task-analyzer's own Complexity
   Assessment table, which drives MODE selection, not routing tier — don't conflate them)
```

### Step 2: Select Execution Strategy

```
if score < 8:
    # Simple (0-3) or medium (4-7) task - same category-based command
    # sequence either way; medium complexity just means a longer chain
    # (see Step 3 below). No agent delegation for this tier.
    route_to_commands(task, category)

else:  # score >= 8
    # Complex task - delegate to orchestrator
    delegate_to_agent("orchestrator-v2", task)
```

### Step 2.5: Pipeline Suggestion (NEW in v2.31.0)

Before delegating to an agent, check if the task warrants the full brainstorm→spec→worktree pipeline:

```python
# Pipeline suggestion triggers
if score >= 6 and category == "feature":
    # Check for existing spec
    import glob
    task_keywords = extract_keywords(task)  # e.g., ["auth", "login"]
    matching_specs = []
    for spec in glob.glob("docs/specs/SPEC-*.md"):
        topic = os.path.basename(spec).replace("SPEC-", "").split("-20")[0]
        if any(kw in topic.lower() for kw in task_keywords):
            matching_specs.append(spec)

    if not matching_specs:
        # No spec exists — suggest full pipeline
        # Display:
        #   "Substantial feature detected (complexity: {score}/10)."
        #   "Recommended: /craft:brainstorm → spec → worktree"
        #
        # AskUserQuestion:
        #   "This looks like a substantial feature. Start with brainstorm pipeline?"
        #   Options:
        #     - "Yes — brainstorm first" → redirect to /craft:brainstorm f s "{task}"
        #     - "No — proceed directly" → continue to Step 3
        pass

    elif matching_specs:
        # Spec exists — suggest worktree with ORCHESTRATE
        # Display:
        #   "Found SPEC-{topic}.md. Create worktree with ORCHESTRATE plan?"
        #
        # AskUserQuestion:
        #   Options:
        #     - "Yes — create worktree + ORCHESTRATE" → /craft:plan {spec}
        #     - "No — proceed with spec context" → load spec, continue to Step 3
        pass
```

**Key rules:**

- Pipeline suggestion is **advisory only** — user can always decline
- If user declines: proceed normally with command routing (Step 3)
- Only trigger for `category == "feature"` with `score >= 6`
- Never auto-redirect without user confirmation

### Step 2.6: Spec Auto-Load for Routing Context (NEW in v2.31.0)

Before routing (Step 3 commands, or Step 4 orchestrator delegation for Score ≥ 8), check
`docs/specs/` for a matching spec:

```python
# Auto-load spec context for routing
spec_context = ""
if matching_specs:  # From Step 2.5
    spec_path = matching_specs[0]
    spec_context = open(spec_path).read()
    # Include as context: "Spec context: {spec_context}"

# Also check for ORCHESTRATE file (from Step 0.5 worktree detection)
orchestrate_context = ""
if orchestrate_file:
    orchestrate_context = open(orchestrate_file).read()
    # Include as context: "ORCHESTRATE context: {orchestrate_context}"
```

**Behavior:** Spec and ORCHESTRATE context are passed along as additional input — they
don't change routing, only enrich the executed commands' (or orchestrator's) context.

### Step 3: Category-Based Command Routing (Score < 8)

Both simple (0-3) and medium (4-7) tasks route through the same category-based command
sequence — the only difference is how many commands run. There is no agent-selection or
keyword-rescan step here; `category` was already determined in Step 1.

```python
def route_to_commands(task, category):
    if category == "feature":
        execute(["/craft:arch:plan", "/craft:code:test-gen"])
        # Branch creation now asks the dev/git skill directly (folded from
        # /craft:git:branch, 2026-07 v4 consolidation) rather than executing a command.
    elif category == "bug":
        execute(["/craft:code:debug", "/craft:test"])
    elif category == "quality":
        execute(["/craft:code:lint", "/craft:test --coverage"])
    elif category == "docs":
        execute(["/craft:docs:changelog"])
    elif category == "test":
        execute(["/craft:test", "/craft:test --coverage"])
    elif category == "release":
        execute(["/craft:code:deps-audit", "/craft:test release", "/craft:code:lint release"])
    elif category == "architecture":
        execute(["/craft:arch:analyze", "/craft:arch:plan", "/craft:arch:diagram"])
    # ... etc — full mapping in Task Categories above
```

### Step 4: Orchestrator Delegation (Score ≥ 8)

Use the `Task` tool to delegate to `orchestrator-v2` — the one real agent this command
delegates to:

```
Task(
    subagent_type="orchestrator-v2",
    description="Orchestrate complex multi-step task",
    prompt=f"""
    Task: {user_task}
    Complexity: {score}/10 ({complexity_level})

    Please:
    1. Design the architecture
    2. Create implementation plan
    3. Generate test stubs
    4. Identify dependencies

    Provide a structured response with:
    - Architecture overview
    - Implementation phases
    - Test coverage plan
    - Dependencies and tools needed
    """,
    model="sonnet"  # Use appropriate model for complexity
)
```

### Step 5: Result Synthesis

```
1. Receive results (command output, or orchestrator results from forked context)
2. Present results to user in structured format:

   ✓ Architecture designed
   ✓ Implementation plan created
   ✓ Test stubs generated
   ✓ Dependencies identified

3. Ask user if they want to proceed with implementation
4. If yes, execute next steps
5. If no, save plan for later
```

### Step 5.5: Brief Appendix (--brief flag)

If `--brief` was passed, after result synthesis append the 3-line action block directly below the result summary. Follow the output constraints in `commands/brief.md` Step 3. Do NOT trigger the `--plan` phase — block only.

Output format when `--brief` is active:

```
[normal do result summary]

Next step:     [executable action]
Watch out for: [condition → mitigation]
Connects to:   [exact artifact or —]
```

### Step 6: Fallback if Orchestrator Delegation Fails (Score ≥ 8)

If `orchestrator-v2` delegation is not available or fails, fall back to the same
category-based command sequence Step 3 already uses for Score < 8:

```
1. Log: "Orchestrator delegation unavailable, using command routing"
2. route_to_commands(task, category)  # same function as Step 3
3. Execute commands sequentially
4. Report results
```

### Implementation Notes

- **Forked Context**: Orchestrator-v2 delegation (Score ≥ 8) uses `context: fork` for isolation
- **Error Handling**: If orchestrator delegation fails, fall back to command routing (Step 6)
- **User Preference**: If user says "no orchestration", skip delegation and route to commands
- **Dry-Run Mode**: Show routing/delegation plan without executing

---

## Tips

- Be specific for better routing
- Use domain keywords (auth, api, ui, db)
- Add mode hint if needed: "thoroughly test the api"
- Create specs for complex features: `/craft:brainstorm save "feature"` (or `s` for short; renamed from `/workflow:brainstorm`, v4)
- For detailed specs: `/craft:brainstorm d f s "feature"` (deep + feat + save)
- Review specs before implementation: ask "review the spec for [topic]" (adhd-workflow skill)
