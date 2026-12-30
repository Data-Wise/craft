# Quick Reference

```
┌─────────────────────────────────────────────────────────────┐
│  CRAFT PLUGIN QUICK REFERENCE                               │
├─────────────────────────────────────────────────────────────┤
│  Version: 4.9.0 (released 2026-12-29)                       │
│  Commands: 48 | Agents: 2 | Skills: 41                      │
│  Tests: python3 -m pytest tests/                            │
│  Docs: https://data-wise.github.io/craft/                   │
│  v4.9.0: nested skills load + safer branch cleanup          │
└─────────────────────────────────────────────────────────────┘
```

## Essential Commands

### /craft:do \<task\>

**Purpose:** Universal smart routing - analyzes task complexity and delegates to the best workflow.

**How it works:**

1. Detects worktree context — skips branch prompts if in worktree (v2.31.0)
2. Memory lookup — checks MEMORY.md for relevant past learnings (v2.31.0)
3. Insights check — reviews recent friction patterns from facets (v2.31.0)
4. Analyzes your task description
5. Scores complexity (0-10 scale)
6. Pipeline suggestion — for features score >= 6, suggests brainstorm→spec→worktree (v2.31.0)
7. Routes to appropriate handler:
   - Simple (0-3): Direct command execution
   - Medium (4-7): Longer craft command sequence (no agent)
   - Complex (8-10): `orchestrator-v2` agent
8. Auto-loads matching spec from `docs/specs/` as agent context (v2.31.0)

**Examples:**

```bash
# Simple task (score: 0) → Direct command
/craft:do "lint the code"
# Routes to: /craft:code:lint

# Medium task (score: 4) → Command sequence
/craft:do "add user authentication with JWT"
# Routes to: /craft:arch:plan, /craft:code:test-gen, dev/git skill (create branch) (no agent dispatch)

# Complex task (score: 8) → Orchestrator
/craft:do "prepare v2.0 release with tests, docs, and changelog"
# Routes to: orchestrator-v2 with release mode

# Preview routing decision (NEW v2.9.0)
/craft:do "add payment processing" --dry-run
# Shows: Complexity score, selected route, execution plan

# With orchestration mode
/craft:do "refactor database layer" --orch=optimize
# Forces orchestrator with optimize mode
```

**When to use:**

- ✅ When you're not sure which specific command to use
- ✅ For complex multi-step tasks
- ✅ When you want smart agent delegation
- ❌ For well-known simple tasks (use specific commands instead)

### /craft:check

**Purpose:** Pre-flight validation before commits, PRs, or releases.

**Modes:**

- `default` (auto-selected for commits): Quick checks, <10s
- `thorough` (auto-selected for PRs/releases): Comprehensive validation, <300s

**Examples:**

```bash
# Before committing
/craft:check
# Runs: lint, quick tests, basic validation
# Shows: Plan with steps, asks confirmation (v2.9.0)

# Before creating PR
/craft:check --mode=thorough
# Runs: full test suite, coverage, links, docs, dependencies
# Estimated: 2-5 minutes

# Preview what would run (v2.9.0)
/craft:check --dry-run
# Shows: Complete checklist for selected mode
# No actual validation runs

# Check for a specific context
/craft:check --for release
# Contexts: commit, pr, release, deploy

# Context-only mode (v2.18.0)
/craft:check --context
# Detects: dev phase (implementation/testing/pr-prep/release)
# Shows: relevant context without running validators
```

**When to use:**

- ✅ Always before `git commit` (catches issues early)
- ✅ Before creating PR (ensures quality)
- ✅ Before merging to main (final validation)
- ✅ In CI/CD pipelines (use `/craft:ci:local` or `/craft:check --for release`)

**See:** [REFCARD-CHECK.md](reference/REFCARD-CHECK.md) for complete reference

### /craft:smart-help

**Purpose:** Context-aware help that suggests relevant commands based on your current situation.

**Examples:**

```bash
# General help
/craft:smart-help
# Shows: Most common commands, recent commands, contextual suggestions

# Help for specific command
/craft:smart-help check
# Shows: Modes, flags, and examples for /craft:check

# Help in specific context
# (in a Git repository with uncommitted changes)
/craft:smart-help
# Suggests: /craft:check, ask "git status" (dev/git skill), ask "create a worktree" (dev/git skill)

# (in a documentation directory)
/craft:smart-help
# Suggests: /craft:docs:update, /folio:docs:check, /folio:docs:lint
```

**Smart suggestions based on:**

- Current directory (repo root, docs/, tests/)
- Git status (uncommitted changes, branch type)
- File types in current directory
- Recent command history

### /craft:hub

**Purpose:** Zero-maintenance command discovery with progressive disclosure (v2.4.0).

**Features:**

- Auto-discovers commands from YAML frontmatter
- 3-layer hierarchy: Main → Category → Detail
- Search and filtering
- Example commands
- Tutorial links
- Live counts from discovery engine (v2.31.0)
- .STATUS Next Action at top of hub (v2.31.0)
- Active worktree status with ahead/behind (v2.31.0)
- Recently used commands from session facets (v2.31.0)

**Examples:**

```bash
# Browse all commands
/craft:hub
# Shows: categories (code, ci, arch, dist, docs, git, plan, orch, site)

# Filter by category
/craft:hub code
# Shows: All 13 code & testing commands

# Search for commands
/craft:hub "ci"
# Shows: All CI-related commands

# Show command details
/craft:hub ci:triage
# Shows: Description, arguments, examples, related commands
```

