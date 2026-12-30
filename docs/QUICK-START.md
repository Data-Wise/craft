<!-- markdownlint-disable MD046 -->
# Quick Start

⏱️ **2 minutes** • 🟢 Beginner • ✓ 4 steps

> **TL;DR** (30 seconds)
>
> - **What:** Get craft plugin installed and verify it works
> - **Why:** Start automating your development workflow immediately
> - **How:** Install via Homebrew or the Data-Wise marketplace (`claude plugin install craft@data-wise`), then run `/craft:hub`
> - **Next:** Try `/craft:do "your first task"` to see AI routing in action

**48 commands** · **41 skills** · **2 agents** · [Documentation](https://data-wise.github.io/craft/)

Get craft running in 30 seconds.

## Install

!!! abstract "Progress: Step 1 of 4"
    Installing the plugin - takes 5 seconds

=== "Homebrew (macOS)"

    ```bash
    brew tap data-wise/tap && brew install data-wise/tap/craft
    ```

=== "GitHub Marketplace"

    ```bash
    claude plugin marketplace add Data-Wise/claude-plugins
    claude plugin install craft@data-wise
    ```

=== "Symlink (Development)"

    ```bash
    git clone https://github.com/Data-Wise/craft.git ~/projects/dev-tools/craft
    ln -s ~/projects/dev-tools/craft ~/.claude/plugins/craft
    ```

## Verify Installation

!!! abstract "Progress: Step 2 of 4"
    Verifying the installation - takes 5 seconds

```bash
/craft:hub
```

Expected output:

```
┌─────────────────────────────────────────────────────────────┐
│ /craft:hub - Command Discovery                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ 48 commands available across 10 categories                   │
│                                                             │
│ [Command listing...]                                        │
└─────────────────────────────────────────────────────────────┘
```

## First Commands

!!! abstract "Progress: Step 3 of 4"
    Trying essential commands - takes 20 seconds

### Universal Task Execution

```bash
/craft:do "add user authentication"
```

The AI routes your task to the best workflow automatically.

!!! success "Quick Win: Try It Now"
    Run `/craft:do "show me what you can do"` - the AI will analyze your project and suggest the most useful commands for your current context.

### Pre-Flight Checks

```bash
/craft:check                    # Quick validation
/craft:check --for release      # Full release audit
```

!!! tip "Pro Tip: Run Before Every Commit"
    Make `/craft:check` part of your commit workflow - it catches issues in seconds and prevents broken commits.

### Context-Aware Help

```bash
/craft:smart-help                     # Suggestions for your project
/craft:smart-help testing             # Deep dive into testing
```

### Smart Documentation

```bash
/craft:docs:update              # Smart detection → full execution
/folio:docs:sync                # Quick stale docs check (moved to folio)
/folio:docs:check               # Full validation with auto-fixes (moved to folio)
```

## Next Steps

!!! abstract "Progress: Step 4 of 4 - You're Done! 🎉"
    Choose your learning path

- **[Commands Overview](commands/overview.md)** - Explore all 48 commands
- **[Skills & Agents](skills-agents.md)** - Understand the AI system
- **[Orchestrator](guide/orchestrator.md)** - Advanced mode-aware execution
- **[Quick Reference](REFCARD.md)** - Command cheat sheet

## Common Workflows

### Documentation Workflow

```bash
# 1. Update docs from code changes
/craft:docs:update

# 2. Check for issues (requires the folio plugin)
/folio:docs:check

# 3. Deploy
/craft:site:deploy
```

### Release Workflow

```bash
# 1. Pre-release audit
/craft:check --for release

# 2. Generate changelog
/craft:docs:changelog

# 3. Git cleanup (dev/git skill — ask naturally)
# "clean up merged branches"
```

### Development Workflow

```bash
# 1. Create feature branch with worktree (dev/git skill — ask naturally)
# "create a worktree for feature-name"

# 2. Run tests in watch mode
/craft:test --watch

# 3. Lint with fix suggestions
/craft:code:lint debug
```
