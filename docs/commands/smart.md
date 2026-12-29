# Smart Commands

Universal AI-powered commands for intelligent task routing. These commands use complexity scoring (0-10 scale) to automatically route tasks to the most appropriate handler.

## /craft:do

**Purpose:** Universal command that routes tasks to the best workflow automatically using AI-powered complexity analysis.

**Usage:**

```bash
/craft:do "add user authentication"
/craft:do "optimize database queries"
/craft:do "create API documentation"
```

**How it works:**

The AI analyzes your request and:

1. **Scores complexity** (0-10 scale using 5 factors)
2. **Routes intelligently:**
   - **Simple (0-3):** Craft commands
   - **Medium (4-7):** A longer sequence of craft commands, no agent
   - **Complex (8-10):** The `orchestrator-v2` agent
3. **Executes** the workflow
4. **Reports** results with next steps

### Complexity Scoring

Each factor that applies adds 2 points, for a total of 0-10:

| Factor | Applies when | Example |
|--------|--------------|---------|
| **Multi-step task** | 3 or more distinct operations | "add auth" (design, implement, test) |
| **Cross-category task** | Spans several categories | "refactor and document API" |
| **Requires planning** | Needs a design phase | "redesign authentication system" |
| **Requires research** | Needs investigation | "investigate performance bottleneck" |
| **Multi-file changes** | Affects 5 or more files | "refactor database layer" |

Add `--dry-run` to see the score and the route without running anything.

### Real-World Examples

**Example 1: Simple Task (Score: 0)**

```bash
/craft:do "lint the code"

# Factors: none
# Routing: command
# Runs: /craft:code:lint
```

**Example 2: Medium Task (Score: 4)**

```bash
/craft:do "add OAuth login"

# Factors: multi-step (+2), requires planning (+2)
# Routing: command sequence, no agent
# Runs: /craft:arch:plan, /craft:code:test-gen, dev/git skill (create branch)
```

**Example 3: Complex Task (Score: 8)**

```bash
/craft:do "prepare v2.0 release"

# Score 8: multi-step, cross-category, and multi-file work, among others
# Routing: orchestrator-v2 agent
```

### When to Use /craft:do vs Direct Commands

**Use /craft:do when:**

- ✅ You're unsure which command to use
- ✅ Task spans multiple categories
- ✅ You want automatic complexity assessment
- ✅ Task might need orchestration

**Use direct commands when:**

- ✅ You know exactly what to run
- ✅ Single, well-defined action
- ✅ Maximum speed (no routing overhead)

**Example Decision Tree:**

```bash
# ❌ Don't use /craft:do for simple, known actions:
/craft:do "run tests"              # Overkill
/craft:test                        # Better

# ✅ Use /craft:do for multi-step or unclear tasks:
/craft:do "prepare code review"    # Good - complex workflow
/craft:do "fix CI failures"        # Good - diagnostic needed
```

## /craft:orch

**Purpose:** Orchestrator with interactive mode selection, wave checkpoints, and subagent monitoring.

**Features:**

- Interactive mode selection (default/debug/optimize/release)
- Plan preview before execution
- Wave checkpoints for review
- Confirmation prompts at each stage

**Usage:**

```bash
# Interactive (prompts for mode)
/craft:orch "implement auth"

# Explicit mode
/craft:orch "implement auth" optimize

# Control commands
/craft:orch status          # Agent dashboard
/craft:orch timeline        # Execution timeline
/craft:orch continue        # Resume session
/craft:orch abort           # Stop all agents
```

### Mode Selection (v2.9.0)

When you run `/craft:orch` without a mode, it asks:

```text
? Which orchestration mode should I use?
  › Default (Recommended) — 2 agents max, balanced speed and oversight
    Debug — 1 agent, sequential, verbose output
    Optimize — 4 agents, aggressive parallelization
    Release — 4 agents, full audit trail
```

### Mode Comparison

| Mode | Max Agents | Checkpoints | Best For |
|------|------------|-------------|----------|
| **default** | 2 | After each wave | Quick tasks |
| **debug** | 1 (sequential) | After every step | Troubleshooting |
| **optimize** | 4 | After each wave | Fast parallel work |
| **release** | 4 | After every step | Pre-release audit |

In every mode the work runs in waves. Tasks that do not depend on each other run together, and the next wave starts after you confirm.

### Example Workflows

**Example 1: Parallel Work**

```bash
/craft:orch "add tests for all endpoints" optimize
```

**Example 2: Step-by-Step Troubleshooting**

```bash
/craft:orch "debug login" debug
```

**Example 3: Preview First**

```bash
/craft:orch "add OAuth2 authentication" --dry-run
```

### Wave Checkpoints (v2.9.0)

After each wave completes, you see the results and choose what to do:

```text
## WAVE 1 COMPLETE

| Agent  | Task            | Status  | Output                   |
|--------|-----------------|---------|--------------------------|
| arch-1 | Design auth     | ✅ Done | OAuth 2.0 + PKCE         |
| code-1 | Backend routes  | ✅ Done | 4 endpoints created      |

? Wave 1 complete. Continue to Wave 2?
  › Yes - Continue (Recommended)
    Review results first
    Modify next wave
    Stop here
```

## /craft:check

**Purpose:** Pre-flight checks before commits, PRs, or releases with interactive step preview.

**Features:**

- "Show Steps First" pattern - see the plan before running
- `--dry-run` flag - preview without executing
- Mode selection (`default` or `thorough`)
- `--for` context - `commit`, `pr`, `release`, or `deploy`
- ✨ Interactive confirmation

**Usage:**

