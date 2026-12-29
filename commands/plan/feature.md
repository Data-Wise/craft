---
description: Feature Planning
category: plan
arguments:
  - name: refine
    description: "Runs the prompt-refiner by default (deliberation-entry command — see prompt-refiner SKILL.md Default Policy); pass --no-refine to skip"
    required: false
    default: true
  - name: no-refine
    description: Skip the prompt-refiner (opt out of the default refinement step)
    required: false
    default: false
  - name: no-tests
    description: "Skip the auto-emitted test-plan section (on by default)"
    required: false
  - name: no-docs
    description: "Skip the auto-emitted Documentation section (on by default)"
    required: false
---

# Feature Planning

Plan and scope new features with structured breakdown.

## Usage

```bash
/craft:plan:feature <feature_description>
```

## --refine / --no-refine (prompt pre-processing)

Runs the prompt-refiner **by default** to pre-process your input. Pass `--no-refine` to skip.
Under `--yes`, the refiner auto-accepts **Execute now** (no confirm prompt).

Do NOT act on the raw argument. First invoke the
`prompt-refiner` skill with the argument and project context. Follow that
skill's canonical flow (before/after box → fenced refined-prompt block →
4-way confirm: Execute now / Copy for elsewhere / Edit first / Skip; `--yes`
or auto mode auto-accepts Execute now). **If the user picks "Copy for
elsewhere," stop here — do not start feature planning.** Otherwise proceed
using the prompt the skill returns. On no-argument interactive commands,
refine AFTER the topic is captured.

## What This Does

1. **Analyzes feature request** and context
2. **Breaks down into tasks** with estimates
3. **Identifies dependencies** and risks
4. **Creates actionable plan** with acceptance criteria

## Planning Outputs

| Output | Description |
|--------|-------------|
| User Stories | Who, what, why format |
| Tasks | Concrete implementation steps |
| Estimates | Time estimates per task |
| Dependencies | Blocking items |
| Risks | Potential issues |
| Acceptance | How to verify completion |

## Options

- `--scope <level>` - MVP, full, or enterprise
- `--format <type>` - markdown, jira, github
- `--output <file>` - Save plan to file
- `--no-tests` - Skip the test-plan section (on by default)
- `--no-docs` - Skip the Documentation section (on by default)

## Examples

```bash
# Plan a feature
/craft:plan:feature "user profile page with avatar upload"

# MVP scope only
/craft:plan:feature "search functionality" --scope mvp

# Skip the test-plan section
/craft:plan:feature "payment integration" --no-tests

# Export as GitHub issue
/craft:plan:feature "notifications" --format github
```

## Output

```
Feature Plan: User Profile with Avatar Upload
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

User Stories:
  1. As a user, I want to view my profile so I can see my account info
  2. As a user, I want to upload an avatar so I can personalize my account
  3. As a user, I want to edit my profile details so I can keep info current

Tasks:

  Backend (8 hours)
  ├── [ ] Create profile API endpoint (2h)
  ├── [ ] Add avatar upload handler (2h)
  ├── [ ] Implement image resizing (2h)
  └── [ ] Add profile update endpoint (2h)

  Frontend (6 hours)
  ├── [ ] Create profile page component (2h)
  ├── [ ] Add avatar upload widget (2h)
  └── [ ] Implement edit form (2h)

  Infrastructure (2 hours)
  ├── [ ] Set up S3 bucket for avatars (1h)
  └── [ ] Configure CDN (1h)

Dependencies:
  - S3 bucket must be created first
  - Auth system must be in place

Risks:
  ⚠ Image upload may need size limits
  ⚠ CDN cache invalidation for avatar changes

Acceptance Criteria:
  ✓ User can view their profile page
  ✓ User can upload avatar (jpg, png, max 5MB)
  ✓ Avatar displays in header and profile
  ✓ User can edit name, bio, email

Total Estimate: 16 hours (2 days)
```

## Integration

Works with:

- `/craft:plan` - Sprint planning and roadmap generation (`plan-orchestrator` skill, Modes 3–4)
- `/craft:arch:plan` - Architecture planning
- dev/git skill (ask "create feature branch") - Create feature branch (folded from `/craft:git:branch`, 2026-07 v4)
