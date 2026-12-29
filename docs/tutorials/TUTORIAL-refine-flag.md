---
title: "Tutorial: Refine a Vague Prompt with --refine"
description: "Walk through /craft:brainstorm refinement from vague input to a sharpened, accepted prompt"
category: "tutorial"
level: "beginner"
time_estimate: "10 minutes"
version: "2.34.0"
related:
  - ../help/refine-flag.md
  - ../cookbook/recipes/refine-before-running.md
---

# Tutorial: Refine a Vague Prompt with `--refine`

**Level:** Beginner
**Time:** 10 minutes
**Prerequisites:** Basic familiarity with Craft commands
**Version:** 2.34.0+

## What You'll Learn

By the end of this tutorial, you'll understand:

1. Which commands refine by default, and which need `--refine`
2. How to read the Original → Refined before/after box
3. What Execute now / Copy for elsewhere / Edit first / Skip each do
4. How `--yes` or auto mode accepts Execute now for unattended runs

## Overview

`--refine` sharpens a vague prompt before the command acts. It hands your
argument to the `prompt-refiner` skill, shows you a before/after box, and lets
you confirm. Let's walk through it with `/craft:brainstorm`.

| Default | Commands | Change it |
|---------|----------|-----------|
| On | `/craft:do`, `/craft:brainstorm`, `/craft:plan`, `/craft:plan:feature`, and `/craft:grill` (with a topic, not a file path) | `--no-refine` skips it |
| Off | `/craft:orch`, `/craft:orch:workflow`, `/craft:arch:plan`, and `/craft:smart-help` | Add `--refine` |

## Step 1: Run brainstorm with a vague prompt

```text
/craft:brainstorm "add auth"
```

`add auth` is exactly the kind of terse prompt that benefits from refinement —
it doesn't say which auth, where, or what success looks like. A prompt that is
already clear, such as "commit and push", skips refinement.

## Step 2: Read the before/after box

The `prompt-refiner` skill reads project context (project type, branch,
`.STATUS`) and returns a sharper prompt plus a summary of what changed:

```text
╭─ --refine ─────────────────╮
│ Original:  add auth
│ Refined:   Add user authentication: choose a flow (session vs token),
│            define login/logout, and cover protected routes
│ Changed:   Named the surface, the flow choice, and the scope
╰────────────────────────────╯
```

The refined prompt also appears in its own fenced block, so you can copy it.
Then you choose:

| Choice | What happens |
|--------|--------------|
| **Execute now** (Recommended) | The command runs on the refined prompt |
| **Copy for elsewhere** | The command stops. Use the refined prompt in another session |
| **Edit first** | You change the refined prompt, then choose again |
| **Skip** | The command runs on your original prompt |

## Step 3: Execute now

Choose **Execute now**. The brainstorm runs on the *refined* topic — auth
flows, login/logout, protected routes — instead of the bare phrase `add auth`.

> **Tip:** Passing `--yes` (or running in auto mode) accepts **Execute now**
> and skips the question.

## Architecture

How the flag flows from your argument to the running command:

```mermaid
flowchart TD
    A["command + prompt"] --> B{"Refinement on? (default or --refine)"}
    B -->|no, or --no-refine| Z["Run command on the original prompt"]
    B -->|yes| C["Invoke prompt-refiner skill"]
    C --> D["Read project context: type, branch, .STATUS"]
    D --> F["Show original, refined, and what changed"]
    F --> G{"--yes or auto mode?"}
    G -->|yes| H["Execute now"]
    G -->|no| I{"Your choice"}
    I -->|Execute now| H
    I -->|Copy for elsewhere| S["Stop"]
    I -->|Edit first| J["Edit the refined prompt"]
    J --> I
    I -->|Skip| Z
    H --> L["Run command on the refined prompt"]
```

## What's Next

- [Help: The --refine Flag](../help/refine-flag.md) — full reference
- [Recipe: Refine a prompt before running](../cookbook/recipes/refine-before-running.md)
