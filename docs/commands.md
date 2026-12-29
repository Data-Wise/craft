# Craft Commands Reference

Complete reference for all 48 Craft commands organized by category. Craft provides intelligent automation across the full development lifecycle.

## Quick Reference

**Smart Commands:** `/craft:do`, `/craft:check`, `/craft:smart-help`, `/craft:hub`
**Dry-Run Support:** 17 of 48 commands declare a `--dry-run` preview mode
**Prompt Refinement (default-on):** `/brainstorm`, `/craft:do`, `/craft:plan`, `/craft:plan:feature`, `/craft:grill` run the `prompt-refiner` skill automatically before acting. Use `--no-refine` to skip; pass `--yes` to auto-accept the refined prompt without a confirm step.
**9 Namespaces:** arch, ci, code, dist, docs, git, orch, plan, site — plus 14 top-level commands (brainstorm, brief, check, do, finish, grill, hub, next, orch, plan, refine, restore, smart-help, test). Note: much of `git`'s prior surface (worktree, sync, recap, protect/unprotect, status, clean, branch, guard) moved to the `dev/git` skill (2026-07 v4 consolidation); `discovery-usage`, `orchestrate`, `utils`, and `workflow` are legacy pre-v4 namespace names, not current ones.

Use `/craft:hub` to discover all available commands interactively.

