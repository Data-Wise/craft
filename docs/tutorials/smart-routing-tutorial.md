---
title: "Tutorial: Smart Routing with /craft:do"
description: "Learn how AI-powered task routing and complexity scoring work"
category: "tutorial"
level: "intermediate"
time_estimate: "15 minutes"
version: "2.9.0"
related:
  - ../commands/do.md
  - ../commands/smart.md
  - ../guide/complexity-scoring-algorithm.md
  - ../guide/claude-code-2.1-integration.md
---

# Tutorial: Smart Routing with /craft:do

**Level:** Intermediate
**Time:** 15 minutes
**Prerequisites:** Basic familiarity with Craft commands
**Version:** 2.9.0+

## What You'll Learn

By the end of this tutorial, you'll understand:

1. How `/craft:do` analyzes and routes tasks
2. The five-factor complexity scoring system (0-10 scale)
3. Routing zones: simple → commands, medium → longer command sequence, complex → orchestrator
4. When to use `/craft:do` vs direct commands
5. Real-world examples with full scoring breakdowns

## Overview

`/craft:do` is your **universal task router**. Instead of figuring out which command to use, just describe what you want to do. The AI:

1. **Analyzes** your task
2. **Scores** complexity (0-10)
3. **Routes** to the best handler
4. **Executes** the workflow
5. **Reports** results

**Think of it as:**

- 🎯 Smart GPS that picks the best route
- 🧠 AI assistant that knows which expert to call
- 🔀 Traffic controller for your development workflow

## How It Works: The Routing Pipeline

```mermaid
flowchart LR
    A[Task Description] --> B[Analyze]
    B --> C[Score 0-10]
    C --> D{Complexity?}
    D -->|0-3 Simple| E[Commands]
    D -->|4-7 Medium| F[Longer Command Sequence]
    D -->|8-10 Complex| G[orchestrator-v2 Agent]
    E --> H[Results]
    F --> H
    G --> H

    style D fill:#4CAF50
    style E fill:#2196F3
    style F fill:#FF9800
    style G fill:#F44336
```

## The Complexity Scoring System

Tasks are checked against **5 factors**. Each factor is yes or no, and each yes adds 2 points:

| Factor | Adds 2 points when the task... | Example |
|--------|--------------------------------|---------|
| Multi-step | Requires 3 or more distinct operations | "add auth" → design, implement, test |
| Cross-category | Spans multiple categories | "refactor and document API" → architecture and docs |
| Requires planning | Needs a design or architecture phase | "redesign authentication system" |
| Requires research | Needs investigation or exploration | "investigate performance bottleneck" |
| Multi-file changes | Affects 5 or more files | "refactor database layer" |

### Scoring Formula

**Total Score:** 2 × (number of factors that apply) = **0-10 scale**

## Routing Zones

Based on the complexity score, tasks are routed to different handlers:

### Zone 1: Simple Tasks (Score 0-3)

**Handler:** Commands for the detected category
**Examples:**

- Lint markdown files → `/folio:docs:lint` (moved to folio)
- Run tests → `/craft:test`
- Check code → `/craft:check`

**Why this zone:**

- Clear, single-step actions
- Known command exists
- Fast execution
- No coordination needed

### Zone 2: Medium Tasks (Score 4-7)

**Handler:** Category-based command sequence — the same routing mechanism as
Zone 1, chaining several of the category's commands rather than dispatching
to an agent.

**Examples:**

- Add JWT authentication → `/craft:arch:plan`, `/craft:code:test-gen`, the dev/git skill
- Create tutorial → `/folio:docs:tutorial` (docs building/tutorials moved to `/folio:docs:*`)
- Generate test suite → `/craft:code:test-gen`, `/craft:test`

**Why this zone:**

- Needs multiple coordinated steps
- Multiple steps but focused area
- A chained command sequence can handle it
- Moderate complexity

### Zone 3: Complex Tasks (Score 8-10)

**Handler:** The `orchestrator-v2` agent
**Orchestrator features:**

- Parallel agent execution
- Wave checkpoints
- Mode selection (default/debug/optimize/release)
- Progress monitoring

**Examples:**

- Prepare v2.0 release → `orchestrator-v2`

**Why this zone:**

- Multiple domains involved
- Dependencies between subtasks
- Needs coordination
- High complexity

## Real-World Examples

### Example 1: Simple Task (Score: 0)

**Task:** `"lint markdown files"`

**Scoring:**

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | No, one operation | 0 |
| Cross-category | No | 0 |
| Requires planning | No | 0 |
| Requires research | No | 0 |
| Multi-file changes | No, linting reads files without changing them | 0 |
| **Total** | | **0/10** |