```bash
# Most common (shows plan, asks to proceed)
/craft:check

# Preview mode (show plan without running)
/craft:check --dry-run

# Mode selection
/craft:check                    # Quick (<30s)
/craft:check thorough           # Comprehensive (<180s)

# Say what you are preparing for
/craft:check --for commit
/craft:check --for pr
/craft:check --for release
```

### "Show Steps First" Pattern (v2.9.0)

When you run `/craft:check`, you see the plan before execution:

```text
Pre-flight Check Plan:
  Project: <project-name> (<project-type>)
  Mode: <mode>
  Branch: <current-branch>
  Guard: <protection-status>
  Context: <for-value or "general">

  Checks to run:
  1. <check-name> (<tool>)
  2. <check-name> (<tool>)
  ...
```

You can then run all checks, skip lint, skip external links, or show the commands only.

### Common Scenarios

**Scenario 1: Before Committing**

```bash
/craft:check --for commit

# If all pass:
git add <files>
git commit -m "feat: add new feature"
```

**Scenario 2: Before Creating PR**

```bash
/craft:check --for pr

# If all pass:
gh pr create --base dev
```

**Scenario 3: Before Release**

```bash
/craft:check --for release

# Additional manual checks:
# - Changelog updated?
# - Version bumped?
# - Migration guide needed?
# - Breaking changes documented?
```

### Mode and Context

| Mode | Budget | Behavior |
|------|--------|----------|
| **default** | <30s | Fast path, stops at the first failure |
| **thorough** | <180s | Full lint, types, security, and docs sweep |

`--for` picks the set of checks. See the [check quick reference](../reference/REFCARD-CHECK.md) for what each context adds.

## /craft:smart-help

**Purpose:** Context-aware help and suggestions for your project.

**Usage:**

```bash
/craft:smart-help                     # General suggestions
/craft:smart-help testing             # Deep dive into testing
/craft:smart-help documentation       # Docs-specific help
/craft:smart-help check               # Command-specific help
```

**Features:**

- Analyzes your project structure
- Suggests relevant commands
- Provides context-specific guidance
- Links to documentation
- Shows examples for your project type

**Example Output:**

```bash
/craft:smart-help

# Context detected: Python project with pytest

Suggested Commands:
  /craft:test                  # Run your pytest suite
  /craft:code:lint             # Check with ruff + black
  /craft:check                 # Pre-commit validation

Common Workflows:
  1. Before commit:
     /craft:check

  2. Add new feature:
     /craft:do "add user authentication"

  3. Prepare PR:
     /craft:check --for pr

Learn More:
  - Cookbook: /docs/cookbook/
  - Tutorials: /docs/tutorials/
  - Commands: /craft:hub
```

---

## Smart Command Comparison

| Command | Purpose | When to Use | Complexity Handled |
|---------|---------|-------------|-------------------|
| `/craft:do` | Universal router | Unsure which command to use | All (0-10) |
| `/craft:orch` | Multi-agent coordination | Complex multi-step tasks | High (8-10) |
| `/craft:check` | Validation | Before commit/PR/release | N/A (validation) |
| `/craft:smart-help` | Guidance | Need suggestions | N/A (informational) |

### Decision Flow

```mermaid
flowchart TD
    A[I need to...] --> B{Know which command?}
    B -->|No| C["/craft:smart-help"]
    B -->|Yes| D{Single action?}
    D -->|Yes| E[Use specific command]
    D -->|No| F{Complexity?}
    F -->|Unknown| G["/craft:do"]
    F -->|High 8-10| H["/craft:orch"]
    F -->|Medium 4-7| G
    F -->|Low 0-3| E

    C --> I{Still unsure?}
    I -->|Yes| G
    I -->|No| E

    E --> J[Before commit?]
    J -->|Yes| K["/craft:check"]
    J -->|No| L[Done]

    style G fill:#4CAF50
    style H fill:#2196F3
    style K fill:#FF9800
```

### Best Practices

**DO:**

- ✅ Use `/craft:do` for multi-faceted tasks
- ✅ Use `/craft:check` before every commit
- ✅ Use `/craft:orch` for complex workflows
- ✅ Use `/craft:smart-help` when learning the system

**DON'T:**

- ❌ Use `/craft:do` for simple, known commands
- ❌ Skip `/craft:check` before committing
- ❌ Use `/craft:orch` for single-step tasks
- ❌ Guess - use `/craft:smart-help` instead

---

## Related Documentation

**Guides:**

- [Interactive Commands Guide](../guide/interactive-commands.md) - "Show Steps First" pattern
- [Check Command Mastery](../guide/check-command-mastery.md) - Complete check guide
- [Complexity Scoring Algorithm](../guide/complexity-scoring-algorithm.md) - How routing works

**Tutorials:**

- [Interactive Orchestration](../tutorials/interactive-orchestration.md) - Mode selection guide
- [Smart Routing Tutorial](../tutorials/smart-routing-tutorial.md) - Using /craft:do effectively

**Reference:**

- [Interactive Commands Reference](../reference/REFCARD-INTERACTIVE-COMMANDS.md) - Quick reference
- [Check Command Reference](../reference/REFCARD-CHECK.md) - Comprehensive check docs

**Cookbook:**

- [Check Code Quality Before Commit](../cookbook/common/check-code-quality-before-commit.md) - 2-min recipe
- [Use Interactive Orchestration](../cookbook/common/use-interactive-orchestration.md) - 5-7 min recipe

---

**Last Updated:** 2026-01-29 (v2.9.0)
**Features:** Smart routing, interactive modes, wave checkpoints, "Show Steps First" pattern
