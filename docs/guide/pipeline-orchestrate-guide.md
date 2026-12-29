# Orchestrate Pipeline Guide (v2.21.0+, grill added v2.43.0)

> **TL;DR**: divergent (`brainstorm`) generates options; convergent (`grill`) interrogates a spec/plan until every branch is resolved; `/craft:plan` turns the locked result into a worktree; `/craft:orch` (or a background-dispatch agent) implements it. Four commands, one direction.

## Overview

The full workflow connecting an idea to a merged PR:

```text
brainstorm → spec → [grill] → ORCHESTRATE → worktree → implement → PR
```

`grill` is the step most likely to be skipped by habit — it's optional for well-scoped, low-ambiguity work, but load-bearing for anything with unresolved judgment calls (see "When to grill" below). Skipping it doesn't block the pipeline; it just means `/craft:plan` inherits whatever ambiguity the spec still has.

| Feature | Type | Purpose |
|---------|------|---------|
| `/craft:brainstorm` | Command | **Divergent** — generates options, captures a SPEC |
| `/craft:grill` | Command | **Convergent** — interrogates a spec/plan/topic one question at a time until every branch is resolved; captures a `GRILL-*.md` ledger |
| `/craft:plan` | Command | Spec → ORCHESTRATE → worktree pipeline |
| `/craft:orch:workflow` | Command | Coded fixed-control-flow program → schema-gated, resumable ([guide](../commands/orch/workflow.md)) |
| `brainstorm-insights` | Skill (ask naturally, not a slash command) | Session friction reports from facets data |
| Brainstorm handoff | Enhancement | Offer `/craft:plan` after spec capture |
| Worktree Types | Documentation | Consistent 4-type taxonomy everywhere |

---

## `/craft:grill` — Interrogate Before Building

**Convergent counterpart to brainstorm.** Where brainstorm expands the option space and ends in a captured SPEC, grill takes that SPEC (or a bare plan, ORCHESTRATE file, or diff) and stress-tests it one question at a time — `AskUserQuestion` calls, not the batched menus brainstorm uses — until every branch of the design is resolved or explicitly deferred.

**When to grill:**

| Situation | Grill first? |
|---|---|
| Spec has open judgment calls (naming, scope boundary, which of 2+ approaches) | Yes — resolve them here, not mid-implementation |
| Spec will be handed to an unattended/background agent that can't pause to ask | Yes — background agents are one-shot; unresolved ambiguity becomes a guess |
| Small, well-scoped, single clear approach | Optional — `/craft:plan` works directly from the SPEC |
| Bug fix, mechanical refactor | Skip — no design space to interrogate |

**Output:** `docs/specs/GRILL-<topic>-<date>.md` — its own file, never rewriting the brainstorm SPEC's body (only an idempotent one-line back-link is added to the SPEC). Contains a Decision Ledger (each resolved branch, with reasoning) and an Open Questions section for anything explicitly deferred.

**Handoff:** one-directional, same as brainstorm — `grill` never executes. It hands the locked `GRILL-*.md` forward to `/craft:plan`, which finds it by topic and routes to the `plan-orchestrator` skill.

```bash
# After brainstorm captures a SPEC with unresolved design questions
/craft:grill docs/specs/SPEC-auth-2026-02-15.md

# Bare topic, no SPEC yet (grill sketches a skeleton first, then interrogates it)
/craft:grill "should we split the auth module into two services"
```

---

## New Commands

### `/craft:plan` — Spec to Worktree Pipeline

