---
title: "Help: The --refine Flag"
description: "Sharpen a vague prompt before a command runs, with a before/after confirm step"
category: "help"
level: "beginner"
version: "2.34.0"
related:
  - ../tutorials/TUTORIAL-refine-flag.md
  - ../cookbook/recipes/refine-before-running.md
---

# Help: The `--refine` Flag

Turn a vague one-liner into a sharp, context-aware prompt before the command acts.

```text
/craft:do --refine "make the CLI faster"

  ┌─ Original ──────────────────────────────────────────┐
  │ make the CLI faster                                  │
  ├─ Refined ───────────────────────────────────────────┤
  │ Profile the craft CLI startup path and reduce        │
  │ cold-start latency; target the discovery cache and   │
  │ command load. Report before/after timings.           │
  └─────────────────────────────────────────────────────┘

  Execute now (Recommended) / Copy for elsewhere / Edit first / Skip
```

## What `--refine` does

`--refine` is a thin pre-processor. Before the command runs, it hands your
argument to the **`prompt-refiner` skill**, which reads project context
(project type, current branch, `.STATUS`) and returns a tighter, more
actionable version of your prompt plus a short summary of what changed. You
then confirm, and the command proceeds on the prompt you chose.

## When to use it

Reach for `--refine` whenever your prompt is vague, terse, or missing the
context a command needs to do good work — e.g. `"add auth"`,
`"make it faster"`, `"clean up the docs"`. If your prompt is already specific,
you can skip refinement by passing `--no-refine` (on default-on commands) or
simply omitting the `--refine` flag (on opt-in commands).

## The confirm step

After the before/after box appears you choose one of:

- **Execute now**: accept the refined prompt and act on it in this session.
- **Copy for elsewhere**: accept the refined prompt, but run nothing here.
- **Edit first**: change the refined text inline, then answer the same question again.
- **Skip**: go ahead with your original text.

A short prompt that is already clear, such as "commit and push", skips the rewrite and this question.

## `--yes` / auto auto-accepts

For a prompt that does get rewritten, passing **`--yes`** (or running in an
**auto / unattended** context) **auto-accepts the refined prompt** and skips
the question. Use it for scripted or hands-off runs where you trust the
refinement.

## Which commands support it

`--refine` is declared on **9 commands** in two modes:

**Default-ON** — refine runs automatically; pass `--no-refine` to skip:

| Command | Purpose |
|---|---|
| `/craft:brainstorm` | Brainstorm on a refined topic |
| `/craft:do` | Route a refined task |
| `/craft:plan` | Plan on a refined objective |
| `/craft:plan:feature` | Plan a refined feature |
| `/craft:grill` | Refine the topic before interrogating |

**Opt-in** — refine is off by default; add `--refine` to enable:

| Command | Purpose |
|---|---|
| `/craft:orch` | Orchestrate a refined goal |
| `/craft:orch:workflow` | Workflow-orchestrate a refined goal |
| `/craft:arch:plan` | Architecture plan from a refined prompt |
| `/craft:smart-help` | Get help on a refined topic |

## See also

- [Tutorial: The --refine Flag](../tutorials/TUTORIAL-refine-flag.md)
- [Recipe: Refine a prompt before running](../cookbook/recipes/refine-before-running.md)
