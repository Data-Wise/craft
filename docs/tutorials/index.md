# Craft Tutorials

> Step-by-step tutorials organized by topic. Start with [Your First 10 Minutes](TUTORIAL-first-10-minutes.md) if you're new.

---

## Getting Started

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [Your First 10 Minutes](TUTORIAL-first-10-minutes.md) | 10 min | Craft essentials — install, run commands, understand output |
| [Pre-Flight Checks](check-tutorial-beginner.md) | 10 min | Validate code before commits with `/craft:check` |
| [Smart Routing](smart-routing-tutorial.md) | 15 min | AI-powered task routing with `/craft:do` |

## Git & Branching

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [Git Worktree Setup](TUTORIAL-worktree-setup.md) | 15 min | Parallel development with worktrees via the `dev/git` skill |
| [Branch Guard Setup](TUTORIAL-branch-guard-setup.md) | 5 min | Teaching-first branch protection for safe git operations |
| [Version Sync Setup](TUTORIAL-version-sync-setup.md) | 10 min | Version drift protection with an on-demand script and a pre-commit hook |

## Testing

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [Testing Quickstart](testing-quickstart.md) | 15 min | Unified test system — `/craft:test`, markers, generation |

## Documentation

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [CLAUDE.md Workflows](claude-md-workflows.md) | 20 min | Create, maintain, audit, and sync CLAUDE.md files (layered architecture) |
| [Interactive Docs Update](interactive-docs-update-tutorial.md) | 15 min | Interactive documentation update workflow |
| [Post-Merge Pipeline](TUTORIAL-post-merge-pipeline.md) | 10 min | Auto-update docs after PR merges with `--post-merge` |
| [CRAFT-001 Emoji Spacing](TUTORIAL-craft-001-emoji-spacing.md) | 5 min | Fix emoji-attribute spacing that breaks MkDocs rendering |

## Orchestration & Workflow

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [Interactive Orchestration](interactive-orchestration.md) | 20 min | Plan confirmation, wave checkpoints, and mode selection |
| [Orchestrator Modes Compared](orchestrator-modes-compared.md) | 20-30 min | Same task in 4 modes — performance metrics and decision guidance |
| [Orchestrate Drive](TUTORIAL-orch-drive.md) | 15 min | Spec → autonomous /goal loop → verified-green PR handoff |
| [Orchestrate Workflow](TUTORIAL-orch-workflow.md) | 15 min | Coded fixed-control-flow workflows with schema-gated agents |
| [Brainstorm Power User](TUTORIAL-brainstorm-power-user.md) | 20 min | Advanced brainstorming patterns and expert workflows |
| [Refine Flag](TUTORIAL-refine-flag.md) | 10 min | Sharpen a vague prompt before any command runs (`--refine`) |
| [Insights-Driven Workflow](TUTORIAL-insights-workflow.md) | 15 min | Session insights, friction prevention, guard tuning, CI monitoring |
| [Plan Feature](TUTORIAL-plan-feature.md) | 10 min | Turn a feature idea into a scoped, estimated task breakdown |

## Release & Distribution

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [Release Pipeline](TUTORIAL-release-pipeline.md) | 10 min | End-to-end release from version bump to Homebrew |
| [Homebrew Setup](TUTORIAL-homebrew-setup.md) | 15 min | Automated Homebrew distribution for your project |
| [Homebrew Gates](TUTORIAL-homebrew-gates.md) | — | Homebrew release gates |
| [dist:homebrew](TUTORIAL-dist-homebrew.md) | — | Homebrew distribution automation |
| [dist:surfaces](TUTORIAL-dist-surfaces.md) | 15 min | Propagate a release to several surfaces |
| [Badge Workflow](TUTORIAL-badge-workflow.md) | 15-20 min | Badge management for CI, coverage, and version display |

## Guards & Repo Protection

| Tutorial | What You'll Learn |
|----------|-------------------|
| [Protect a New Repo](TUTORIAL-protect-new-repo.md) | Set up branch protection on a new repo |
| [Guard Suite](TUTORIAL-guard-suite.md) | How craft's guards work together |
| [Guard Management](TUTORIAL-git-guard.md) | Inspect and manage craft guards |

## Planning & Session Workflow