> The canonical behavior lives in the `plan-orchestrator` skill
> (`skills/orchestration/plan-orchestrator/SKILL.md` in the repo — not part of this site's nav).
> The dedicated `/craft:orch:plan` shim was removed in the v4 command consolidation
> (2026-07) — `/craft:plan` (the universal planning router) now routes spec-driven
> work to this same skill mode. The flow below still describes the behavior accurately.

Discovers specs, parses phases, generates ORCHESTRATE files, and creates worktrees — all in one flow.

**When to use:** After brainstorming produces a spec, or when you have a spec and want to start implementation.

```bash
# Interactive: scan for specs and choose
/craft:plan

# Direct: specify spec path
/craft:plan docs/specs/SPEC-auth-2026-02-15.md

# ORCHESTRATE only (no worktree): choose "ORCHESTRATE-only" when asked to confirm the plan
/craft:plan docs/specs/SPEC-auth.md
```

To run the plan from this session instead of a new one, ask in plain words: "dispatch it to a background agent". This is the `plan-orchestrator` skill's `orchestrate-dispatch` output.

**8-Step Execution:**

```mermaid
flowchart TD
    Start(["/craft:plan"]) --> D["Step 1: Discover Specs"]
    D --> D1{Specs found?}
    D1 -->|Yes| Choose[User picks spec]
    D1 -->|No brainstorms| Err[Suggest /craft:brainstorm first]

    Choose --> Parse["Step 2: Parse Spec"]
    Parse --> P1[Extract phases, tasks, criteria]

    P1 --> Cross["Step 3: Cross-Repo Detection"]
    Cross --> C1{Multi-repo paths found?}
    C1 -->|Yes| Paired[Plan paired worktrees]
    C1 -->|No| Single[Single repo]

    Paired --> Confirm["Step 4: Confirm Plan"]
    Single --> Confirm

    Confirm --> Gen["Step 5: Generate ORCHESTRATE"]
    Gen --> WT{Step 6: Create Worktree?}
    WT -->|Yes| Create[git worktree add]
    WT -->|No| Skip[Save to current dir]

    Create --> Track["Step 7: Update .STATUS"]
    Skip --> Track
    Track --> Done([Step 8: Summary + next steps])

    style Start fill:#4A90D9,color:#fff
    style Done fill:#27AE60,color:#fff
    style Err fill:#E74C3C,color:#fff
```

**Generated ORCHESTRATE files include:**

- Phase overview with effort estimates
- Per-phase task checklists
- Friction Prevention section
- Acceptance criteria from the spec
- Commit strategy
- Verification commands (auto-detected from project type)
- Session instructions for starting work

#### `orchestrate-dispatch` vs. STOP-new-session — when to use which

Both modes give you the same self-containment guarantee (a durable `ORCHESTRATE-<topic>.md` that's
complete enough to execute standalone). They differ in **who executes it and from where**:

| | STOP-new-session (`orchestrate-worktree` / `orchestrate-only`) | `orchestrate-dispatch` |
|---|---|---|
| Execution | Fresh human session, `cd` into worktree, new `claude` process | Background `Agent` call, dispatched from the live planning session |
| Token cost | Higher — new session cold-starts (reloads CLAUDE.md, system prompt) | Lower — no cold start, reuses the planning session's already-loaded context |
| Attention cost | Higher — you personally open/babysit a new terminal per feature | Lower — background agent notifies on completion, no babysitting |
| Safety guarantee | Structural — a new session *cannot* depend on live-conversation-only context | Same guarantee, but requires the extra mechanisms below since a background agent can't pause to ask |
| Traceability | Durable ORCHESTRATE file | Same durable file, plus the dispatching session's own review-gate re-check |
| Extra safety machinery | None needed | Confirm-before-dispatch gate, concurrency cap, failure/hang detection, resumability |

**Use `orchestrate-dispatch` when:** you're actively planning multiple independent features in one
session and want to fan work out without paying the token/attention cost of N cold-started
sessions — the pattern this mode formalizes (see the plan-orchestrator skill's `orchestrate-dispatch`
subsection for the full mechanics: confirm gate, self-containment prompt, concurrency cap, hang
detection, resumability).

**Use STOP-new-session when:** you want the strongest possible safety guarantee (a session that
structurally cannot leak live-conversation context), you're not actively multi-tasking across
features, or the spec is complex/high-ambiguity enough that a human should be present to steer it
interactively rather than dispatching it unattended.

---

### `brainstorm-insights` skill — Session Insights Report

Aggregates session data from `~/.claude/usage-data/facets/` to identify friction patterns and suggest improvements. Ask naturally — not a slash command (2026-07 v4 consolidation).

**When to use:** Periodically to review usage patterns, or before creating ORCHESTRATE files.

```bash
# Default: terminal report, last 30 days
ask "generate insights report"

# HTML report for sharing
ask "generate insights report as html"

# Last 7 days, specific project
ask "generate insights report for the last 7 days for project craft"
```

**Report includes:**

- Session count and date range
- Goal categories (feature dev, bug fix, docs, etc.)
- Friction patterns with counts and types
- Top friction details
- Outcome distribution (success/partial/abandoned)
- CLAUDE.md suggestions with priority levels

**Friction Type Mapping:**

| Friction Type | Guardrail Rule |
|--------------|----------------|
| `wrong_approach` | Verify CWD is the worktree before starting |
| `context_loss` | Read ORCHESTRATE file on session start |
| `tool_misuse` | Use /craft:do for routing, not manual commands |
| `test_failure` | Run tests after each phase, not just at the end |
| `dependency_issue` | Check package versions match before implementing |
| `config_drift` | Run validate-counts after structural changes |

---

## Brainstorm Enhancements

### Handoff to `/craft:plan` (after spec capture)

After brainstorming captures a spec, it offers to hand off to the `plan-orchestrator` skill (`/craft:plan <spec-path>`). At the confirmation you choose:

1. **ORCHESTRATE + worktree** — Full pipeline: generate ORCHESTRATE file and create worktree
2. **ORCHESTRATE only** — Generate the file without a worktree
3. **Modify** — Change the plan first
4. **Cancel** — Keep the spec, orchestrate later

This connects the brainstorm output directly to the implementation workflow.

---

## Worktree Types

A consistent 4-type taxonomy used across all documentation:

| Type | Created By | Lifetime | Branch Pattern | ORCHESTRATE |
|------|-----------|----------|---------------|-------------|
| **Manual** | `dev/git` skill (ask "create a worktree") | Long-lived | `feature/*` | Optional |
| **Pipeline** | `/craft:plan` or brainstorm | Long-lived | `feature/*` | Always |
| **Swarm** | `/craft:orch --swarm` | Short-lived | `swarm-*` | Reads existing |
| **Cross-Repo** | Pipeline (multi-repo spec) | Long-lived | `feature/*` (same name) | Scoped per-repo |

**Decision guide:**

| Scenario | Use |
|----------|-----|
| Quick fix, single file | Manual worktree |
| Feature with spec and phases | Pipeline worktree |
| Parallel implementation, file conflicts | Swarm worktrees |
| Changes spanning multiple repos | Cross-repo worktrees |

---

## Insights Lifecycle

The full flow from sessions to workflow improvements:

```mermaid
flowchart TD
    S[Sessions] --> F[Facets Data]
    F --> I["brainstorm-insights skill"]
    I --> R1[CLAUDE.md Rules]
    I --> R2[ORCHESTRATE Friction Prevention]
    R1 --> B[Better Sessions]
    R2 --> B
    B --> S
```

---

## Suggested Workflows

### Workflow 1: Full Pipeline (Brainstorm to PR)

```bash
# 1. Brainstorm the feature
/craft:brainstorm "add user authentication"

# 2. Save as spec (prompted automatically)
# → Saves to docs/specs/SPEC-auth-2026-02-15.md

# 3. Grill it if design questions remain (skip for well-scoped specs)
/craft:grill docs/specs/SPEC-auth-2026-02-15.md
# → Saves to docs/specs/GRILL-auth-2026-02-15.md, back-linked from the SPEC

# 4. Create orchestration (offered after spec capture, or run it directly)
/craft:plan docs/specs/SPEC-auth-2026-02-15.md
# → Generates ORCHESTRATE-auth.md + creates worktree
# → /craft:plan checks for a GRILL file first; if there is none, it offers /craft:grill

# 5. Start implementation
cd ~/.git-worktrees/craft/feature-auth
claude
# → "Read ORCHESTRATE-auth.md and start Phase 1"
```

### Workflow 2: From Existing Spec

```bash
# Already have a spec, no open design questions? Go directly to orchestration
/craft:plan docs/specs/SPEC-dashboard.md

# Spec has unresolved judgment calls? Grill first
/craft:grill docs/specs/SPEC-dashboard.md
/craft:plan docs/specs/SPEC-dashboard.md
```

### Workflow 3: Insights-Driven Planning

```bash
# 1. Check friction patterns
ask "generate insights report for project craft"

# 2. Create ORCHESTRATE, then ask for the matching guardrails
/craft:plan docs/specs/SPEC-feature.md
# → Add rules from the friction type mapping to its Friction Prevention section
```

---

## See Also

- [Quick Reference](../REFCARD.md) — All commands at a glance
- [Insights Improvements Guide](insights-improvements-guide.md) — v2.18.0 insights features
- [Worktree Tutorial](../tutorials/TUTORIAL-worktree-setup.md) — Step-by-step worktree guide
- [Orchestrator Guide](orchestrator.md) — Multi-agent orchestration
- [`/craft:grill`](../commands/grill.md) — convergent interrogation before `/craft:plan`
- [Version History](../VERSION-HISTORY.md) — v2.21.0 release notes; grill added v2.43.0
