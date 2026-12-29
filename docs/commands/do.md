# /craft:do

> **Universal command that intelligently routes tasks to appropriate craft commands.**

---

## Synopsis

```bash
/craft:do <task description>
```

**Quick examples:**

```bash
# Feature development
/craft:do add user authentication

# Bug fixing
/craft:do fix the login redirect issue

# Code quality
/craft:do improve code quality

# Documentation
/craft:do update documentation
```

---

## Description

Analyzes your natural language task description and automatically routes to the right craft commands. No need to remember which commands to use - just describe what you want to do.

> **Prompt refinement is on by default** — the `prompt-refiner` skill sharpens your prompt before acting. Use `--no-refine` to opt out. See [the --refine flag guide](../help/refine-flag.md).

**Use cases:**

- Feature development workflows
- Bug fixing pipelines
- Code quality improvements
- Documentation generation
- Release preparation

**How it works:**

1. **Worktree Detection** - Skip branch prompts if already in a worktree (v2.31.0)
2. **Memory Lookup** - Check MEMORY.md for relevant past learnings (v2.31.0)
3. **Insights Check** - Review recent friction patterns from facets (v2.31.0)
4. **Check Spec** - Look for existing spec matching task
5. **Analyze** - Parse task description for intent
6. **Route** - Select appropriate craft commands
7. **Execute** - Run commands in optimal order
8. **Report** - Summarize what was done

**Worktree-aware (v2.31.0):** When running inside a git worktree on a `feature/*` branch, branch protection prompts are automatically skipped. If an `ORCHESTRATE-*.md` file is present, it's loaded as routing context.

**Memory + Insights aware (v2.31.0):** Before routing, checks MEMORY.md for relevant learnings and recent session facets for friction patterns. Both are advisory notes — they inform routing but never override user intent. Zero overhead when no data exists.

**Pipeline suggestion (v2.31.0):** For complex features (score >= 6) with no existing spec, suggests the full pipeline: `/craft:brainstorm` → spec → worktree. If a matching spec exists, offers to create a worktree with ORCHESTRATE plan. Suggestions are advisory — user can always decline.

---

## Task Categories

| Category | Keywords | Commands Used |
|----------|----------|---------------|
| **Feature** | add, create, implement, build | arch:plan, code:test-gen, dev/git skill |
| **Bug** | fix, debug, issue, error | code:debug, test, test debug |
| **Quality** | lint, quality, clean, improve | code:lint, test --coverage, code:refactor |
| **Docs** | document, update docs, readme | docs:changelog (docs building, linting and tutorials are in `folio`) |
| **Test** | test, coverage, verify | test, test --coverage, test debug |
| **Release** | release, deploy, publish | deps-audit, lint, test release, code:release |
| **Architecture** | design, refactor, restructure | arch:analyze, arch:plan, arch:diagram |

---

## Routing Logic

```
Task Analysis:
  ├── Contains "add/create/implement"
  │   └── Feature workflow
  ├── Contains "fix/debug/error/issue"
  │   └── Bug fix workflow
  ├── Contains "test/coverage/verify"
  │   └── Testing workflow
  ├── Contains "doc/readme/changelog"
  │   └── Documentation workflow
  ├── Contains "release/deploy/publish"
  │   └── Release workflow
  └── Contains "refactor/restructure/design"
      └── Architecture workflow
```

---

## Examples

### Feature Development

```bash
/craft:do add user authentication

# Routes to:
# 1. /craft:arch:plan - Design the feature
# 2. /craft:code:test-gen - Generate tests
# 3. dev/git skill - Create feature branch
```

**Output:**

```
╭─ /craft:do "add user authentication" ───────────────╮
│ Task Type: Feature Development                      │
│ Commands: 4                                         │
├─────────────────────────────────────────────────────┤
│ Step 1: /craft:arch:plan                           │
│   ✓ Architecture designed                          │
│                                                     │
│ Step 2: /craft:code:test-gen                       │
│   ✓ 12 test cases generated                        │
│                                                     │
│ Step 3: dev/git skill (branch creation)             │
│   ✓ Branch 'feature/user-auth' created             │
│                                                     │
│ Step 4: Ready to implement                         │
│   Next: Start coding in feature/user-auth          │
├─────────────────────────────────────────────────────┤
│ ✓ Task setup complete                              │
╰─────────────────────────────────────────────────────╯
```

### Bug Fixing

```bash
/craft:do fix the login redirect issue

# Routes to:
# 1. /craft:code:debug - Analyze the issue
# 2. /craft:test - Run related tests
```

### Release Preparation

```bash
/craft:do prepare for release

# Routes to:
# 1. /craft:code:deps-audit - Security scan
# 2. /craft:test release - Full tests
# 3. /craft:code:lint release - Full lint
# 4. /craft:docs:changelog - Update changelog
# 5. /craft:code:release - Release workflow
```

---

## Spec Integration

Before routing, `/craft:do` checks for existing specs that match the task.

### When Spec Found

```
AskUserQuestion:
  "Found spec for this task. How should we proceed?"

  ○ Review spec, then implement
  ○ Implement with spec context
  ○ Skip spec
  ○ Create new spec first
```

### Example: Spec-Aware Execution

```
User: /craft:do implement user authentication

Claude: Found spec: SPEC-auth-system-2025-12-30.md (status: approved)

        [AskUserQuestion: Review/Implement/Skip/New?]

User: Selects "Implement with spec context"

Claude: Loading spec context...
        - User Stories: 1 primary, 2 secondary
        - Acceptance Criteria: 3 items
        - Technical Requirements: OAuth2, JWT tokens
        - Dependencies: auth0 SDK

        Proceeding with implementation...
```

### No Spec Found

```
Note: No spec found for "user authentication"
      Consider: /craft:brainstorm save "user authentication" (renamed from /workflow:brainstorm, v4)
      Proceeding with standard routing...
```

---

## Tips

| Tip | Example |
|-----|---------|
| Be specific | "add OAuth2 login" vs "add auth" |
| Use domain keywords | auth, api, ui, db |
| Add mode hint if needed | "thoroughly test the api" |
| Create specs for complex features | `/craft:brainstorm f s "feature"` |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Wrong commands selected | Be more specific in task description |
| Spec not found | Create one with `/craft:brainstorm save "topic"` |
| Commands failing | Run individual commands for detailed errors |
| Missing dependencies | Run `/craft:check` first |

---

## See Also

- **Planning:** `/craft:arch:plan` - Architecture planning
- **Brainstorming:** `/craft:brainstorm` - Idea generation with spec capture (renamed from `/workflow:brainstorm`, v4)
- **Validation:** `/craft:check` - Pre-flight checks
- **Workflow:** [Feature Development](../workflows/git-feature-workflow.md)
