# /craft:brainstorm

> **ADHD-friendly brainstorming with smart detection, time budgets, and spec capture for implementation.**

---

## Synopsis

```bash
/brainstorm [depth] [focus] [action] [-C|--categories "cat1,cat2"] "topic"
```

**Quick examples:**

```bash
# Minimal
/brainstorm "auth"              # Default everything

# Pick a depth
/brainstorm q "auth"            # Quick: no expert questions
/brainstorm d "auth"            # Deep: 6 expert questions

# Filter question types
/brainstorm d "auth" -C req,tech

# Depth, focus, spec capture, and categories together
/brainstorm d f s "auth" -C req,tech,success
```

---

## Description

Enhanced brainstorming with smart mode detection, time budgets, and spec capture for implementation. Designed to be ADHD-friendly, with only two decision points per session.

> **`--refine` flag:** The `prompt-refiner` skill sharpens your prompt by default before brainstorming starts. Pass `--no-refine` to skip it. See [the --refine flag guide](../help/refine-flag.md).

**Features:**

- **Smart detection** - Auto-detects topic from context
- **Time budgets** - A target time for each depth
- **Three-layer arguments** - Depth + Focus + Action
- **Spec capture** - Save brainstorms as implementation specs
- **Question categories** - Filter questions by type (`-C req,tech,success`)

---

## Arguments

### Depth Layer

| Full | Short | Expert questions | Time |
|------|-------|------------------|------|
| (default) | - | 2 | < 5 min |
| quick | q | 0 | < 1 min |
| deep | d | 6 | < 10 min |

The counts are fixed. To add more detail, use the follow-up offer after the questions.

### Focus Layer

| Area | Value | Short | What it brainstorms |
|------|-------|--------|---------------------|
| (auto) | - | - | Auto-detect from context |
| feature | feat | f | User stories, MVP scope, acceptance criteria |
| architecture | arch | a | System design, scalability, component diagrams |
| ux | ux | x | UI/UX wireframes, accessibility, user flows |
| api | api | b | API endpoints, database schema, auth patterns |
| ui | ui | u | Component tree, state management, performance |
| ops | ops | o | CI/CD pipelines, deployment, infrastructure |

### Action Layer

| Full | Short | Single | What it does |
|------|-------|--------|--------------|
| (none) | - | - | Output `BRAINSTORM-<topic>-<date>.md` only |
| save | save | s | Also output `docs/specs/SPEC-<topic>-<date>.md` (for implementation) |

### Categories Layer

Filter which question categories to ask. Defaults to focus-appropriate categories if omitted.

| Flag | Short | Description |
|------|-------|-------------|
| --categories | -C | Comma-separated category list |

| Category | Description |
|----------|-------------|
| req | Key requirements, constraints |
| users | Primary users, problems solved |
| scope | In/out of scope, MVP |
| tech | Tech stack, integrations |
| timeline | Deadlines, milestones |
| risks | Potential risks, edge cases |
| existing | Reusable code, dependencies |
| success | Success metrics, acceptance criteria |
| all | All 8 categories |

### Other Flags

| Flag | Description |
|------|-------------|
| `--format` | Output format: `terminal` (default), `json`, or `markdown` |
| `--orch` | Enable orchestration mode (delegates to `orchestrator-v2`) |
| `--orch-mode` | Orchestration mode: `default`, `debug`, `optimize`, or `release` |
| `--no-tests` | Skip the test-plan section (on by default) |
| `--no-docs` | Skip the Documentation section (on by default) |
| `--no-refine` | Skip the prompt refiner (on by default) |

---

## Decision Points

1. **Depth and focus** - asked together in one prompt, and skipped when you pass both as arguments
2. **One follow-up offer** - "anything else before I generate this?", asked once after the expert questions

---

## Examples

### Quick Brainstorm

```bash
/brainstorm q "notification system"
```

Skips the expert questions and aims to finish in under a minute.

### Categories Flag

```bash
/brainstorm d "auth" -C req,tech
/brainstorm f "api" --categories req,users,tech,existing
/brainstorm "caching" -C tech,risks
```

### Feature Planning with Spec

```bash
/brainstorm f s "user authentication"
```

Runs feature-focused brainstorm and captures as spec:

