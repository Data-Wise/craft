# Quick Reference: Branch Guard

**Teaching-first branch protection** — 3-tier risk classification with progressive trust, layered with an unconditional hard_deny tier (NEW in v2.33.0) and GitHub-side server protection.

`branch-guard.sh` is part of the git-protection Guard Suite, alongside `no-switch-guard.sh`. Both share a registry (`~/.claude/guards.json`) and support a unified `--classify`/`GUARD_DRY_RUN=1` ground-truth mode. See the [Guard Suite Guide](../guide/guard-suite.md) and [Guard Suite Tutorial](../tutorials/TUTORIAL-guard-suite.md) for the full picture. (A third, unrelated hook — `reference-scope-guard.sh`, advisory-only, issue #286 — shares the same `guards.json` registry and `install-guards.sh` installer but does not gate git operations or support `--classify`.)

**Version:** 2.33.0 | **Hook:** `~/.claude/hooks/branch-guard.sh` | **Catalog:** `scripts/hard-deny-rules.json`

---

## Quick Decision Tree

```text
What do you need to do?
│
├─ Write new code file on dev?
│   └─ LOW: Allowed (note on first encounter); a worktree is still the convention
│
├─ Edit existing file on dev?
│   └─ LOW: Always allowed (note on first encounter)
│
├─ Write markdown on dev?
│   └─ LOW: Always allowed
│
├─ Force push on dev?
│   └─ MEDIUM: Guard will [CONFIRM]
│
├─ Do bulk maintenance on dev?
│   └─ ask "unprotect for maintenance" (dev/git skill)
│
├─ Work on feature branch?
│   └─ No restrictions — guard is inactive
│
└─ Anything on main?
    └─ Edits, writes, commits, and pushes are BLOCKED — use PR workflow
```

---

## Risk Tiers at a Glance

| Risk | Icon | Behavior | Can Approve? |
|------|------|----------|-------------|
| **LOW** | `[guard]` | Note once, then silent | Auto-allowed |
| **MEDIUM** | `[CONFIRM]` | Teaching box → confirm | Yes (one-shot) |
| **HIGH** | `BRANCH PROTECTION` | Hard block on `main` | No approval prompt |

---

## What Triggers Each Tier

### LOW (Auto-Allow)

| Action | Condition |
|--------|-----------|
| Edit file | File exists on disk |
| Write `.md` | Any markdown file |
| Write extensionless | `.STATUS`, `Makefile`, `Dockerfile`, `LICENSE` |
| Write in `tests/` | Any file under tests directory |
| Overwrite file | File already exists |
| New code file | `.py`, `.sh`, `.js`, `.ts`, `.json`, `.yml` (and more) via Write |
| Bash write-through | `echo > new.py`, `tee new.py`, `cp x new.py` |

### MEDIUM (Confirm)

| Action | Trigger |
|--------|---------|
| Force push | `git push --force` or `--force-with-lease` |
| Remote branch deletion | `git push --delete <branch>` or `git push origin :<branch>` |
| Reset hard | `git reset --hard` |
| Clean force | `git clean -f`, `-fd`, `-fx` |
| Branch force-delete | `git branch -D` (all branches) |
| Critical files | `.env*`, `*.pem`, `*.key`, `*.secret`, `branch-guard.json` |
| Repository deletion | `rm -rf .git` (all branches — moved out of hard_deny 2026-07-14, see below) |

`no-switch-guard.sh` handles `git checkout -- <file>` and `git restore <file>`, not this hook.

### HIGH (Hard Block)

On `main`, the guard blocks these actions with no approval prompt:

| Action | Trigger |
|--------|---------|
| Edit or write | Any file in the repository |
| Commit or push | `git commit`, or any `git push` whose refspec does not clearly avoid `main` (a bare `git push` counts) |

`rm -rf .git` is not in this tier. It asks for confirmation on every branch (see MEDIUM above).

---

## Hard_deny Layer (NEW in v2.33.0)

A fourth tier sits **above** the LOW/MEDIUM/HIGH classification — `autoMode.hard_deny` in `~/.claude/settings.json`, enforced by the Claude Code auto-mode classifier *before* any tool call runs.

| Property | Value |
|----------|-------|
| Enforcement | Claude Code classifier, before branch-guard.sh runs |
| Scope | All tools (Bash, Write, Edit, MCP), not just Bash |
| Bypass | **None.** Survives `.claude/allow-once`, asking "unprotect" (dev/git skill), and user intent |
| Install | Asking "protect" (dev/git skill) offers it; `bash scripts/install-hard-deny.sh --install` is the direct command |
| Opt out | ask "protect --no-hard-deny" (dev/git skill) |
| Inspect | `bash scripts/install-hard-deny.sh --show` |
| Remove | Edit `~/.claude/settings.json` directly, or `bash scripts/install-hard-deny.sh --uninstall` (removes only craft rules) |

### What craft installs

| Rule ID | Blocks |
|---------|--------|
| `force-push-main` | Force pushes to `main`/`master`/protected primary branch |
| `delete-github-repo` | `gh repo delete` and GitHub API equivalents |
| `destroy-claude-config` | Recursive deletion of `~/.claude` |

The installer also prepends `"$defaults"` so Claude Code's built-in catastrophic protections are inherited, not replaced.

### What craft deliberately does NOT install in hard_deny

| Pattern | Why left in branch-guard smart-mode |
|---------|-------------------------------------|
| Hard reset to `origin/main` | Legitimate on feature branches (throw-away-and-restart) |
| `find . -delete` | Legitimate with filters; classifier can't see filter args |
| Pipeline-driven removal (`... \| xargs rm`) | Decision depends on upstream pipeline, classifier can't see it |
| Discard uncommitted (`git checkout .`, `git restore .`) | Annoying but recoverable from local stash/reflog |
| `rm -rf .git` (moved 2026-07-14) | hard_deny's classifier has no git execution context, so it can't verify "same repo" for a confirm-not-block carve-out. branch-guard.sh's own universal catastrophic check already confirms this on every branch — see `GRILL-branch-guard-target-resolution-2026-07-14.md` decision 4 |

See `scripts/hard-deny-rules.json` for full rationale per rule.

---

## Bypass Mechanisms

### One-Shot (Single Action)

When Claude shows `[CONFIRM]` and you approve:

```text
Guard blocks → You approve → Claude writes .claude/allow-once
→ Guard consumes marker → Action proceeds → Protection resumes
```

No commands needed — just approve the prompt.

**Exception — the marker file itself:** creating or editing `.claude/allow-once`/`.claude/allow-dev-edit`
is a `[CONFIRM]` action in its own right (self-approving a bypass is never a silent allow), so the
flow above can't resolve it — writing the marker to unblock the marker write is circular. In a
non-interactive session this needs `CRAFT_GUARD_ALLOW_DEV_EDIT=1` pre-set out-of-band (shell
profile / Claude env) by the user, per issue #281 — see `skills/dev/git/SKILL.md` Operation 10.

### Session Bypass (Bulk Operations)

```bash
# Enable bypass
ask "unprotect for maintenance" (dev/git skill)

# Do your work (branch rules off; rm -rf .git and git branch -D still ask)
# ...

# Re-enable
ask "protect" (dev/git skill)
```

---

## Verbosity Fade

| Encounter | Level | What You See |
|-----------|-------|--------------|
| 1st | Full | Teaching box + risk + alternatives |
| 2nd-3rd | Brief | Compact box: action + risk + branch |
| 4th+ | Minimal | `[CONFIRM] action on branch. Allow?` |

Resets after **8 hours** of inactivity.

---

## Branch Protection Map

| Branch | Protection | Write New Code | Edit Existing | Commit/Push |
|--------|-----------|---------------|--------------|-------------|
| `main` | `block-all` | Blocked | Blocked | Blocked |
| `dev` | `smart` | LOW allow | LOW allow | Allowed |
| `feature/*` | None | Allowed | Allowed | Allowed |
| `fix/*` | None | Allowed | Allowed | Allowed |

> **Note:** This table covers the **local hook** (`branch-guard.sh`). GitHub-side branch protection is a separate layer — see [GitHub-Side Companion](#github-side-companion) below.

---

## Cross-Context Target Resolution

Both Guard Suite hooks (`branch-guard.sh` **and** `no-switch-guard.sh`) classify a Bash command against the repo/branch it *actually targets*, not the session's own cwd — so a worktree push or a cross-repo checkout is gated by the correct branch.

| Command shape | Resolved target |
|---------------|-----------------|
| `git -C <path> …` | `<path>` |
| `cd <path> && git …` | `<path>` |
| `cd a && cd b && git …` | `b` (**cumulative** — last cd wins, not the first) |
| `cd a && git -C b …` | `b` |
| no `cd`/`-C` | session cwd (unchanged) |

- **Cumulative tracking** (2026-07-15): each `cd` retargets every *subsequent* clause, so multi-hop chains resolve to the last directory. Earlier single-hop resolution (#284) only handled one leading `cd`/`-C`.
- **Limitation (documented, not a silent gap):** this is not full quote-aware shell parsing. A `;`/`&&`/`|` separator *inside a quoted argument* (e.g. a commit message `-m "wip; cd /x"`) can be mis-split. Mitigated by skipping quote/`$`/backtick-bearing paths and by the real-git-repo checks — a spurious target that isn't a git repo on a different branch is ignored. Custom per-repo `.claude/branch-guard.json` in the *other* repo is not consulted (auto-detect protection only).

---

## GitHub-Side Companion

The local hook stops accidents on your machine; GitHub-side branch protection stops anything that slips through. Together they form defense-in-depth:

| Layer | Lives at | Manages | Command |
|-------|----------|---------|---------|
| **Local hook** | `~/.claude/hooks/branch-guard.sh` | Edits/writes/bash before they leave your machine | ask "protect" / "unprotect" (dev/git skill) |
| **GitHub-side** | Repo settings → Branches | Pushes/PRs/deletions at the remote | ask "protect-baseline" (dev/git skill) |

Apply both for full coverage:

```bash
# Local hook (per-machine, automatic on craft installs)
ask "protect" (dev/git skill)

# GitHub-side (per-repo, one-time setup)
ask "protect-baseline" (dev/git skill)               # Current repo
ask "protect-baseline --repo OWNER/REPO" (dev/git skill) # Any repo
ask 'protect-baseline --check "test" --strict' (dev/git skill) # With status checks
```

**Important:** Asking "unprotect" (dev/git skill) only bypasses the local hook. GitHub-side protection set by `protect-baseline` is independent and must be removed via `protect-baseline --remove`.

---

## Common Scenarios

### "I need to fix a typo in existing code on dev"

```text
→ Guard: LOW (allowed, brief note first time)
→ No action needed — just edit
```

### "I need to add a new Python file on dev"

```text
→ Guard: LOW (allowed, brief note first time)
→ Convention: new code goes on a feature branch —
  ask "create a worktree for feature/<name>" (dev/git skill)
```

### "I'm resolving merge conflicts on dev"

```bash
ask "unprotect for a merge conflict" (dev/git skill)
# Resolve conflicts freely
ask "protect" (dev/git skill)
```

### "I need to update documentation on dev"

```text
→ Guard: LOW (markdown always allowed)
→ No action needed — just write
```

### "I accidentally force-pushed"

```text
Guard would have shown [CONFIRM] first.
If you approved, use git reflog to recover.
```

---

## Config File (Optional)

`.claude/branch-guard.json` — override auto-detection:

```json
{
  "main": "block-all",
  "dev": "smart",
  "staging": "smart"
}
```

Only listed branches are protected. Unlisted = unrestricted.

---

## Session Files

| File | What It Does |
|------|-------------|
| `.claude/allow-dev-edit` | Session bypass (unprotect) |
| `.claude/allow-once` | One-shot approval marker |
| `.claude/guard-session-counts` | Verbosity fade counter |
| `.claude/branch-guard-dryrun` | Dry-run mode (log only) |
| `--classify` flag / `GUARD_DRY_RUN=1` env var | Classify one operation, read as JSON on stdin, without blocking it |

---

## Commands

### Local hook

| Command | Purpose |
|---------|---------|
| ask "protect" (dev/git skill) | Re-enable protection |
| ask "protect --show" (dev/git skill) | Show current level + counters |
| ask "protect --level smart" (dev/git skill) | Set protection level |
| ask "protect --reset" (dev/git skill) | Reset session counters |
| ask "unprotect" (dev/git skill) | Session-wide bypass |
| ask "git status" (dev/git skill) | Shows guard indicator |
| ask "guard status" (dev/git skill) | Guard Suite status (every guard in `guards.json`) |
| ask "guard test" (dev/git skill) | Run both guards' test scripts and report pass/fail |
| ask "guard explain `git push`" (dev/git skill) | Show how the guards classify that command |
| `GUARD_DRY_RUN=1 bash scripts/branch-guard.sh` | Classify one operation, read as JSON on stdin |

### GitHub-side

| Ask (dev/git skill) | Purpose |
|---------|---------|
| "protect-baseline" | Apply baseline protection (PR required, no force, no delete) |
| "protect-baseline --show" | Display current GitHub protection |
| "protect-baseline --check NAME" | Add required status check (repeatable) |
| "protect-baseline --strict" | Require branches to be up-to-date with base |
| "protect-baseline --dry-run" | Preview JSON payload, no API call |
| "protect-baseline --remove" | Remove protection from branch |

---

## Code Extensions (LOW Note on New File)

Any extension not on the safe list counts as code, for example:

```text
py sh js ts jsx tsx json yml yaml toml cfg ini r R zsh
```

Safe types (`.md`, `.txt`, `.csv`, `.html`, images, archives) are allowed without the code note.

---

## See Also

- **Guide:** [Smart Mode Guide](../guide/branch-guard-smart-mode.md) — Full documentation
- **Guide:** [Guard Suite Guide](../guide/guard-suite.md) — Two-hook registry, profiles, fail-open
- **Tutorial:** [Guard Suite Tutorial](../tutorials/TUTORIAL-guard-suite.md) — Step-by-step walkthrough
- **Tutorial:** [Branch Guard Setup](../tutorials/TUTORIAL-branch-guard-setup.md) — Original single-hook setup
- **Workflow:** [Git Feature Workflow](../workflows/git-feature-workflow.md) — How guard fits in
- **Skill:** [dev/git](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/SKILL.md) — protect, protect-baseline, unprotect, guard (folded from `/craft:git:*`, 2026-07 v4 consolidation)
- **Refcard:** [REFCARD-PROTECT-BASELINE](REFCARD-PROTECT-BASELINE.md) — GitHub-side companion quick reference