**Routing:** Zone 1 - Simple
**Handler:** Direct command
**Executes:** `/folio:docs:lint`

---

### Example 2: Medium Task (Score: 4)

**Task:** `"add JWT authentication with refresh tokens"`

**Scoring:**

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | Yes: design, implement, test | 2 |
| Cross-category | No | 0 |
| Requires planning | Yes: auth architecture | 2 |
| Requires research | No, a well-documented pattern | 0 |
| Multi-file changes | No, fewer than 5 files | 0 |
| **Total** | | **4/10** |

**Routing:** Zone 2 - Medium
**Handler:** Category-based command sequence
**Runs:** `/craft:arch:plan`, `/craft:code:test-gen`, the dev/git skill (no agent dispatch)
**What the sequence does:**

1. Designs the JWT implementation
2. Generates tests
3. Creates a feature branch

You then implement the feature on that branch.

---

### Example 3: Complex Task (Score: 8)

**Task:** `"prepare v2.0 release with tests, docs, changelog, and PR"`

**Scoring:**

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | Yes: test, document, write the changelog, open the PR | 2 |
| Cross-category | Yes: tests, docs, release | 2 |
| Requires planning | Yes: release order matters | 2 |
| Requires research | No | 0 |
| Multi-file changes | Yes: 5 or more files | 2 |
| **Total** | | **8/10** |

**Routing:** Zone 3 - Complex
**Handler:** The `orchestrator-v2` agent, in a forked context
**What happens:**

1. The orchestrator plans the work and splits it into subtasks
2. Independent subtasks can run in parallel
3. Only the final synthesis appears in your main conversation

If the orchestrator is unavailable, `/craft:do` falls back to the release category's command sequence.

---

### Example 4: Ambiguous Task (Let AI Decide)

**Task:** `"make the app faster"`

**Initial Analysis:**

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | Not clear from the request | 0 |
| Cross-category | No | 0 |
| Requires planning | No | 0 |
| Requires research | Yes: profile first | 2 |
| Multi-file changes | Unknown until profiled | 0 |
| **Total** | | **2/10** |

**What `/craft:do` does:** Scores low (needs research = 2), so it routes to the matching category's commands; use `--dry-run` to see which.

Once you know the bottleneck, describe the fix itself (`/craft:do "add caching to the search endpoint"`) for a more precise route.

## When to Use /craft:do

### ✅ Use /craft:do when

**You're unsure which command to use:**

```bash
# Instead of guessing:
/craft:docs:update? /folio:docs:sync? /folio:docs:check?

# Just describe the goal:
/craft:do "update documentation for new API endpoints"
```

**Task spans multiple categories:**

```bash
# Touches code, tests, AND docs:
/craft:do "add user registration feature"
```

**You want automatic complexity assessment:**

```bash
# Let AI decide if orchestration is needed:
/craft:do "refactor authentication system"
```

**Task might need coordination:**

```bash
# Might need multiple agents:
/craft:do "prepare production deployment"
```

### ❌ Don't use /craft:do when

**You know the exact command:**

```bash
# ❌ Overkill:
/craft:do "run tests"

# ✅ Better:
/craft:test
```

**It's a single, simple action:**

```bash
# ❌ Unnecessary routing:
/craft:do "check git status"

# ✅ Direct:
git status
```

**Maximum speed is critical:**

```bash
# ❌ Adds routing overhead:
/craft:do "lint code"

# ✅ Faster:
/craft:code:lint
```

**You're in a tight loop:**

```bash
# ❌ Don't route repeatedly:
for file in *.md; do
    /craft:do "lint $file"  # Slow!
done

# ✅ Batch operation:
/folio:docs:lint
```

## Decision Tree

Use this to decide between `/craft:do` and direct commands:

```mermaid
flowchart TD
    A[I need to...] --> B{Know exact command?}
    B -->|Yes| C{Single step?}
    B -->|No| D["Use /craft:do"]

    C -->|Yes| E[Use direct command]
    C -->|No| F{Multiple categories?}

    F -->|Yes| D
    F -->|No| G{Need coordination?}

    G -->|Yes| D
    G -->|No| E

    D --> H[AI routes automatically]
    E --> I[Execute directly]

    style D fill:#4CAF50
    style E fill:#2196F3
```

## Interactive Practice

### Exercise 1: Score These Tasks

Try scoring these tasks yourself before checking the answers:

**Task A:** `"fix typo in README.md"`

<details>
<summary>Click to see answer</summary>

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | No | 0 |
| Cross-category | No | 0 |
| Requires planning | No | 0 |
| Requires research | No | 0 |
| Multi-file changes | No, one file | 0 |
| **Total** | | **0/10** |

