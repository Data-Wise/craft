# Commands Overview

> **TL;DR** (30 seconds)
>
> - **What:** 48 commands: 34 in 9 namespaces plus 14 top-level commands, covering the full development lifecycle
> - **Why:** One plugin handles your entire development workflow from docs to deployment
> - **How:** Use `/craft:hub` to discover all commands by category
> - **Next:** Start with `/craft:do` for AI-powered task routing or `/craft:check` for pre-flight validation

Craft provides **48 commands** for full-stack development workflows.

## Command Routing

```mermaid
flowchart TD
    User["User Task"] --> Do["/craft:do"]
    Do --> |"docs/writing"| Docs["📚 Docs (2)"]
    Do --> |"code/debug"| Code["💻 Code (13)"]
    Do --> |"site/deploy"| Site["🌐 Site (1)"]
    Do --> |"git issues"| Git["🔀 Git (1)"]
    Do --> |"test/coverage"| Test["🧪 /craft:test"]
    Do --> |"ci/deploy"| CI["⚙️ CI (8)"]
    Do --> |"architecture"| Arch["🏗️ Arch (4)"]
    Do --> |"distribute"| Dist["📦 Dist (2)"]
    Do --> |"plan"| Plan["📋 Plan (1)"]
    Do --> |"complex task"| Orch["🎭 Orch (2)"]

    Hub["/craft:hub"] -.-> |"discover"| Do
    Check["/craft:check"] -.-> |"validate"| Do
    Smart["/craft:smart-help"] -.-> |"guide"| Do

    style Do fill:#4a9eff,color:#fff
    style Hub fill:#6c757d,color:#fff
    style Check fill:#6c757d,color:#fff
    style Smart fill:#6c757d,color:#fff
```

## Command Categories

### 🎯 Top-Level Commands (14)

Universal commands with AI-powered routing:

- `/craft:do <task>` — Universal task router
- `/craft:check [--for]` — Pre-flight checks
- `/craft:orch <task> [mode]` — Orchestrator (controls: `status`, `timeline`, `compress`, `continue`, `abort`)
- `/craft:test [category]` — Unified test runner
- `/craft:hub` — Command discovery
- `/craft:smart-help` — Context-aware help

Planning and session commands:

- `/craft:brainstorm`, `/craft:grill`, `/craft:plan`, `/craft:refine` — Explore, question, and plan
- `/craft:restore`, `/craft:next`, `/craft:brief`, `/craft:finish` — Start, continue, and end a session

[Learn more →](smart.md)

### 💻 Code Commands (13)

Development workflow tools:

- Quality: `lint`, `refactor`, `debug`, `test-gen`
- Dependencies: `deps-check`, `deps-audit`
- Docs and demos: `docs-check`, `demo`
- Release: `release`, `release-watch`
- Plugin upkeep: `command-audit`, `skill-standards`, `fewer-prompts`

[Learn more →](code.md)

### ⚙️ CI Commands (8)

Continuous integration automation:

- `/craft:ci:detect` — Smart project type detection
- `/craft:ci:generate` — Generate GitHub Actions workflows
- `/craft:ci:validate` — Validate existing workflows
- `/craft:ci:status` — Cross-repo CI dashboard
- `/craft:ci:local` — Run CI checks locally
- `/craft:ci:fix` — Diagnose and fix CI failures
- `/craft:ci:triage` — Triage a red PR or run
- `/craft:ci:watch` — Watch a CI run until it finishes

### 🏗️ Architecture Commands (4)

- `analyze`, `diagram`, `plan`, `review`

[Learn more →](arch.md)

### 📚 Documentation Commands (2)

- `/craft:docs:update` — Smart documentation generator
- `/craft:docs:changelog` — Update the changelog

Other documentation commands moved to the folio plugin (`/folio:docs:*`). For `CLAUDE.md`, ask "sync CLAUDE.md" (`claude-md-lifecycle` skill).

[Learn more →](docs.md)

### 📦 Distribution Commands (2)

- `/craft:dist:homebrew` — Homebrew formulas and casks
- `/craft:dist:surfaces` — View the release registry

[Learn more →](dist.md)

### 🎭 Orchestration Commands (2)

- `/craft:orch:drive` — Run a spec until its checks pass
- `/craft:orch:workflow` — Run a fixed workflow file

[Learn more →](orch.md)

### 🌐 Site, Git, and Planning Commands (1 each)

- `/craft:site:deploy` — Deploy the documentation site to GitHub Pages — [Learn more →](site.md)
- `/craft:git:issue-check` — Check that a GitHub issue still applies — [Learn more →](git.md)
- `/craft:plan:feature` — Plan a feature with tasks and estimates — [Learn more →](plan.md)

For worktrees, branches, and branch protection, ask in plain words (`dev/git` skill). For sprints and roadmaps, use the `plan-orchestrator` skill.

