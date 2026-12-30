---
title: "Recipe: Use Interactive Orchestration"
description: "Run complex multi-step tasks with mode selection and wave checkpoints"
category: "cookbook"
level: "intermediate"
time_estimate: "5-7 minutes"
related:
  - ../../commands/orch.md
  - ../../tutorials/interactive-orchestration.md
  - ../../reference/REFCARD-INTERACTIVE-COMMANDS.md
---

# Recipe: Use Interactive Orchestration

**Time:** 5-7 minutes
**Level:** Intermediate
**Prerequisites:** Complex task requiring multiple steps or agents
**NEW:** v2.9.0 - Interactive mode selection and wave checkpoints

## Problem

I have a complex task that requires multiple steps, different specialized agents, or coordination across several files. I want to run it with visibility and control over the execution.

## Solution

1. **Start orchestration with task description**

   ```bash
   /craft:orch "add user authentication with JWT, update docs, and add tests"
   ```

   **What happens (v2.9.0 "Show Steps First" pattern):**

   ```text
   ## TASK ANALYSIS

   **Request**: Add JWT authentication with docs and tests
   **Complexity**: complex
   **Mode**: default (2 agents max)
   **Estimated subtasks**: 4
   **Delegation strategy**: hybrid
   ```

   If the task is ambiguous, you first get a couple of short clarifying questions. Pass `--no-clarify` to skip them.

2. **Choose orchestration mode (v2.9.0)**

   If you did not name a mode, you'll be asked "Which orchestration mode should I use?":

   | Mode | Max agents | Best for |
   |------|------------|----------|
   | **Default (Recommended)** | 2 | Most tasks: balanced speed and oversight |
   | **Debug** | 1 (sequential) | Troubleshooting, with verbose output |
   | **Optimize** | 4 | Speed-critical work that runs in parallel |
   | **Release** | 4 | Pre-release validation with a full audit trail |

3. **Review execution plan**

   After selecting mode, you'll see:

   ```text
   | # | Task                      | Agent  | Wave | Dependencies |
   |---|---------------------------|--------|------|--------------|
   | 1 | Design JWT auth flow      | arch-1 | 1    | none         |
   | 2 | Implement JWT auth        | code-1 | 2    | 1            |
   | 3 | Add auth tests            | test-1 | 3    | 2            |
   | 4 | Update auth documentation | doc-1  | 3    | 2            |
   ```

4. **Confirm or adjust**

   You're asked "Proceed with this orchestration plan?":
   - **Yes - Start Wave 1** - Begin executing the plan
   - **Modify steps** - Adjust the task breakdown first
   - **Change mode** - Switch to a different execution mode
   - **Cancel** - Stop without spawning agents

5. **Monitor execution with checkpoints (v2.9.0)**

   Progress is shown after each wave. In default mode you're asked before each new wave starts, so you can review the results first.

   While it runs, you can say `status`, `timeline`, `compress`, `abort`, or `continue`.

6. **Review final results**

   When all waves are done:

   1. Review the changed files with `git diff`
   2. Run `/craft:check thorough`
   3. Commit the changes

## Explanation

### Interactive Mode Selection (v2.9.0)

When you don't name a mode, the orchestrator asks you to choose one. The modes differ in how many agents run at once and how often you're asked to confirm:

| Mode | Max agents | Checkpoints | Agent output |
|------|------------|-------------|--------------|
| `default` | 2 | Per wave | Summary |
| `debug` | 1 (sequential) | Every step | Full output |
| `optimize` | 4 | Wave end only | Summary |
| `release` | 4 | Every step | Full output and diffs |

In every mode, tasks that don't depend on each other are grouped into the same wave. A wave starts only after the tasks it depends on are done.

### Wave Checkpoints (v2.9.0)

After each wave completes:

1. **Shows results** from all agents in that wave
2. **Asks for confirmation** before continuing
3. **Allows adjustments** if issues found
4. **Provides context** for decision-making

Benefits:

- Catch problems early before they cascade
- Review intermediate results
- Adjust plan based on actual outcomes
- ADHD-friendly: natural break points in long tasks

## Variations

- **Quick orchestration without mode selection:**

  ```bash
  /craft:orch "simple task" default
  ```

  Skips the mode question; you still confirm the plan

- **Preview plan without executing:**

  ```bash
  /craft:orch "task" --dry-run
  ```

  Shows the execution plan but doesn't run it

- **Use with /craft:do for automatic mode selection:**

  ```bash
  /craft:do "complex multi-step task"
  ```

  If complexity score is 8-10, automatically routes to orchestrator

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Mode selection not showing" | It only appears when you don't pass a mode |
| "Wave checkpoint hangs" | One agent may be waiting for input; say `status` to see the agent dashboard |
| "Want to switch modes mid-execution" | Say `abort`, then restart with a different mode |
| "Checkpoint shows errors" | Review the agent output and fix the issue before continuing |
| "Too many confirmation prompts" | Pass the mode after the task (`/craft:orch "task" optimize`) to skip mode selection, or `--yes` to accept every recommended answer |
| "Need to see what mode will do" | Use --dry-run first to preview execution plan |

## When to Use Each Mode

### Use **default** mode when

- You're not sure which mode fits
- You want a checkpoint between waves
- Example: "Add a feature with tests and docs"

### Use **debug** mode when

- Something is failing and you want to see every step
- You want one agent at a time with verbose output
- Example: "Debug the login redirect loop"

### Use **optimize** mode when

- There are several independent subtasks
- Speed matters more than step-by-step review
- Example: "Update 5 documentation files"

### Use **release** mode when

- You're validating a release
- You want a full audit trail and a check at every step
- Example: "Prep the release"

## Example Workflows

### Example 1: Documentation Update (optimize mode)

```bash
/craft:orch "update all tutorials for the new flags" optimize

# Up to 4 agents update independent files in parallel
# You're asked before each new wave
```

### Example 2: Feature Implementation (default mode)

```bash
/craft:orch "add OAuth2 authentication to API"

# Choose mode: Default
# Review the plan, then choose "Yes - Start Wave 1"
# Review the results between waves
```

### Example 3: Release Prep (release mode)

```bash
/craft:orch "prep release" release

# Checkpoint at every step, with full output and diffs
```

## Related

- [Orchestrate Command](../../commands/orch.md) — Full command reference
- [Interactive Orchestration Tutorial](../../tutorials/interactive-orchestration.md) — Complete guide
- [Interactive Commands Reference](../../reference/REFCARD-INTERACTIVE-COMMANDS.md) — Quick reference
- [Do Command](../../commands/do.md) — Automatic routing to orchestrator