**Categories:**

- Smart Commands (do, check, orch, hub — root-level)
- Documentation (2 commands; most doc-authoring commands moved to the `folio` plugin)
- Site Management (1 command; site-authoring moved to `folio`)
- Code & Testing (13 commands)
- Git (1 command; branch/worktree operations moved to the `dev/git` skill)
- CI (8 commands)
- Architecture (4 commands)
- Distribution (2 commands)
- Orchestration (2 commands: orch:drive, orch:workflow)
- Planning (1 command; brainstorm/task/spec capture moved to the `workflow` skill family)

## Global Flags

| Flag | Description |
| ---- | ----------- |
| --refine | Refine the prompt before running (brainstorm/do/orch/plan:feature/arch:plan) |

## Interactive Command Behavior

**"Show Steps First" Pattern** - key commands show plan before executing:

```bash
/craft:check               # Shows: steps to run, asks confirmation
/craft:do "task"           # Shows: routing plan, asks confirmation
/craft:orch "task"  # Shows: mode selection, wave plan, checkpoints
```

**Interactive Orchestration:**

- Mode selection via AskUserQuestion (default/debug/optimize/release)
- Wave checkpoints between agent groups
- Plan confirmation before execution
- Updated orchestrator-v2 with Claude Code constraints

**Worktree Auto-Setup:**