!!! tip "Preview Before Executing"
    17 of 48 commands declare a dry-run mode. Add `--dry-run` to preview actions before executing. See [Dry-Run Commands](#dry-run-commands) below.

## Smart Commands

### /craft:do 🔍

Universal command - AI routes to appropriate workflow.

```bash
/craft:do "add user authentication"
/craft:do "optimize database queries"
/craft:do "prepare for release"
/craft:do "add auth" --dry-run           # Preview routing plan
```

**Dry-run:** Preview which commands will be executed and estimated time.

### /craft:grill

Adversarially interrogate a plan, spec, or topic one question at a time — the convergent
counterpart to brainstorm. Codebase-first, recommended answer per question, durable decision
ledger. See [command reference](commands/grill.md) and [tutorial](tutorials/TUTORIAL-grill.md).

```bash
/craft:grill docs/specs/SPEC-auth-2026-06-22.md   # stress-test a spec
/craft:grill "add OAuth login"                     # skeleton, then grill
```

### /craft:orch 🔍

Multi-agent orchestrator with mode-aware execution.

```bash
/craft:orch "add auth" optimize    # Fast parallel
/craft:orch "prep release" release # Thorough audit
/craft:orch status                 # Agent dashboard
/craft:orch "task" --dry-run       # Preview orchestration plan
```

**Modes:** optimize (4 agents), release (comprehensive), debug (verbose)
**Dry-run:** Preview agent allocation, parallelization waves, and execution time.

### /craft:orch:drive

Drive an approved SPEC to completion via the native `/goal` turn-loop, with a real verify gate; stops at verified green and prints the PR command.

```bash
/craft:orch:drive --dry-run        # Preview the derived /goal condition + preconditions
```

**Dry-run:** Print the derived condition + dispatch plan + precondition report; zero side effects.

### /craft:check 🔍

Pre-flight validation for commits, PRs, and releases.

```bash
/craft:check                  # Quick validation
/craft:check --for commit     # Pre-commit checks
/craft:check --for release    # Full release audit
/craft:check --dry-run        # Preview validation plan
```

**Dry-run:** Preview which checks will be performed without executing them.

### /craft:smart-help

Context-aware help and suggestions.

```bash
/craft:smart-help             # Project-specific suggestions
/craft:smart-help testing     # Deep dive into testing
```

### Validator generation

`check:gen-validator` was folded into the `skills/preflight-check/` skill in the v4 consolidation — no
standalone command remains. See the skill's "Validator Generation" section.

### Other entry points

| Command | Description |
|---------|-------------|
| [`/craft:brainstorm`](commands/brainstorm.md) | Brainstorming with depth and focus modes, plus spec capture |
| [`/craft:brief`](commands/brief.md) | 3-line action block: next step, watch out for, connects to |
| [`/craft:finish`](commands/finish.md) | Session completion and context capture |
| [`/craft:hub`](commands/hub.md) | Command discovery hub |
| [`/craft:next`](commands/next.md) | Suggests one clear next task |
| [`/craft:plan`](commands/plan.md) | Planning entry point that routes to the right planning tier |
| [`/craft:plan:feature`](commands/plan/feature.md) | Plan and scope a feature with a structured breakdown |
| [`/craft:restore`](commands/restore.md) | Restore git and session context |
| [`/craft:orch:workflow`](commands/orch/workflow.md) | Run a coded, fixed-control-flow workflow with resumable replay |

## Architecture Commands (arch/)

### /craft:arch:analyze

Analyze codebase architecture with mode support.

```bash
/craft:arch:analyze
/craft:arch:analyze optimize   # Performance analysis
```

| Command | Description |
|---------|-------------|
| [`/craft:arch:diagram`](commands/arch/diagram.md) | Generate Mermaid architecture diagrams |
| [`/craft:arch:plan`](commands/arch/plan.md) | Design architecture for a new feature or refactor |
| [`/craft:arch:review`](commands/arch/review.md) | Review changes for architectural consistency |

## CI/CD Commands (ci/)

### /craft:ci:detect

Detect project type, build tools, and test frameworks.

```bash
/craft:ci:detect
```

**Detects:** Language, framework, build system, test runner, dependencies

### /craft:ci:generate

Generate GitHub Actions workflow from project detection.

```bash
/craft:ci:generate
/craft:ci:generate node
```

**Generates:** .github/workflows/ci.yml with tests, linting, build steps

### /craft:ci:status

Cross-repo CI status dashboard — see all workflow statuses in one view. Supports `--post-release` mode for downstream verification.

```bash
/craft:ci:status
/craft:ci:status --json
/craft:ci:status --repo craft
/craft:ci:status --post-release
```

**See:** [Command Reference](commands/ci/status.md)

### /craft:ci:triage

Triage a failing or stuck CI check — classify it as diff-caused, pre-existing, or an infra flake, and recommend *fix*, *re-run*, or *`--admin`* with `file:line` evidence.

```bash
/craft:ci:triage
/craft:ci:triage 153
/craft:ci:triage --json
```

### /craft:ci:watch

Poll a CI run to completion, then route the next action — suggest a merge when green, or hand off to `/craft:ci:triage` when red. Supports `--bg` for a copy-paste background poll.

```bash
/craft:ci:watch #154
/craft:ci:watch --bg
/craft:ci:watch --json
```

### /craft:ci:validate

Validate existing CI workflow against project configuration.

```bash
/craft:ci:validate
```

### Other CI commands

| Command | Description |
|---------|-------------|
| [`/craft:ci:fix`](commands/ci/fix.md) | Diagnose and fix common CI failures |
| [`/craft:ci:local`](commands/ci/local.md) | Run CI checks locally before pushing |

## Code Quality Commands (code/)

### /craft:code:lint

Code style and quality checks with mode support.

```bash
/craft:code:lint              # Quick check
/craft:code:lint debug        # Verbose with suggestions
```

### Other code commands

| Command | Description |
|---------|-------------|
| [`/craft:code:command-audit`](commands/code/command-audit.md) | Validate command frontmatter and report a health score |
| [`/craft:code:debug`](commands/code/debug.md) | Help diagnose and fix bugs |
| [`/craft:code:demo`](commands/code/demo.md) | Create working code demonstrations |
| [`/craft:code:deps-audit`](commands/code/deps-audit.md) | Check dependencies for known vulnerabilities |
| [`/craft:code:deps-check`](commands/code/deps-check.md) | Find outdated, missing, or unused dependencies |
| [`/craft:code:docs-check`](commands/code/docs-check.md) | Documentation and website check before deployment |
| [`/craft:code:fewer-prompts`](commands/code/fewer-prompts.md) | Install a curated read-only Bash allowlist |
| [`/craft:code:refactor`](commands/code/refactor.md) | Improve structure without changing behavior |
| [`/craft:code:release`](commands/code/release.md) | Guide the release process |
| [`/craft:code:release-watch`](commands/code/release-watch.md) | Track Claude Code and Desktop releases for plugin-relevant changes |
| [`/craft:code:skill-standards`](commands/code/skill-standards.md) | Audit skills against Anthropic authoring standards |

`/craft:code:test-gen` is described under [Test Commands](#test-commands-test).

## Distribution Commands (dist/)

### curl-based installers (moved to the `dist-extras` skill, v4 consolidation)

> The former `curl-install` command no longer exists. Ask naturally
> ("generate an install script", "curl install") — the `dist-extras` skill
> covers curl-based GitHub-release installers. See
> [`skills/distribution/dist-extras/SKILL.md`](https://github.com/Data-Wise/craft/blob/dev/skills/distribution/dist-extras/SKILL.md).

**Generates:** install.sh with release detection, platform support

### /craft:dist:homebrew

Homebrew automation: formulas, casks, release workflows, audits, and dependency graphs. See the [command reference](commands/dist/homebrew.md).

```bash
/craft:dist:homebrew setup     # Full setup wizard
/craft:dist:homebrew audit     # Validate a formula or cask
```

### /craft:dist:surfaces

Read-only view of the multi-surface release registry — verify gate states and inspect the plugin × surface version matrix.

```bash
/craft:dist:surfaces           # verify + full matrix
/craft:dist:surfaces --json    # live surface matrix as JSON
```

**Shows:** Code / Cowork / Desktop surface gate states; exits 1 on BLOCK mismatch

## Documentation Commands (docs/)

2 commands for documentation updates and changelog automation. The 15 folio docs commands below are
kept as migration pointers — documentation generation, validation, and site management moved to
the [folio plugin](MIGRATION-v4.md) in v4.

| Command | Description | Help |
|---------|-------------|------|
| `/folio:docs:generate` | Unified router across all 9 doc generators | (moved to folio) |
| `/craft:docs:update` | Smart full-cycle documentation generator | [Ref](commands/docs/update.md) |
| `/folio:docs:sync` | Change detection and classification | (moved to folio) |
| `/folio:docs:check` | Documentation health check with auto-fix | (moved to folio) |
| `/folio:docs:lint` | Markdown quality validation with auto-fix | (moved to folio) |
| `/craft:docs:changelog` | Auto-update CHANGELOG from commits | [Ref](commands/docs/changelog.md) |
| Navigation updates (ask "update nav") | Update mkdocs.yml navigation | folio's `nav-sync` skill |
| `/folio:docs:guide` | Feature guide + demo + refcard generator | (moved to folio) |
| `/folio:docs:tutorial` | Interactive tutorial generator | (moved to folio) |
| `/folio:docs:workflow` | Workflow documentation generator | (moved to folio) |
| `/folio:docs:demo` | Terminal recording and GIF generator | (moved to folio) |
| `/folio:docs:mermaid` | Mermaid diagram templates and NL creation | (moved to folio) |
| `/folio:docs:website` | ADHD-friendly website enhancement | (moved to folio) |
| `/folio:docs:api` | OpenAPI/Swagger documentation | (moved to folio) |
| `/folio:docs:help` | Help page generator | (moved to folio) |
| `/folio:docs:prompt` | Generate reusable maintenance prompts | (moved to folio) |
| `/folio:docs:quickstart` | Quick start guide generator | (moved to folio) |
| `/folio:docs:site` | Site-wide documentation updates | (moved to folio) |
| CLAUDE.md management (init/edit/sync) | folded into a skill in the v4 consolidation | `skills/docs/claude-md/` |

```bash
/craft:docs:update              # Full-cycle doc generation
/folio:docs:lint --fix          # Auto-fix markdown issues
/folio:docs:mermaid "show the release pipeline"  # NL diagram
/folio:docs:check               # Health check with auto-fix
```

## Git Commands (git/)

### /craft:git:issue-check

Check whether an open GitHub issue's premise still holds against current code, before implementing the fix it asks for. Read-only: it never edits or comments on the issue.

```bash
/craft:git:issue-check 199
```

**See:** [Command Reference](commands/git/issue-check.md)

This is the only `/craft:git:*` slash command. The rest — worktree, clean,
protect, unprotect, guard, protect-baseline, status, and branch — were folded
into the `dev/git` skill in the 2026-07 v4 consolidation. Ask
naturally ("create a worktree for feature-x", "clean up merged branches",
"protect this branch", "unprotect for a merge conflict", "manage guards",
"apply baseline protection to this repo", "show git status") or see
[`skills/dev/git/SKILL.md`](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/SKILL.md)
directly. See also [`docs/reference/REFCARD-GIT-WORKTREE.md`](reference/REFCARD-GIT-WORKTREE.md)
for a worktree-focused quick reference.

## Test Commands (test/)

### /craft:test

Unified test runner with category filtering and modes.

```bash
/craft:test                       # Quick tests (default mode)
/craft:test unit                  # Unit tests only
/craft:test release               # Full suite with coverage
/craft:test --coverage            # Coverage report
/craft:test --watch               # Watch mode
```

### /craft:code:test-gen

Generate test cases for existing code. (Renamed from the old `test:gen` in the v4 consolidation.)

```bash
/craft:code:test-gen
```

### Test templates — removed (v4 consolidation)

The `test:template` command was dropped in the v4 consolidation; there is no replacement command or skill for Jinja2 template management.

## Prompt Refinement

### /craft:refine

Prompt optimizer — improve and refine prompts interactively.

```bash
/craft:refine "my prompt text"
```

## Site Commands (site/)

### /craft:site:deploy

Deploy a documentation site (MkDocs, Quarto, or pkgdown) to GitHub Pages.

```bash
/craft:site:deploy             # Deploy
/craft:site:deploy --dry-run   # Preview without pushing
```

**See:** [Command Reference](commands/site/deploy.md). Site creation, themes, and framework choice are covered by folio's `site-lifecycle` skill.

## Mode System

`/craft:arch:analyze`, `/craft:code:lint`, `/craft:test`, and `/craft:orch` take 4 execution modes. `/craft:check` takes only `default` and `thorough`. Typical time budgets:

| Mode | Time | Use Case |
|------|------|----------|
| **default** | <10s | Quick checks |
| **debug** | <120s | Verbose output |
| **optimize** | <180s | Parallel execution |
| **release** | <300s | Comprehensive audit |

**Usage:**

```bash
/craft:code:lint debug
/craft:test release
/craft:arch:analyze optimize
```

## Category Breakdown

- **Top-level (14):** brainstorm, brief, check, do, finish, grill, hub, next, orch, plan, refine, restore, smart-help, test
- **Architecture (4):** analyze, diagram, plan, review
- **CI/CD (8):** detect, fix, generate, local, status, triage, validate, watch
- **Code (13):** command-audit, debug, demo, deps-audit, deps-check, docs-check, fewer-prompts, lint, refactor, release, release-watch, skill-standards, test-gen
- **Distribution (2):** homebrew, surfaces (PyPI, curl installers, and marketplace are in the `dist-extras` skill)
- **Documentation (2):** changelog, update (the rest moved to folio)
- **Git (1):** issue-check (the rest is in the `dev/git` skill)
- **Orchestration (2):** drive, workflow
- **Planning (1):** feature
- **Site (1):** deploy

## Dry-Run Commands

17 of 48 commands declare a `--dry-run` preview mode (most also accept `-n`). `ci:fix` and the `cask` and `update-resources` subcommands of `dist:homebrew` accept `--dry-run` too.

### Smart Commands

- `check` - Preview validation plan
- `do` - Preview routing plan
- `orch` - Preview orchestration plan
- `orch:drive` - Preview the derived condition and preconditions
- `orch:workflow` - Preview a coded workflow
- `plan` - Preview planning route
- `test` - Preview test execution plan (mode-aware)

### CI/CD Commands

- `ci:detect` - Preview project type detection
- `ci:generate` - Preview workflow generation
- `ci:local` - Preview local CI checks (6 checks)
- `ci:validate` - Preview CI validation

### Code Commands

- `code:deps-audit` - Preview security vulnerability scanning
- `code:fewer-prompts` - Preview the allowlist changes
- `code:lint` - Preview linting plan (mode-aware)

### Documentation and Site Commands

- `docs:changelog` - Preview changelog generation
- `docs:update` - Preview documentation updates
- `site:deploy` - Preview GitHub Pages deployment

**Example usage:**

```bash
/craft:code:lint release -n          # Preview comprehensive linting
/craft:site:deploy --dry-run         # Preview a deployment
```

## See Also

- **[Skills & Agents Guide](skills-agents.md)** - 41 skills, 2 agents
- **[Architecture Guide](architecture.md)** - How Craft works
- **[Orchestrator Guide](orchestrator.md)** - Multi-agent coordination
- **[Mode System](skills-agents.md#mode-aware-behavior)** - Mode system (default/debug/optimize/release)