**Routing:** Zone 1 - Simple (direct edit, not even a command!)
</details>

**Task B:** `"add database connection pooling with retry logic"`

<details>
<summary>Click to see answer</summary>

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | Yes: design, implement, test | 2 |
| Cross-category | No | 0 |
| Requires planning | Yes: pool and retry design | 2 |
| Requires research | No, a standard pattern | 0 |
| Multi-file changes | No, database layer and config | 0 |
| **Total** | | **4/10** |

**Routing:** Zone 2 - Medium (category-based command sequence, no agent dispatch)
</details>

**Task C:** `"migrate from REST to GraphQL across 15 services"`

<details>
<summary>Click to see answer</summary>

| Factor | Met? | Points |
|--------|------|--------|
| Multi-step | Yes | 2 |
| Cross-category | Yes: architecture, code, tests, docs | 2 |
| Requires planning | Yes: migration design | 2 |
| Requires research | Yes: how clients use each service | 2 |
| Multi-file changes | Yes: 15 services | 2 |
| **Total** | | **10/10** |

**Routing:** Zone 3 - Complex (`orchestrator-v2`)
</details>

### Exercise 2: Choose the Right Approach

For each scenario, decide: `/craft:do` or direct command?

**Scenario A:** You want to run your test suite.

<details>
<summary>Click for answer</summary>

**Direct command:** `/craft:test`

**Why:** You know the exact command, it's a single action, no routing needed.
</details>

**Scenario B:** You want to "improve the documentation."

<details>
<summary>Click for answer</summary>

**Use `/craft:do`:** `/craft:do "improve the documentation"`

**Why:** Ambiguous - needs AI to determine what type of improvement (update existing? add tutorials? fix links? add examples?). AI will analyze and route appropriately.
</details>

**Scenario C:** You want to "prepare a release with all checks and changelog."

<details>
<summary>Click for answer</summary>

**Use `/craft:do`:** `/craft:do "prepare release with all checks and changelog"`

**Why:** Multi-step, spans categories (testing, validation, docs, git), likely complex enough for orchestration.
</details>

## Best Practices

### DO

- ✅ **Use natural language:** Describe what you want, not how to do it
- ✅ **Be specific:** "Add JWT auth with refresh tokens" > "add auth"
- ✅ **Let AI decide complexity:** Don't guess if you need orchestration
- ✅ **Trust the routing:** AI knows which handler is best

### DON'T

- ❌ **Over-use for simple tasks:** Use direct commands when you know them
- ❌ **Be vague:** "Make it better" gives no context
- ❌ **Fight the routing:** If AI suggests orchestration, there's a reason
- ❌ **Skip `/craft:check`:** Always validate before committing

## Next Steps

You now understand smart routing! Here's what to practice:

### Immediate Practice

1. Try `/craft:do` with a real task from your project
2. Notice what handler it chooses
3. Compare with doing it manually

### Further Learning

- **Complexity algorithm:** [Complete scoring guide](../guide/complexity-scoring-algorithm.md)
- **Command reference:** [/craft:do documentation](../commands/do.md)
- **Orchestration:** [Interactive orchestration tutorial](interactive-orchestration.md)
- **Claude Code 2.1:** [Agent integration guide](../guide/claude-code-2.1-integration.md)

### Advanced Topics

- Previewing a route with `/craft:do "<task>" --dry-run`
- Orchestration modes

## Quick Reference

### Complexity Zones

| Score | Zone | Handler | Example |
|-------|------|---------|---------|
| 0-3 | Simple | Commands | Lint files |
| 4-7 | Medium | Longer command sequence, no agent | Add auth |
| 8-10 | Complex | `orchestrator-v2` | Prepare release |

### 5 Scoring Factors

Each one that applies adds 2 points:

1. **Multi-step:** 3 or more distinct operations
2. **Cross-category:** Spans multiple categories
3. **Requires planning:** Needs a design phase
4. **Requires research:** Needs investigation first
5. **Multi-file changes:** Affects 5 or more files

### Usage Decision

```bash
# Known, simple → Direct command
/craft:test

# Unknown, multi-step → Smart routing
/craft:do "prepare deployment"
```

---

**Congratulations!** You've mastered smart routing with `/craft:do`. You can now let AI handle task complexity assessment and routing.

**Time to complete:** ~15 minutes
**Concepts learned:** Five-factor scoring, 3 routing zones, decision criteria
**Next tutorial:** [Interactive Orchestration](interactive-orchestration.md)

---

**Last Updated:** 2026-01-29 (v2.9.0)
**Tutorial Version:** 1.0
**Prerequisites:** Craft v2.9.0+
