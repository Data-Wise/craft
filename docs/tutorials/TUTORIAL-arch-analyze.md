# Tutorial: arch:analyze — Codebase Architecture Analysis

By the end of this tutorial you will have:

- Run an architecture analysis on your project
- Reviewed a scoped analysis on a subdirectory
- Understood the output format and how to act on findings

**Prerequisites:** craft installed, project with code to analyze.

---

## Step 1: Run a Quick Overview

```
/craft:arch:analyze
```

With no mode, the command gives a quick overview: project type, module structure, overall health and dependency counts.

Example output:

```text
╭─ Architecture Overview ─────────────────────────────╮
│ Project: aiterm | Type: Python CLI                 │
│ Structure: src/aiterm/ (6 modules)                 │
├─────────────────────────────────────────────────────┤
│ cli/ terminal/ context/ claude/ opencode/ utils/   │
├─────────────────────────────────────────────────────┤
│ Health: Good | Dependencies: 4 external, 6 internal│
╰─────────────────────────────────────────────────────╯
```

Use `debug` mode (Step 3) for patterns and a dependency map.

---

## Step 2: Analyze a Subdirectory

Focus on a specific area:

```
/craft:arch:analyze --path src/api
```

Useful for scoping analysis to a module you're about to refactor.

---

## Step 3: Choose an Analysis Mode

```
/craft:arch:analyze             # default
/craft:arch:analyze debug
/craft:arch:analyze optimize
/craft:arch:analyze release
```

- default — quick overview (< 15s)
- `debug` — deep dive, all patterns (< 120s)
- `optimize` — performance hotspots (< 180s)
- `release` — full architectural audit (< 300s)

For diagrams, use `/craft:arch:diagram`.

---

## What's Next

- Use `/craft:arch:plan` to turn analysis findings into an implementation plan
- Use `/craft:arch:diagram` to draw the architecture
- Run after large refactors to verify architectural integrity is maintained