```
╭─ 🧠 BRAINSTORM: User Authentication ─────────────────╮
│ Mode: feature │ Depth: default │ Duration: 3m 24s    │
├──────────────────────────────────────────────────────┤
│                                                      │
│ ## Quick Wins (< 30 min each)                        │
│   ⚡ Basic password login                            │
│   ⚡ Session management                              │
│                                                      │
│ ## Medium Effort (1-2 hours)                         │
│   □ OAuth2 integration                               │
│   □ Password reset flow                              │
│                                                      │
│ ## Long-term (Future sessions)                       │
│   □ Multi-factor authentication                      │
│   □ Social login providers                           │
│                                                      │
├──────────────────────────────────────────────────────┤
│ 📋 SPEC CAPTURED                                     │
│                                                      │
│ Spec: docs/specs/SPEC-user-auth-2026-01-14.md        │
│ Status: draft                                        │
│                                                      │
│ Next: /craft:do "implement user authentication"      │
│       (will use this spec automatically)             │
╰──────────────────────────────────────────────────────╯
```

### Deep Architecture Analysis

```bash
/brainstorm d a "multi-tenant SaaS"
```

6 expert questions, detailed architecture output with Mermaid diagrams.

### Deep Analysis + Orchestration

Brainstorm does not spawn agents itself. Use `deep` for the full question set, then `--orch` after the spec is
captured for multi-agent implementation planning (routes to the `orchestrator-v2` agent):

```bash
/brainstorm d a s "event-driven microservices" --orch
```

---

## Question Bank

8 categories with 2 questions each (16 in total), plus 6 extra questions chosen by project type. Depth sets how many
are asked.

### Categories

| Category | Focus | Questions |
|----------|-------|-----------|
| **req** | Key requirements, constraints | 2 |
| **users** | Primary users, problems solved | 2 |
| **scope** | In/out of scope, MVP | 2 |
| **tech** | Tech stack, integrations | 2 |
| **timeline** | Deadlines, milestones | 2 |
| **risks** | Potential risks, edge cases | 2 |
| **existing** | Reusable code, dependencies | 2 |
| **success** | Success metrics, acceptance criteria | 2 |

### Default Categories by Focus

| Focus | Default Categories |
|-------|-------------------|
| `feat` | req, users, scope, success |
| `arch` | tech, risks, existing, scope |
| `api` | tech, req, success |
| `ux` | users, scope, success |
| `ops` | tech, risks, timeline |
| (auto) | req, users, tech, success |

---

## Smart Context Detection

When no topic provided, auto-detects from:

| Source | What to look for | Priority |
|--------|------------------|----------|
| **Conversation** | Topics discussed, problems mentioned | High |
| **Git branch** | Branch name (e.g., `feature/oauth-login`) | Medium |
| **Recent commits** | Commit messages from last 24h | Medium |
| **Project .STATUS** | Current task, next steps | High |

---

## Spec Capture

When using `save` action, generates comprehensive spec:

**Sections included:**

- Overview, User Stories (primary + secondary)
- Technical Requirements (architecture, API, data models)
- UI/UX Specifications (flows, wireframes, accessibility)
- Open Questions, Review Checklist
- Implementation Notes, History

**Integration with `/craft:do`:**

```bash
# After brainstorm with spec
/craft:do "implement user authentication"
# → Automatically finds and uses SPEC-user-auth-*.md
```

---

## Output Format

**Terminal (default):**

```
┌─────────────────────────────────────────────────────────────┐
│ 🧠 BRAINSTORM: [Topic]                                      │
│ Mode: [mode] │ Depth: [depth] │ Duration: [time]            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ## Quick Wins (< 30 min each)                               │
│   ⚡ [Action 1] - [Benefit]                                  │
│                                                             │
│ ## Medium Effort (1-2 hours)                                │
│   □ [Task with clear outcome]                               │
│                                                             │
│ ## Long-term (Future sessions)                              │
│   □ [Strategic item]                                        │
│                                                             │
│ ## Recommended Path                                         │
│   → [Clear recommendation with reasoning]                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**JSON:** `--format json`
**Markdown:** `--format markdown`

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No context detected | Provide topic explicitly: `/brainstorm "topic"` |
| Orchestration taking too long | Use `deep` without `--orch` for ideation only |
| Spec not saved | Use `save` action: `/brainstorm s "topic"` |
| Wrong focus | Specify focus: `/brainstorm arch "topic"` |

---

## Quick Reference

| What you want | Command |
|---------------|---------|
| Quick ideas | `/brainstorm q "topic"` |
| Feature planning | `/brainstorm f "topic"` |
| Architecture design | `/brainstorm a "topic"` |
| Save as spec | `/brainstorm s "topic"` |
| Deep feature spec | `/brainstorm d f s "topic"` |

---

## See Also

- **Smart routing:** `/craft:do` - Uses specs from brainstorming
- **Spec review:** ask "review my spec" (`adhd-workflow` skill) - Review and approve specs
- **Focus work:** ask "let me focus" (`adhd-workflow` skill, Focus Mode) - Start focused work session
- **Next step:** `/craft:next` - Get next recommended action