## Mode System

Many commands support execution modes:

| Mode | Time | Description |
|------|------|-------------|
| `default` | <10s | Quick checks |
| `debug` | <120s | Verbose output with suggestions |
| `optimize` | <180s | Parallel execution, performance focused |
| `release` | <300s | Comprehensive audit |

**Example:**

```bash
/craft:code:lint optimize    # Fast parallel linting
/craft:test debug        # Verbose test output
```

## Quick Navigation

| I want to... | Use this command |
|--------------|------------------|
| Generate docs | `/craft:docs:update` |
| Build a site | `/folio:docs:site` |
| Run tests | `/craft:test` |
| Manage git worktrees | ask "create a worktree for feature-name" (`dev/git` skill) |
| Check before commit | `/craft:check` |
| Get help | `/craft:smart-help` |
| Discover commands | `/craft:hub` |

---

## Interactive Command Behavior

Three key commands use the **"Show Steps First" pattern** (worktree creation moved to the `dev/git` skill, see below):

### /craft:check - Pre-Flight Validation

```bash
/craft:check

# Shows plan → Asks to proceed → Runs checks
# --dry-run flag, mode selection (default|thorough), --for <context>
```

[Learn more →](check.md) | [Cookbook recipe](../cookbook/common/check-code-quality-before-commit.md) | [Quick reference](../reference/REFCARD-CHECK.md)

### /craft:orch - Multi-Agent Coordination

```bash
/craft:orch "complex task"

# Shows plan → Asks for mode → Confirms → Runs with checkpoints
# Interactive mode selection (default/debug/optimize/release)
```

[Learn more →](orch.md) | [Tutorial](../tutorials/interactive-orchestration.md) | [Modes compared](../tutorials/orchestrator-modes-compared.md)

### Worktree Creation - Parallel Development

> **Note (2026-07 v4 consolidation):** `/craft:git:worktree` was folded into the `dev/git` skill — the command itself no longer exists, so this is no longer a "Show Steps First" slash command. Ask naturally instead.

```text
"create a worktree for feature/new-feature"

# Creates a worktree on a new feature branch
# Larger scopes also get ORCHESTRATE and SPEC files
```

[Learn more →](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/worktree.md) | [Tutorial](../tutorials/TUTORIAL-worktree-setup.md) | [Quick reference](../reference/REFCARD-GIT-WORKTREE.md)

### /craft:docs:update - Documentation Generator

```bash
/craft:docs:update

# Detects changes → Shows plan → Confirms → Generates → Validates
# --post-merge flag for automated 5-phase pipeline
```

[Learn more →](docs/update.md) | [Tutorial](../tutorials/TUTORIAL-post-merge-pipeline.md) | [Quick reference](../reference/REFCARD-DOCS-UPDATE.md)

---

## Quick Wins for New Users

**⚡ 30 seconds:**

```bash
/craft:hub        # Discover all commands by category
```

**⚡ 2 minutes:**

```bash
/craft:check      # Validate your project before commit
```

[Cookbook recipe →](../cookbook/common/check-code-quality-before-commit.md)

**⚡ 3-5 minutes:**

```bash
/craft:docs:update --post-merge    # Update docs after merging
```

[Cookbook recipe →](../cookbook/common/post-merge-documentation.md)

**⚡ 5-7 minutes:**

```bash
/craft:orch "your task"     # Multi-step workflow with mode selection
```

[Cookbook recipe →](../cookbook/common/use-interactive-orchestration.md)

**⚡ 8-10 minutes:**

```bash
"create a worktree for feature/name"   # Setup parallel development (dev/git skill)
```

[Cookbook recipe →](../cookbook/common/setup-parallel-worktrees.md)

---

## Learning Path

### Level 1: Essentials (First 30 minutes)

1. **Discover commands:** `/craft:hub`
2. **Get help:** `/craft:smart-help`
3. **Quick check:** `/craft:check`
4. **Smart routing:** `/craft:do "simple task"`

### Level 2: Workflows (Next 2 hours)

1. **Documentation:** `/craft:docs:update`
2. **Testing:** `/craft:test`
3. **Git worktrees:** ask "create a worktree" (`dev/git` skill)
4. **Orchestration:** `/craft:orch "multi-step task"`

### Level 3: Advanced (Ongoing)

1. **Site building:** `/folio:docs:site` (folio plugin)
2. **CI/CD setup:** `/craft:ci:generate`
3. **Architecture analysis:** `/craft:arch:analyze`
4. **Distribution:** `/craft:dist:homebrew`

**Resources:**

- [Cookbook & Examples](../cookbook/index.md) - Task-focused recipes
- [Tutorials](../tutorials/index.md) - Step-by-step guides
- [Guides](../guide/getting-started.md) - Comprehensive documentation

---
