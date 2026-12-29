# Guard Suite

> **Command surface note (2026-07 v4 consolidation):** "guard ..." (dev/git skill) and
> "protect" (dev/git skill) have been removed entirely — their functionality lives
> only in `skills/dev/git/SKILL.md` now (Operation 12: Guard Registry CLI;
> Operation 8: Local Branch Protection), invoked by asking naturally rather
> than via a slash command (`SPEC-branch-protection-consolidation-2026-07-07`).
> This guide documents the guard suite's architecture and behavior, which is
> unchanged; for the exact operation contract, see the skill directly.
> Operation 12 also adds a unified `explain` dry-run across both hooks via
> each script's new `--classify` / `GUARD_DRY_RUN=1` ground-truth mode (see
> "The `--classify` / `GUARD_DRY_RUN=1` Mode" below).
>
> A third hook, `reference-scope-guard.sh` (issue #286), was added to the
> same `install-guards.sh` installer and `guards.json` registry, but it
> is out of scope for this guide: it's an advisory-only naming check for
> `~/.claude/reference/`, not a git-protection hook, and doesn't support
> `--classify`/`GUARD_DRY_RUN=1`.

The Guard Suite is a two-hook safety layer that intercepts destructive git operations before Claude executes them. It replaces the single monolithic `branch-guard.sh` with a purpose-built pair of hooks, a shared registry for enable/disable/muting, and the `dev/git` skill (ask naturally) for runtime management.

## Architecture Overview

```
PreToolUse event (Bash tool, git command)
  │
  ├─ branch-guard.sh       ← commit/push protection (stderr + exit 2)
  │
  └─ no-switch-guard.sh    ← branch-switch / restore protection (emits permissionDecision JSON)
       │
       └─ reads ~/.claude/guards.json   ← registry
```

**Two guards, two jobs:**

| Hook | Protects | Emission mechanism |
|------|----------|--------------------|
| `branch-guard.sh` | Commits to protected branches, force-push, branch deletion | exit 2 + stderr (`[CONFIRM]` pattern) |
| `no-switch-guard.sh` | `git switch`, `git checkout`, `git restore`, `git worktree add/remove/move` | `permissionDecision` JSON on stdout |

The split matters because the two hook families have different output contracts with the Claude Code runtime. Branch-guard uses the model-mediated confirm pattern (stderr + exit 2); no-switch-guard uses the platform-native permission decision (stdout JSON). Merging them into one script would require picking one contract and losing the other.

---

## Why Two Guards?

`branch-guard.sh` has been the primary safeguard since v2.x. It gates:

- Direct commits to `main`
- Force-push, `git branch -D`, and remote branch deletion
- Smart-mode protection on `dev`/`draft`

What it did not cleanly own was the _movement_ side: switching branches, checking out, restoring files, and adding/removing worktrees. Those operations were partially handled by duplicate restore/checkout checks inside `branch-guard.sh` that mixed two different emission mechanisms in one file.

The Guard Suite:

1. Removes the duplicate restore/checkout checks from `branch-guard.sh`
2. Moves them to `no-switch-guard.sh`, which uses the correct platform-native emission contract
3. Adds a shared registry so both guards can be muted or disabled independently

---

## The 3-Tier Harm Taxonomy

Every operation the Guard Suite intercepts is classified into one of three tiers. The tier determines what happens next.

### GREEN — Silent Allow

The operation is safe. The guard logs nothing and allows it.

**Examples:**

- `git status`, `git log`, `git diff`, `git show`
- `git fetch`, `git fetch --prune`
- `git restore --staged <file>` (safe unstage — un-stages the file but does not touch working-tree content)
- `git branch -a`, `git remote -v`
- Any non-git command routed through the Bash tool

GREEN operations do not produce any user-visible output from the guard. The session stays quiet.

### YELLOW — Announce

The operation is low-risk but worth noting. The guard announces the action and proceeds.

**Examples:**

- `git switch dev` (clean tree, switching to an existing non-main branch)
- `git checkout feature/my-branch` (clean tree, existing branch)
- `git worktree add <path> feature/new` (creating a worktree for a new feature)

YELLOW announcements look like:

```
🔀 no-switch-guard: switching to 'dev' (clean tree, existing branch) — allowed. Heads-up so your next command isn't on the wrong branch.
```

The model sees the announcement and can include it in its response. No confirmation is needed.

### RED — Ask / Block

The operation could cause data loss or irreversible state change. The guard asks for confirmation (or blocks outright when in a protection context).

**Examples:**

- `git switch dev` with uncommitted changes (dirty-tree switch)
- `git checkout -b new-branch` or `git switch -c new-branch` (creating a new branch)
- `git switch main` or `git checkout master` (switching to a protected branch)
- `git worktree remove <path>` or `git worktree move`
- `git restore <file>` without `--staged` (discards working-tree changes — irreversible without stash)

RED triggers a `permissionDecision` prompt (for no-switch-guard) or a `[CONFIRM]` stderr block (for branch-guard). The operation does not proceed until the user explicitly approves.

**Dirty-tree switch example:**

```
Branch switch with a DIRTY working tree (uncommitted changes present).
Approve only if you intend to carry/strand those changes.
```

---

## The Registry (`~/.claude/guards.json`)

Both guards read a shared registry before deciding whether to act.

**Default state (created on first install):**

```json
{
  "guards": {
    "branch-guard": {
      "enabled": true,
      "muted_until": null,
      "mute_window_min": 30
    },
    "no-switch-guard": {
      "enabled": true,
      "muted_until": null,
      "mute_window_min": 30
    },
    "reference-scope-guard": {
      "enabled": true,
      "muted_until": null,
      "mute_window_min": 30
    }
  }
}
```

### Enabled vs Muted vs Disabled

| State | `enabled` | `muted_until` | Behavior |
|-------|-----------|---------------|----------|
| Active | `true` | `null` | Full protection |
| Muted | `true` | future timestamp | Allows everything until expiry (see the exception below) |
| Disabled | `false` | any | Off until re-enabled (see the exception below) |

**Muting** is a temporary bypass — the guard stays registered and enabled in principle but bypasses all checks until `muted_until` expires. Use muting when you know you'll be making a series of legitimate branch switches and don't want to approve each one.

**Disabling** is a permanent bypass (until you ask "guard enable `<name>`"). Use disabling only when you're doing extended work that genuinely doesn't need protection — not as a lazy alternative to muting.

**Exception:** branch-guard still checks `rm -rf .git` and `git branch -D` while it is muted or disabled.

### Registry Reads and the jq Quirk

Guards read the registry with `jq`. There is a subtle quirk: the `enabled` field is read *without* a `// true` fallback:

```bash
enabled=$(jq -r '.guards["no-switch-guard"].enabled' ~/.claude/guards.json)
```

This is intentional. A guard turns itself off only when the value is exactly `false`. A missing field produces `null`, so the guard stays active (see [When the Registry Is Missing or Broken](#when-the-registry-is-missing-or-broken)).

In jq, `false // true` evaluates to `true` (because `false` is falsy in jq's `//` operator). Do not add a `// true` fallback to the `enabled` read — it would make `"enabled": false` impossible to express.

---

## Guard Management (dev/git skill)

Asking "guard ..." naturally (dev/git skill) is the runtime management interface for the Guard Suite. It has 7 actions.

### `list` — Show all guards

```
ask "guard list"
```

Prints the current state of every registered guard.

```
Guard Suite status:
  🛡️  branch-guard     enabled    (mute_window: 30m)
  ⚠️  no-switch-guard  muted 18m  (mute_window: 30m)
```

**State icons:**

| Icon | Meaning |
|------|---------|
| 🛡️ | Enabled and active |
| ⚠️ | Muted (shows remaining minutes) |
| ⛔ | Disabled |

### `status` — Summary view

```
ask "guard status"
```

Prints the same table as `list`, plus the registry path, its modification time, and the active and muted counts.

### `explain` — What the guards would do with a command

```
ask "guard explain git switch main"
```

Runs the command text through the real classification logic of both hooks (see "The `--classify` / `GUARD_DRY_RUN=1` Mode" below) and prints one line per hook. The command itself is not run. Useful when you're unsure why a confirmation appeared.

### `test` — Run the guard tests

```
ask "guard test"
```

Runs `tests/test_branch_guard.sh` and `tests/test_no_switch_guard.sh` and reports pass, fail, or missing for each.

### `enable` — Re-enable a disabled guard

```
ask "guard enable no-switch-guard"
ask "guard enable branch-guard"
```

Sets `enabled: true` and clears `muted_until` in the registry. To turn on every guard at once, use the `focus` profile.

### `disable` — Disable a guard (permanent until re-enabled)

```
ask "guard disable no-switch-guard"
ask "guard disable branch-guard"
```

Sets `enabled: false`. The guard is skipped on every subsequent invocation until you run `enable`, except that branch-guard still checks `rm -rf .git` and `git branch -D`.

### `profile` — Apply a named configuration preset

```
ask "guard profile focus"
ask "guard profile yolo"
ask "guard profile spec"
```

Profiles are named registry presets. See the Profiles section below.

---

## Profiles

Profiles let you switch between common guard configurations with a single command instead of enabling/disabling/muting individual guards.

### `focus` — All guards on

```
ask "guard profile focus"
```

Sets every guard to `enabled: true, muted_until: null`. Maximum protection. Use when you're in deep implementation work and want every safeguard active.

```
[guard] Profile 'focus' applied: all guards enabled.
  🛡️  branch-guard     enabled
  🛡️  no-switch-guard  enabled
```

### `yolo` — All guards muted for 30 minutes

```
ask "guard profile yolo"
```

Mutes every guard for 30 minutes. Use for exploratory sessions where you'll be switching branches, creating branches, and discarding changes frequently and know what you're doing.

```
[guard] Profile 'yolo' applied: all guards muted for 30m.
  ⚠️  branch-guard     muted 30m
  ⚠️  no-switch-guard  muted 30m
```

The mute expires automatically — you don't need to remember to re-enable anything.

### `spec` — branch-guard on, no-switch-guard muted

```
ask "guard profile spec"
```

Keeps commit/push protection active but silences the branch-switch guard. Use when doing spec-only work on `dev` where you legitimately need to switch branches to read context but don't want the model asking for approval each time.

```
[guard] Profile 'spec' applied.
  🛡️  branch-guard     enabled
  ⚠️  no-switch-guard  muted 30m
```

**When to use each profile:**

| Profile | Situation |
|---------|-----------|
| `focus` | Deep implementation — maximum protection |
| `yolo` | Exploratory branches, throwaway experiments |
| `spec` | Spec review on dev, need to browse branches freely |

---

## The `--classify` / `GUARD_DRY_RUN=1` Mode

Both scripts (`scripts/branch-guard.sh`, `scripts/no-switch-guard.sh`) gained an additive
ground-truth dry-run mode (SPEC-branch-protection-consolidation-2026-07-07 §4.6 #3), separate from
the pre-existing `.claude/branch-guard-dryrun` marker-file mechanism:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"git commit -m x"},"cwd":"'"$PWD"'"}' \
  | GUARD_DRY_RUN=1 bash scripts/branch-guard.sh
# → BLOCK: ... / ASK: ... / ALLOW: ...

echo '{"tool_input":{"command":"git switch main"}}' \
  | GUARD_DRY_RUN=1 bash scripts/no-switch-guard.sh
# → ASK: ... / YELLOW: ... / ALLOW: ...
```

This reuses each script's real classification call sites (`block()`/`_confirm()`/`_low_note()` in
branch-guard.sh; `ask()`/`announce()` in no-switch-guard.sh) — it prints the tier instead of
emitting the real blocking contract, so "guard explain" (dev/git skill) and the dogfood test tier get
ground truth instead of LLM narration. It does **not** change either script's actual emission
mechanism (exit 2+stderr vs. `permissionDecision` JSON stay separate, per the rejected-unification
decision in `SPEC-craft-guard-suite-2026-06-19.md` §2).

## When the Registry Is Missing or Broken

A guard turns off only when the registry says so. A missing or broken registry leaves the guards on.

| Condition | Behavior |
|-----------|----------|
| `~/.claude/guards.json` missing | Guard stays active |
| Registry is malformed JSON | Guard stays active |
| `enabled` field is `null` or missing | Guard stays active |
| `jq` not found on PATH | Branch-guard stays active (it reads the command another way); no-switch-guard cannot read the command and allows it |
| `muted_until` field is unparseable | Guard treats it as `null` (not muted) |

The Guard Suite is a safety aid, not a security boundary. You can still run a git command yourself in your own terminal, where the hooks do not fire.

To verify the registry is healthy:

```
ask "guard status"
```

If status shows guards as active, the registry is readable. If it cannot read the registry, check `~/.claude/guards.json` for syntax errors.

---

## Interaction with Existing Protections

The Guard Suite is additive — it does not replace the session-scoped "unprotect" (dev/git skill) mechanism.

| Mechanism | Scope | What it gates |
|-----------|-------|---------------|
| `branch-guard.sh` | Per-operation | Commit/push to protected branches |
| `no-switch-guard.sh` | Per-operation | Switch/restore/worktree ops |
| "unprotect" (dev/git skill) | Session (until reset) | Disables branch-guard for the session |
| `guards.json` mute | Time-boxed (N minutes) | Either or both guards |
| `guards.json` disable | Permanent | Either or both guards |

When "unprotect" (dev/git skill) is active, branch-guard is bypassed at the hook level. The `guards.json` registry is independent — it affects whether the hook binary runs at all, not what the hook decides when it runs.

---

## Installation

The Guard Suite is installed via:

```bash
bash scripts/install-guards.sh
```

This script:

1. Registers `branch-guard.sh`, `no-switch-guard.sh`, and `reference-scope-guard.sh` as PreToolUse hooks in your Claude Code settings
2. Creates `~/.claude/guards.json` with default values if it doesn't exist

Steps 1 and 2 need `jq`. Without it, the script copies the hook files, prints the settings entries to add by hand, and stops.

After installation, ask "guard status" to confirm the guards are active.

---

## See Also

- [dev/git skill](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/SKILL.md) — ask "unprotect" for a session-scoped bypass for branch-guard
- [Branch Guard Smart Mode](branch-guard-smart-mode.md) — smart-mode protection for `dev`/`draft` branches
- ask "audit guard" (`guard-audit` skill) — audit that guard coverage matches the taxonomy
- [Guard Suite Tutorial](../tutorials/TUTORIAL-guard-suite.md) — hands-on walkthrough
- [Guard Suite Design](guard-design.md) — architecture decisions and hook internals