| Tutorial | What You'll Learn |
|----------|-------------------|
| [Grill](TUTORIAL-grill.md) | Interrogate a plan with `/craft:grill` |
| [Workflow Brief](TUTORIAL-workflow-brief.md) | Get a session summary with `/craft:brief` |
| [Finish Optimization](TUTORIAL-done-optimization.md) | Wrap a session with memory optimization and settings sync |
| [Insights Hook Setup](TUTORIAL-insights-setup.md) | Set up the insights SessionEnd hook |
| [Smart Help](TUTORIAL-smart-help.md) | Context-aware help with `/craft:smart-help` |

## Architecture

| Tutorial | What You'll Learn |
|----------|-------------------|
| [arch:analyze](TUTORIAL-arch-analyze.md) | Analyze a codebase's architecture |
| [arch:plan](TUTORIAL-arch-plan.md) | Plan the architecture of a new feature |

## CI

| Tutorial | What You'll Learn |
|----------|-------------------|
| [ci:detect](TUTORIAL-ci-detect.md) | Detect a project's CI requirements |
| [ci:generate](TUTORIAL-ci-generate.md) | Generate a GitHub Actions workflow |
| [ci:local](TUTORIAL-ci-local.md) | Run CI checks locally |
| [ci:status](TUTORIAL-ci-status.md) | See CI status in one dashboard |
| [ci:triage](TUTORIAL-ci-triage.md) | Diagnose a failing CI check |
| [ci:validate](TUTORIAL-ci-validate.md) | Validate an existing CI workflow |
| [ci:watch](TUTORIAL-ci-watch.md) | Poll a CI run to completion |

## Code, Docs & Git Commands

| Tutorial | What You'll Learn |
|----------|-------------------|
| [code:command-audit](TUTORIAL-code-command-audit.md) | Validate command frontmatter |
| [code:deps-audit](TUTORIAL-code-deps-audit.md) | Audit dependencies for security issues |
| [code:fewer-prompts](TUTORIAL-code-fewer-prompts.md) | Build a Bash allowlist in one pass |
| [code:lint](TUTORIAL-code-lint.md) | Check code style and quality |
| [code:release-watch](TUTORIAL-code-release-watch.md) | Track Claude Code releases |
| [Release Watch v2](TUTORIAL-release-watch-v2.md) | Track Claude Code and Desktop releases in one report |
| [code:skill-standards](TUTORIAL-code-skill-standards.md) | Audit skill quality |
| [Command and Skill Token Efficiency](TUTORIAL-command-skill-token-efficiency.md) | Keep commands lean |
| [docs:changelog](TUTORIAL-docs-changelog.md) | Update CHANGELOG.md automatically |
| [git:issue-check](TUTORIAL-git-issue-check.md) | Check an issue's premise before fixing it |
| [site:deploy](TUTORIAL-site-deploy.md) | Deploy docs to GitHub Pages |

## Infrastructure

| Tutorial | Time | What You'll Learn |
|----------|------|-------------------|
| [Dependency Management](dependency-management-getting-started.md) | 10 min | Check, install, and manage tool dependencies |
| [Formatting Migration](TUTORIAL-formatting-migration.md) | 15 min | Migrate scripts to the shared formatting library |

## Plugin Cheat Sheets

| Tutorial | What You'll Learn |
|----------|-------------------|
| [ADHD Mode](TUTORIAL-adhd-mode-plugin.md) | ADHD Mode plugin reference |
| [Agent Skills](TUTORIAL-agent-skills-plugin.md) | Agent Skills plugin reference |
| [Claude HUD](TUTORIAL-claude-hud-plugin.md) | Claude HUD plugin reference |
| [Codex Delegation](TUTORIAL-codex-plugin.md) | Codex delegation plugin for Claude |
| [Dropbox](TUTORIAL-dropbox-plugin.md) | Dropbox plugin reference |
| [OpenCode MCP Bridge](TUTORIAL-opencode-mcp-plugin.md) | OpenCode MCP bridge reference |
| [OpenCode Plugins](TUTORIAL-opencode-plugins.md) | OpenCode plugins tutorial and cheat sheet |
| [Remember](TUTORIAL-remember-plugin.md) | Remember plugin reference |
| [Security Guidance](TUTORIAL-security-guidance-plugin.md) | Security Guidance plugin reference |
| [Token Optimizer](TUTORIAL-token-optimizer-plugin.md) | Token Optimizer plugin reference |

## What's New

| Tutorial | Version | What You'll Learn |
|----------|---------|-------------------|
| [Craft 2.1 Enhancements](TUTORIAL-claude-code-2.1-enhancements.md) | v2.1.0 | Smart routing, interactive modes, workflow improvements |

---

**Last Updated**: 2026-02-19