- Scope detection from branch patterns (feature/* → feature)
- Auto-creates ORCHESTRATE.md and SPEC.md in worktree
- Templates with phase breakdown and technical specs

**Post-Merge Pipeline:**

```bash
/craft:docs:update --post-merge   # 5-phase auto-fix after PR merge
```

- Phase 1: Auto-detect (9 categories)
- Phase 2: Auto-fix safe categories (no prompts)
- Phase 3: Prompt for manual categories
- Phase 4: Lint + validate
- Phase 5: Summary

**Check Step Preview:**

```bash
/craft:check                # Shows mode-specific checklist
/craft:check --mode=thorough # See all validation steps before running
```

**Testing:** 145 new tests added (93 e2e + 52 orch handler), all passing

**Documentation:** 6 new files (3,880 lines), tutorials + guides + reference cards

### /craft:grill `[target]`

**Purpose:** Convergent counterpart to brainstorm — interrogate a plan/spec/topic one question at
a time to surface gaps before building.

```bash
/craft:grill docs/specs/SPEC-auth-2026-06-22.md   # stress-test a spec
/craft:grill "add OAuth login"                     # skeleton, then grill
/craft:grill --bound 2 --no-capture                # bounded, inline (embedded use)
```

**How it works:** codebase-first sweep → one-at-a-time loop with a Recommended answer per question
→ `/done` halt + milestone checkpoints → durable `GRILL-*` decision ledger → handoff to
`/craft:plan`. Never overwrites a brainstorm `SPEC-*`. Reused by `/craft:orch` Step 0.5.

**Scaffold defaults (v2.52.0):** emits a tier-inferred test plan + Documentation section by default.
Use `--no-tests` or `--no-docs` to suppress either.

### /craft:plan `[topic]` (NEW, D1b)

**Purpose:** Single entry point for craft's planning tiers (brainstorm → spec → strategy →
artifact). Routes to exactly one tier via **deterministic repo-state detection** — no SPEC found →
brainstorm; SPEC, no GRILL → offer `/craft:grill`; GRILL (or skipped), no ORCHESTRATE →
plan-orchestrator; all three exist → project-planner. Never phrase-based classification — see
`GRILL-planning-refactor-a2-2026-07-04.md` G-2 for why.

```bash
/craft:plan "orchestrator-consolidation"   # infers tier from repo state
/craft:plan --dry-run                      # preview routing without invoking
/craft:do --plan "add auth"                # sugar, forwards to /craft:plan
```

**Scope:** router only — never re-implements the four tiers' logic, never invokes `/craft:do` or
`/craft:orch` directly (one-directional seam: `plan` produces, `do`/`orch` consume
later).

### /craft:plan:feature `<feature_description>`

**Purpose:** Scope a new feature into user stories, task breakdown, dependencies, and acceptance
criteria — the artifact-generating tier `/craft:plan` routes to when no committed plan exists yet
for the topic.

```bash
/craft:plan:feature "avatar upload"                # MVP-scope by default
/craft:plan:feature "avatar upload" --scope full    # full-build scope
```

## Smart Documentation (2 commands)

### Core Documentation Commands

#### /craft:docs:update

**Purpose:** Smart documentation generator with 9-category detection (v2.7.0)

**Modes:**

```bash
# Interactive mode (recommended first use)
/craft:docs:update --interactive
# Shows: Category-by-category prompts
# Preview: What would change in each category
# Control: Accept/skip each category

# Auto-apply everything (use after testing)
/craft:docs:update --auto-yes
# Fast: No prompts, applies all updates
# Dangerous: Review with --dry-run first

# Single category
/craft:docs:update --category=version_refs
# Updates: Only version number references
# Fast: Focused on one issue type

# Preview mode (v2.9.0)
/craft:docs:update --interactive --dry-run
# Shows: All planned changes
# Safe: No files modified

# Post-merge pipeline (NEW v2.9.0)
/craft:docs:update --post-merge
# Runs: 5-phase pipeline after PR merge
# Auto-fixes: Safe categories without prompts
# Prompts: Manual categories only
```

**9 Detection Categories:**

| Category           | Detects                        | Auto-Fix? | Example                     |
| ------------------ | ------------------------------ | --------- | --------------------------- |
| `version_refs`     | Old version numbers            | ✅ Yes    | v2.8.1 → v2.9.0             |
| `command_counts`   | Outdated command counts        | ✅ Yes    | "99 commands" → "100"       |
| `broken_links`     | Dead internal links            | ✅ Yes    | old.md → new.md             |
| `stale_examples`   | Outdated code snippets         | ⚠️ Partial | API calls with old syntax  |
| `missing_help`     | Commands without YAML          | ❌ No     | Need manual descriptions    |
| `outdated_status`  | Wrong status markers           | ⚠️ Partial | WIP → Complete             |
| `inconsistent_terms`| Terminology mismatches        | ⚠️ Partial | craft vs Craft             |
| `missing_xrefs`    | Missing cross-references       | ❌ No     | No "See also" sections      |
| `outdated_diagrams`| Stale Mermaid diagrams         | ❌ No     | Architecture changed        |

**See:** [REFCARD-DOCS-UPDATE.md](reference/REFCARD-DOCS-UPDATE.md) for complete reference | [Tutorial](tutorials/interactive-docs-update-tutorial.md)

#### /craft:docs:changelog

**Purpose:** Update CHANGELOG.md from git commits.

```bash
/craft:docs:changelog                  # Commits since the last tag
/craft:docs:changelog --since v4.8.0   # Commits since a given tag
/craft:docs:changelog --dry-run        # Preview without writing
```

### Documentation Commands in folio

Linting, link checks, drift detection, Mermaid diagrams, and the doc generators moved to the
`folio` plugin (`/folio:docs:lint`, `/folio:docs:check`, `/folio:docs:sync`,
`/folio:docs:mermaid`, `/folio:docs:generate`). See [MIGRATION-v4.md](MIGRATION-v4.md) for the
full list and install steps.

Craft's planning tiers score documentation impact with the rubric in
`skills/orchestration/references/doc-impact-rubric.md`.

## Site Commands (1 command; site authoring/build moved to `folio`)

### Core Site Commands

Building, checking, status and publishing sites moved to folio's `site-lifecycle` skill. With folio
installed, ask for it in words ("build the docs site", "publish the site"). Craft keeps only
`/craft:site:deploy`.

#### /craft:site:deploy

**Purpose:** Deploy to GitHub Pages.

**Examples:**

```bash
/craft:site:deploy              # Build and deploy with pre-deploy checks
/craft:site:deploy --dry-run    # Preview without deploying (alias: -n)
```

**GitHub Pages setup:**

1. Repo Settings → Pages
2. Source: Deploy from branch
3. Branch: `gh-pages` / `/ (root)`
4. Save

## Check Commands (Pre-Flight Validation)

**Main Command:**

```bash
/craft:check                    # Smart mode selection (default/thorough)
/craft:check --mode=default     # Quick checks (<10s)
/craft:check --mode=thorough    # Comprehensive checks (<300s)
/craft:check --dry-run          # Preview steps without running
/craft:check --for pr           # Context: commit, pr, release, deploy
/craft:check --context          # Context-only mode (no validators)
```

**Mode-Specific Checks:**

| Mode       | Checks Included                                           | Time  |
| ---------- | --------------------------------------------------------- | ----- |
| `default`  | Lint, quick tests, basic validation                      | <10s  |
| `thorough` | Full test suite, coverage, links, docs, dependencies      | <300s |

**Flags & modes** (`/craft:check` is one command with no subcommands):

| Flag / mode            | Description                       |
| ---------------------- | -------------------------------- |
| `default` / `thorough` | quick (<10s) vs full audit       |
| `--for commit\|pr\|release\|deploy` | context-specific checks |
| `--dry-run`            | preview the checklist, run nothing |
| `--context`            | show the detected dev phase, run nothing |

For one kind of check, run `/craft:code:lint` or `/craft:test`.

**Friction Detection (NEW in v2.22.0):**

| Check | Script | What It Catches |
| ----- | ------ | --------------- |
| Version consistency | `scripts/version-sync.sh` | Manifest/docs/code version drift |
| Stale references | `scripts/stale-ref-scan.sh` | Renamed files still referenced in docs |
| Hook conflict audit | `scripts/hook-conflict-audit.sh` | Git hooks that block CI or releases |
| CLAUDE.md health | `scripts/claude-md-health.sh` | Stale counts, missing versions, line bloat |
| Docs staleness | `scripts/docs-staleness-check.sh` | Nav gaps, stale counts, undocumented items, cross-doc freshness |
| Post-release sweep | `scripts/post-release-sweep.sh` | Tier 2+ drift after release (`--fix` auto-corrects) |

**Belt-and-Suspenders (Version Sync):**

```text
Layer 1: PreToolUse hook  → warns during editing (soft)
Layer 2: pre-commit hook  → blocks commits with drift (hard)
Layer 3: /craft:check     → catches anything that slipped through
```

**Quick Examples:**

```bash
/craft:check                    # Before commit (includes friction detection)
/craft:check --mode=thorough    # Before PR
/craft:check --dry-run          # See what would run
/craft:check --for pr           # PR-specific checks (stale refs, hook conflicts)
```

**See:** [Check Command Mastery Guide](guide/check-command-mastery.md)

## Code & Testing (13 commands)

**Core Commands** (subset shown):

| Command                  | Modes | Description                 |
| ------------------------ | ----- | --------------------------- |
| `/craft:code:lint`       | all   | Style and quality checks    |
| `/craft:test`            | all   | Test runner with categories |
| `/craft:code:debug`      | ----- | Systematic debugging        |
| `/craft:code:refactor`   | ----- | Refactoring guidance        |
| `/craft:code:deps-check` | ----- | Dependency health check     |
| `/craft:code:deps-audit` | ----- | Security vulnerability scan |
| `/craft:ci:local`       | ----- | Run CI checks locally       |
| `/craft:ci:fix`         | ----- | Diagnose and fix CI failures |
| `/craft:code:fewer-prompts`    | ----- | Install read-only Bash allowlist (--dry-run, --global, --reset) |
| `/craft:code:skill-standards`  | ----- | Audit plugin skills against Anthropic Skill Standards (--format, --fix, --refresh-standards) |
| `/craft:code:demo`             | ----- | Create working code demonstrations and examples |

**Test Commands:**

| Command                  | Description                        |
| ------------------------ | ---------------------------------- |
| `/craft:test`            | Unified runner with categories     |
| `/craft:code:test-gen`   | Generate test suites (type-aware)  |

**Modes:** `default` (<10s) | `debug` (<120s) | `optimize` (<180s) | `release` (<300s)

**Quick examples:**

```bash
/craft:code:lint optimize       # Performance-focused rules
/craft:test debug               # Verbose with suggestions
/craft:test release --coverage  # Full coverage analysis
```

## Git Commands (1 command)

**Core Git Commands:**

| Command                       | Description                                                                  |
| ----------------------------- | ---------------------------------------------------------------------------- |
| `/craft:git:issue-check`      | Verify a GitHub issue's premise still holds before implementing its fix      |

Worktree creation/move/list/clean/finish, branch, git status, protect,
protect-baseline, unprotect, and guard management were all folded into the
`dev/git` skill (2026-07 v4 consolidation) — ask naturally (e.g. "create a
worktree for feature X", "clean up merged branches") or see
[`skills/dev/git/SKILL.md`](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/SKILL.md).

A batch pass over open issues plus stale worktrees/branches together —
grounded against current repo state, confirmed (never automatic)
deletion/closure, remainder sorted into grill-ready/plan-ready/defer — is
the `repo-triage` skill: ask naturally (e.g. "triage the repo", "what needs
attention here") or see
[`skills/orchestration/repo-triage/SKILL.md`](https://github.com/Data-Wise/craft/blob/dev/skills/orchestration/repo-triage/SKILL.md).

**Quick examples:**

```bash
# ask "create a worktree for feature/auth" (dev/git skill)
# ask "move my current work to a worktree" (dev/git skill)
# ask "clean up merged branches" (dev/git skill)
/craft:git:issue-check 123   # Verify GitHub issue #123's premise before fixing
# ask "triage the repo" (repo-triage skill)
```

## Architecture Commands (4 commands)

| Command                | Description                    |
| ---------------------- | ----------------------------- |
| `/craft:arch:analyze`  | Analyze codebase architecture |
| `/craft:arch:diagram`  | Generate architecture diagrams |
| `/craft:arch:plan`     | Architecture planning          |
| `/craft:arch:review`   | Architecture review            |

**Quick examples:**

```bash
/craft:arch:analyze optimize     # Performance hotspots
/craft:arch:diagram             # Generate Mermaid diagrams
/craft:arch:plan                # Plan an architecture change
```

## CI/CD Commands (8 commands)

| Command                  | Description                                   |
| ------------------------ | --------------------------------------------- |
| `/craft:ci:detect`       | Smart project type detection                  |
| `/craft:ci:generate`     | **v2.9.0** Generate GitHub Actions CI workflow |
| `/craft:ci:validate`     | Validate existing CI workflow                 |
| `/craft:ci:status`       | **v2.22.1** Cross-repo CI status dashboard    |
| `/craft:ci:triage`       | Classify a failing/stuck check (diff vs infra) |
| `/craft:ci:watch`        | Poll a run to completion; merge or triage     |
| `/craft:ci:fix`          | Diagnose and fix CI failures                  |
| `/craft:ci:local`        | Run CI checks locally                         |

**Quick examples:**

```bash
/craft:ci:generate              # Interactive CI generation
/craft:ci:generate --dry-run    # Preview workflow
/craft:ci:status                # Cross-repo CI dashboard
/craft:ci:status --json         # Machine-readable output
/craft:ci:detect                # Detect project type
/craft:ci:validate              # Validate existing CI
```

## Distribution Commands (2 commands)

| Command                        | Description                            |
| ------------------------------ | -------------------------------------- |
| `/craft:dist:homebrew`         | Generate Homebrew formula              |
| `/craft:dist:surfaces`         | Read-only view of surface registry + version matrix |

Marketplace init/validate, PyPI packaging, and curl-installer generation are
now skill reference material under `skills/distribution/dist-extras/references/`
rather than standalone commands — ask naturally (e.g. "validate the marketplace
config") or read the reference doc directly.

**Quick examples:**

```bash
/craft:dist:homebrew            # Generate Homebrew formula
/craft:dist:surfaces            # View surface registry + gate states
/craft:dist:surfaces --json     # Raw registry JSON
```

**Homebrew release gates (plugin formula):**

| Gate | Script | Severity |
|------|--------|----------|
| Caveats freshness | `scripts/verify_caveats.py` | Advisory (`HOMEBREW_GATE_STRICT=1` → blocking) |
| post_install structure | `scripts/post_install_check.py` | Advisory (`HOMEBREW_GATE_STRICT=1` → blocking) |
| Aggregator sync | `scripts/aggregator-sync.sh` | **BLOCKING** (always) |

```bash
# Run all gates (Steps 10b/10c/10d)
python3 scripts/verify_caveats.py "$FORMULA" CHANGELOG.md "$VERSION" ${HOMEBREW_GATE_STRICT:+--strict}
python3 scripts/post_install_check.py "$FORMULA" ${HOMEBREW_GATE_STRICT:+--strict}
bash scripts/aggregator-sync.sh || exit 1

# After publish: Cowork/Desktop update (marketplace cache FIRST)
claude plugin marketplace update local-plugins
claude plugin update <name>@local-plugins
```

## Orchestrator (Enhanced v2.1, v2.5.0, v2.9.0)

**Main Commands:**

```bash
# Interactive mode (v2.9.0) - Shows mode selection, wave plan, checkpoints
/craft:orch "add auth"           # Interactive: pick mode + confirm plan
/craft:orch "add auth" optimize  # Direct mode selection
/craft:orch "large task" --swarm # Isolated worktree per agent (v2.18.0)

# Orchestrate specific commands with --orch flag (v2.5.0)
/craft:do "add auth" --orch=optimize      # Quick orchestration
/craft:check --orch=release               # Orchestrated validation
/craft:ci:generate --orch=optimize        # Orchestrated CI generation

# Session management
/craft:orch status                 # Agent dashboard
/craft:orch timeline               # Execution timeline
/craft:orch continue               # Resume session
```

**Spec-driven drive:**

| Command | Purpose |
|---------|---------|
| `/craft:orch:drive` | Spec → autonomous /goal loop → verified green |
| `/craft:orch:workflow` | Coded fixed-control-flow program → schema-gated, resumable ([refcard](reference/REFCARD-WORKFLOW.md)) |

**Modes:**

| Mode         | Max agents     | Use Case                   |
| ------------ | -------------- | -------------------------- |
| `default`    | 2              | Standard tasks             |
| `debug`      | 1 (sequential) | Troubleshooting            |
| `optimize`   | 4              | Fast parallel execution    |
| `release`    | 4              | Thorough audit             |

**NEW v2.9.0 Features:**

- Interactive mode selection via AskUserQuestion
- Wave checkpoints between agent groups (confirm before next wave)
- Plan confirmation before execution (show all waves + agents)
- Updated orchestrator-v2 with Claude Code subagent constraints
- Better error handling and recovery

**Features:**

- Mode-aware execution (default/debug/optimize/release)
- Subagent monitoring with progress tracking
- Chat compression for long sessions
- ADHD-optimized status tracking
- Wave-based parallelization
- **NEW (v2.5.0)** - --orch flag for quick orchestration
- **NEW (v2.9.0)** - Interactive mode selection and checkpoints

**See:** [Interactive Orchestration Tutorial](tutorials/interactive-orchestration.md) | [Orchestrator Modes Compared](tutorials/orchestrator-modes-compared.md)

### Orchestrate + Worktree Pipeline (v2.21.0)

The full pipeline connects brainstorming through to implementation:

```mermaid
flowchart LR
    A[brainstorm] --> B[spec]
    B --> C[ORCHESTRATE]
    C --> D[worktree]
    D --> E[implement]
    E --> F[PR]
```

**Pipeline steps:**

| Step | Command | Output |
|------|---------|--------|
| 1. Brainstorm | `/brainstorm d "feature"` | `BRAINSTORM-feature.md` |
| 2. Capture spec | Brainstorm Step 5 (auto) | `docs/specs/SPEC-feature.md` |
| 3. Create orchestration | `/craft:plan` | `ORCHESTRATE-feature.md` + worktree |
| 4. Implement | Work in worktree | Commits on `feature/*` branch |
| 5. Integrate | ask "finish this worktree" (dev/git skill) | PR to `dev` |

**Worktree Types:**

| Type | Created By | Lifetime | Branch Pattern | ORCHESTRATE |
|------|-----------|----------|---------------|-------------|
| **Manual** | dev/git skill ("create a worktree") | Long-lived | `feature/*` | Optional |
| **Pipeline** | `/craft:plan` or brainstorm | Long-lived | `feature/*` | Always |
| **Swarm** | `/craft:orch --swarm` | Short-lived | `swarm-*` | Reads existing |
| **Cross-Repo** | Pipeline (multi-repo spec) | Long-lived | `feature/*` (same name) | Scoped per-repo |

**When to use what:**

| Scenario | Use | Why |
|----------|-----|-----|
| Quick feature, clear scope | Manual worktree | No orchestration overhead |
| Multi-phase feature from spec | Pipeline | Full traceability from brainstorm → PR |
| Parallel implementation of isolated tasks | Swarm | Agents work in separate worktrees |
| Feature spanning multiple repos | Cross-Repo | Enforces same branch name, paired worktrees |

**See:** [Getting Started — Complex Feature Workflow](guide/getting-started.md#complex-feature-workflow) | [Worktree Types Reference](reference/REFCARD-GIT-WORKTREE.md#worktree-types)

## Workflow Commands (Enhanced v2.4.0)

### /brainstorm (ADHD-Friendly Planning)

**Purpose:** Structured brainstorming with a fixed number of expert questions per depth and automatic file saving.

| Depth | Short | Expert questions |
|-------|-------|------------------|
| (default) | - | 2 |
| `quick` | `q` | 0 |
| `deep` | `d` | 6 |

The counts are fixed. After the questions, one follow-up offer lets you add more detail.

**Examples:**

```bash
# No expert questions
/brainstorm q "fix login timeout issue"

# 6 expert questions
/brainstorm d "oauth integration"

# Limit the questions to some categories
/brainstorm d "caching layer" -C tech,risks

# Deep, feature focus, and save a spec
/brainstorm d f s "user analytics" -C req,tech,success
```

**Question Categories (`-C` / `--categories`):**

| Category | Covers |
|----------|--------|
| `req` | Requirements |
| `users` | Target users |
| `scope` | What is in and out of scope |
| `tech` | Technical approach |
| `timeline` | Sequencing and milestones |
| `risks` | Risks and edge cases |
| `existing` | Existing code to reuse or replace |
| `success` | Success criteria |

**Output:** `BRAINSTORM-<topic>-<date>.md`. With the save action (`s`), also `docs/specs/SPEC-<topic>-<date>.md`.

**See:** [/craft:brainstorm](commands/brainstorm.md)

**Insights (skill-routed, not a slash command):**

```bash
# Generate session insights report
# ask "generate an insights report" (workflow/brainstorm-insights skill)
# Aggregates: Friction patterns, goal categories, outcomes
# Suggests: CLAUDE.md rules to prevent recurring issues

# Apply suggestions to CLAUDE.md
# ask "apply the insights suggestions" (insights-apply skill)
```

**Insights Lifecycle:**

```mermaid
flowchart LR
    A[sessions] --> B[facets data]
    B --> C[insights skill]
    C --> D[CLAUDE.md rules]
    C --> E[ORCHESTRATE friction prevention]
    C --> F[brainstorm context]
```

**Other Workflow Commands:**

```bash
# Restore context (git + session state)
/craft:restore
# Combines: dev/git skill's git-activity recap (commits, branch
#   ahead/behind, unpushed work, open PRs) + adhd-workflow's
#   .STATUS-based session recap in one read-only summary
# Modes: default | detailed | summary (apply to the git-activity
#   portion; adhd-workflow's recap has no mode support)
# Read-only — no --sync, never writes .STATUS or commits

# Get next step
/craft:next
# Analyzes: Current state, recent changes
# Suggests: Next logical step

# Complete session
/craft:finish
# Summarizes: What you accomplished
# Saves: Session notes
# Prompts: Next session goal
# NEW in v2.22.0: Doc drift detection
#   Cross-references changed files against docs
#   Offers to run /folio:docs:sync if drift found
# NEW in v2.61.0: Auto-git, CLAUDE.md sync, worktree status, learning loop
#   Option A auto-commits + pushes (skip on main, never force-push)
#   CLAUDE.md counts synced silently before commit
#   Worktree branch ahead/behind shown in summary
#   Memory capture: saves learnings to MEMORY.md (SKIP_MEMORY_UPDATE=1)
#   Insights capture: writes facet JSON for friction analysis (SKIP_INSIGHTS=1)
#   SKIP_GIT_SYNC=1 / SKIP_CLAUDE_MD_SYNC=1 to opt out
# Project files, in any repo: checks CLAUDE.md, AGENTS.md and memory, updates
#   .STATUS and the roadmap (SKIP_PROJECT_FILES_CHECK=1)
```

**Scaffold defaults (v2.52.0):** emits a tier-inferred test plan + Documentation section by default.
Use `--no-tests` or `--no-docs` to suppress either.

**3-line action block (v2.54.0):**

```bash
# End-of-session action block
/craft:brief
# Outputs: Next step / Watch out for / Connects to
# Flags: --plan (add mini-plan), --verbose (expand each line), --show-context
# Via /craft:do: appended to output with --brief flag (block only)
```

**See:** [Brainstorm Documentation](commands/brainstorm.md) for complete guide

## Skills (41 total)

Auto-triggered expertise:

| Skill                     | Triggers                                            |
| ------------------------- | --------------------------------------------------- |
| `drive-engine`            | `/craft:orch:drive` — dispatch + real verify gate (NEW) |
| `prompt-refiner`          | the `--refine` flag — sharpen a prompt before running (NEW) |
| `command-skill-token-efficiency` | writing/resizing a command, skill, or agent file — command-vs-skill split guidance + line-ratio check (NEW) |
| `release`                 | "release", "ship it", version publishing (CI monitoring in v2.22.0) |
| `guard-audit`             | "audit guard", "review branch protection" (v2.18.0) |
| `insights-apply`          | "apply insights", "update rules from insights" (v2.18.0) |
| `backend-designer`        | API, database, auth                                 |
| `frontend-designer`       | UI/UX, components                                   |
| `test-strategist`         | Test strategy                                       |
| `system-architect`        | System design                                       |
| `project-planner`         | Feature planning                                    |
| `distribution-strategist` | Homebrew, PyPI, packaging                           |
| `homebrew-formula-expert` | Homebrew formulas                                   |
| `session-state`           | Orchestrator state tracking                         |
| ...and 27 more            | See [Skills & Agents Guide](skills-agents.md) |

## Agents (2 specialized)

| Agent               | Specialty                        |
| ------------------- | -------------------------------- |
| `orchestrator-v2`   | Mode-aware execution, monitoring |
| `orchestrator`      | Legacy multi-step coordination   |

Docs agents and skills moved to folio, see [MIGRATION-v4.md](MIGRATION-v4.md).

## Configuration

### Mode System

| Mode         | Time  | Use Case              |
| ------------ | ----- | --------------------- |
| **default**  | <10s  | Quick checks          |
| **debug**    | <120s | Verbose output        |
| **optimize** | <180s | Parallel, performance |
| **release**  | <300s | Comprehensive audit   |

### ADHD-Friendly Presets

| Preset       | Description                    |
| ------------ | ------------------------------ |
| `data-wise`  | DT's standard (blue/orange)    |
| `adhd-focus` | Calm forest green              |
| `adhd-calm`  | Warm earth tones               |
| `adhd-dark`  | Dark-first, reduced eye strain |
| `adhd-light` | Warm light, never harsh white  |

## Troubleshooting

| Issue                | Solution                           |
| -------------------- | ---------------------------------- |
| Command not found    | Verify installation: `/craft:hub`  |
| Skill not triggering | Check skill definitions in plugin  |
| Build fails          | Run `/craft:check` for diagnostics |

## Technical Deep Dives

Comprehensive guides and references:

| Guide                                                                     | Diagrams  | Content                                                                                      |
| ------------------------------------------------------------------------- | --------- | -------------------------------------------------------------------------------------------- |
| **[Version History](VERSION-HISTORY.md)**                                 | --------- | Complete timeline v1.0.0 → v2.9.0 with feature evolution                                     |
| **[Claude Code 2.1 Integration](guide/claude-code-2.1-integration.md)**   | 9 Mermaid | Hot-reload validators, complexity scoring, orchestration hooks, agent delegation (610 lines) |
| **[Complexity Scoring Algorithm](guide/complexity-scoring-algorithm.md)** | 8 Mermaid | Technical documentation of 0-10 scoring system, decision trees, examples (571 lines)         |
| **[Interactive Commands](guide/interactive-commands.md)**                 | --------- | "Show Steps First" pattern, 4 commands with plan confirmation (170 lines)                    |
| **[Check Command Mastery](guide/check-command-mastery.md)**               | --------- | Complete guide to pre-flight validation, mode selection, scenarios (460 lines)               |
| **[Worktree Advanced Patterns](guide/worktree-advanced-patterns.md)**     | --------- | Multi-worktree management, complex workflows, recovery (575 lines)                           |
| **[Insights-Driven Improvements](guide/insights-improvements-guide.md)** | 7 Mermaid | Guard audit, insights apply, --context, --swarm, --autonomous, workflows (v2.18.0)           |

**Tutorials** (selection — [full index](tutorials/index.md)):

| Tutorial | Content |
| --- | --- |
| **[First 10 Minutes](tutorials/TUTORIAL-first-10-minutes.md)** | Beginner walkthrough of craft essentials |
| **[Pre-Flight Checks](tutorials/check-tutorial-beginner.md)** | Step-by-step `/craft:check` validation guide |
| **[Smart Routing](tutorials/smart-routing-tutorial.md)** | AI-powered task routing with `/craft:do` |
| **[Worktree Setup](tutorials/TUTORIAL-worktree-setup.md)** | Beginner to intermediate worktree guide (795 lines) |
| **[Branch Guard](tutorials/TUTORIAL-branch-guard-setup.md)** | Teaching-first branch protection in 5 minutes |
| **[Guard Suite](tutorials/TUTORIAL-guard-suite.md)** | Two-guard system: registry, profiles, and harm-tier taxonomy |
| **[Version Sync](tutorials/TUTORIAL-version-sync-setup.md)** | Three-layer version drift protection |
| **[Testing Quickstart](tutorials/testing-quickstart.md)** | Unified test system — markers, generation, templates |
| **[CLAUDE.md Workflows](tutorials/claude-md-workflows.md)** | Create, maintain, audit, and sync CLAUDE.md files |
| **[Interactive Orchestration](tutorials/interactive-orchestration.md)** | Mode selection, wave checkpoints, plan confirmation |
| **[Orchestrator Modes](tutorials/orchestrator-modes-compared.md)** | Same task in 4 modes with performance metrics |
| **[Brainstorm Power User](tutorials/TUTORIAL-brainstorm-power-user.md)** | Advanced brainstorming patterns and expert workflows |
| **[Insights Workflow](tutorials/TUTORIAL-insights-workflow.md)** | v2.22.0: session insights, friction prevention, CI monitoring |
| **[Release Pipeline](tutorials/TUTORIAL-release-pipeline.md)** | End-to-end release from version bump to Homebrew |
| **[Homebrew Setup](tutorials/TUTORIAL-homebrew-setup.md)** | Automated Homebrew distribution setup |
| **[Post-Merge Pipeline](tutorials/TUTORIAL-post-merge-pipeline.md)** | 5-phase auto-fix workflow after PR merge |

**Reference Cards** (selection):

| Reference Card | Focus |
| --- | --- |
| **[Main Reference](REFCARD.md)** | This document — all commands overview |
| **[Check](reference/REFCARD-CHECK.md)** | Pre-flight validation, modes, validators (720 lines) |
| **[CLAUDE.md](reference/REFCARD-CLAUDE-MD.md)** | CLAUDE.md management, layered architecture (529 lines) |
| **[Git Worktree](reference/REFCARD-GIT-WORKTREE.md)** | Worktree command reference (373 lines) |
| **[Claude Code 2.1](reference/REFCARD-claude-code-2.1-enhancements.md)** | Smart routing, orchestration hooks (341 lines) |
| **[Docs Update](reference/REFCARD-DOCS-UPDATE.md)** | Documentation update workflows (330 lines) |
| **[Interactive Commands](reference/REFCARD-INTERACTIVE-COMMANDS.md)** | "Show Steps First" pattern (261 lines) |
| **[Branch Guard](reference/REFCARD-BRANCH-GUARD.md)** | Branch protection rules and bypass (231 lines) |
| **[Release](reference/REFCARD-RELEASE.md)** | Release pipeline reference (211 lines) |
| **[Testing](reference/REFCARD-TESTING.md)** | Unified test system, markers, templates (183 lines) |
| **[Brainstorm](reference/REFCARD-BRAINSTORM.md)** | Brainstorming workflows (171 lines) |
| **[Formatting](reference/REFCARD-FORMATTING.md)** | Formatting library reference (161 lines) |
| **[Homebrew](reference/REFCARD-HOMEBREW.md)** | Homebrew distribution (108 lines) |

## Additional Commands Quick Reference

### Code Commands

| Command | Description |
| ------- | ----------- |
| `/craft:code:command-audit` | Validate command frontmatter, find deprecated patterns, report health score |
| `/craft:code:debug` | Systematic debugging support — error interpretation, root cause analysis, bug fixes |
| `/craft:code:deps-check` | Check for outdated, missing, or unused dependencies |
| `/craft:code:docs-check` | Documentation & website pre-flight check for any project |
| `/craft:code:refactor` | Refactoring guidance — improve code structure without changing behavior |
| `/craft:code:release` | Guide through the package/project release process |
| `/craft:code:release-watch` | Track Claude Code + Desktop releases and identify plugin-relevant changes |
| `/craft:code:skill-standards` | Audit plugin skills against Anthropic Skill Standards — checks description length, trigger presence, example count (--format, --fix, --refresh-standards) |
| `/craft:code:test-gen` | Generate comprehensive test cases for code |

### Documentation Commands

Most of these moved to the `folio` plugin (`/craft:docs:changelog` stays in craft).

| Command | Description |
| ------- | ----------- |
| `/folio:docs:generate` | Unified router across all 9 doc generators (api, guide, help, prompt, quickstart, site, tutorial, website, workflow) |
| `/folio:docs:api` | Generate OpenAPI 3.1 specifications and interactive documentation |
| `/craft:docs:changelog` | Auto-update CHANGELOG.md based on git commits |
| `/folio:docs:demo` | Terminal recording & GIF generator with dependency management |
| `/folio:docs:guide` | Orchestrated guide generator — complete feature docs with mermaid, GIFs, refcards |
| `/folio:docs:help` | Generate comprehensive help documentation for commands |
| `/folio:docs:prompt` | Generate reusable documentation maintenance prompts |
| `/folio:docs:quickstart` | Generate a 5-minute quickstart guide for any project |
| `/folio:docs:site` | Update all website-related docs and optionally deploy |
| `/folio:docs:tutorial` | Create progressive, interactive tutorials with GIF demos and mermaid diagrams |
| `/folio:docs:website` | ADHD-friendly website enhancement — analyze and improve documentation sites |
| `/folio:docs:workflow` | Generate task-focused workflow documentation for multi-step processes |

### Orchestrate Commands

| Command | Description |
| ------- | ----------- |
| `/craft:orch:drive` | Drive an approved SPEC to completion via the native /goal turn-loop with a verify gate |
| `/craft:orch:workflow` | Execute a coded, fixed-control-flow workflow with schema-gated agents and cached replay |

### Distribution Commands

| Command | Description |
| ------- | ----------- |
| `/craft:dist:homebrew` | Complete Homebrew automation — formulas, casks, workflows, auditing, and dependency management |
| `/craft:dist:surfaces` | Read-only view of surface registry + version matrix |

### Site Commands

| Command | Description |
| ------- | ----------- |
| `/craft:site:deploy` | Build and deploy the documentation site, with context-aware pre-deploy checks |

### Smart Commands

| Command | Description |
| ------- | ----------- |
| `/craft:smart-help` | Context-aware help that suggests relevant commands based on current situation |
| `/craft:refine` | Refine a task prompt through a structured elicitation pass before running it |

## Links

- **[Full Documentation](guide/getting-started.md)**
- **[GitHub Issues](https://github.com/Data-Wise/craft/issues)**
- **[ROADMAP](https://github.com/Data-Wise/craft/blob/main/docs/archive/ROADMAP.md)**
