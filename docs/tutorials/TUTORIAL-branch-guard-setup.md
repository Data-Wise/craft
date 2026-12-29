# Tutorial: Branch Guard Setup

> **Set up teaching-first branch protection in 5 minutes**
> **Difficulty:** Beginner | **Time:** 5 minutes | **Prerequisites:** Git, Claude Code

---

## What You'll Learn

1. Install the branch guard hook
2. Verify it works on each branch type
3. Customize protection with config file
4. Use bypass mechanisms when needed

---

## Step 1: Install the Hook

The branch guard is a Claude Code PreToolUse hook — a shell script that runs before every tool call.

### Option A: Install Script (Recommended)

From the root of a craft checkout, run:

```bash
bash scripts/install-guards.sh
```

The script installs three hooks in `~/.claude/hooks/`: branch-guard, no-switch-guard and reference-scope-guard. It registers them in `~/.claude/settings.json` (this needs `jq`) and creates `~/.claude/guards.json`. For branch-guard alone, run `bash scripts/install-branch-guard.sh`.

Verify the hook exists:

```bash
ls -la ~/.claude/hooks/branch-guard.sh
# Should show the file with execute permissions
```

### Option B: Manual Installation

Copy the hook script to your Claude Code hooks directory:

```bash
# Create hooks directory
mkdir -p ~/.claude/hooks

# Copy from a craft checkout
cp /path/to/craft/scripts/branch-guard.sh ~/.claude/hooks/branch-guard.sh

# Make executable
chmod +x ~/.claude/hooks/branch-guard.sh
```

### Register the Hook

Do this only for Option B. The install script registers the hook for you. Add to your Claude Code settings (`~/.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "/bin/bash ~/.claude/hooks/branch-guard.sh",
            "timeout": 5000
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "/bin/bash ~/.claude/hooks/branch-guard.sh",
            "timeout": 5000
          }
        ]
      }
    ]
  }
}
```

These are the entries the install script writes. The hook runs before every Edit, Write and Bash call.

---

## Step 2: Verify Installation

### Test on Main Branch

```bash
cd your-project
git checkout main

# Try to edit a file — should be BLOCKED
# Claude will see:
#   ╔═══════════════════════════════════════════════════════╗
#   ║ BRANCH PROTECTION                                     ║
#   ╠═══════════════════════════════════════════════════════╣
#   ║ Cannot edit files on main.                            ║
#   ║ → git checkout dev                                    ║
#   ╚═══════════════════════════════════════════════════════╝
```

### Test on Dev Branch

```bash
git checkout dev

# Edit existing file — should be ALLOWED (LOW risk)
# Write new .py file — should be ALLOWED, with a note the first time (LOW risk)
# Write .md file — should be ALLOWED (LOW risk)
```

### Test on Feature Branch

```bash
git checkout -b feature/test-guard

# Everything should be ALLOWED — no restrictions
# Write new files, edit anything, push freely
```

### Quick Smoke Test

Run this to verify all three branch types:

```bash
# From your project root
echo '{"tool_name":"Write","tool_input":{"file_path":"test.py"},"cwd":"'"$(pwd)"'"}' | \
  bash ~/.claude/hooks/branch-guard.sh 2>&1; echo "Exit: $?"
```

Expected results by branch:

- `main` → Exit: 2 (blocked)
- `dev` → Exit: 0 (allowed, with a `[guard]` note the first time)
- `feature/*` → Exit: 0 (allowed)

---

## Step 3: Understand Auto-Detection

By default, the guard auto-detects protection levels:

```text
Repository has 'dev' branch?
├─ Yes → main=block-all, dev=smart
└─ No  → main=block-all only
```

Feature branches (`feature/*`, `fix/*`, `hotfix/*`, `refactor/*`, `chore/*`, `docs/*`, `test/*`) are unrestricted, except that `rm -rf .git` and `git branch -D` ask for confirmation on every branch.

### What "Smart" Means on Dev

| Action | Risk | Result |
|--------|------|--------|
| Edit existing `.py` | LOW | Allowed (note first time) |
| Write new `.py` | LOW | Allowed (note first time) |
| Write `.md` | LOW | Always allowed |
| Write in `tests/` | LOW | Always allowed |
| `git push --force` | MEDIUM | `[CONFIRM]` prompt |
| `git reset --hard` | MEDIUM | `[CONFIRM]` prompt |

---

## Step 4: Customize (Optional)

### Per-Project Config

Create `.claude/branch-guard.json` in your project root to override auto-detection:

```bash
mkdir -p .claude
cat > .claude/branch-guard.json << 'EOF'
{
  "main": "block-all",
  "dev": "smart",
  "staging": "smart"
}
EOF
```

Only branches listed in the config are protected. Everything else is unrestricted.

### Protection Levels

| Level | Behavior |
|-------|----------|
| `block-all` | Hard block everything (main) |
| `smart` | 3-tier risk classification (recommended for dev) |
| `block-new-code` | Alias for `smart` (backward compatible) |
| `confirm` | Alias for `smart` |

### Add to .gitignore

The session files should not be committed:

```bash
# Add to .gitignore
echo '.claude/allow-dev-edit' >> .gitignore
echo '.claude/allow-once' >> .gitignore
echo '.claude/guard-session-counts' >> .gitignore
echo '.claude/branch-guard-dryrun' >> .gitignore
```

The config file (`.claude/branch-guard.json`) **should** be committed — it's project configuration.

---

## Step 5: Using Bypass Mechanisms

### One-Shot Approval (Most Common)

When the guard shows a `[CONFIRM]` prompt, tell Claude whether to go ahead. The one-shot marker `.claude/allow-once` lets one action through on a smart-protected branch. The guard deletes the marker when it is used, or ignores it after 5 minutes, and then resumes protection.

```text
Guard: [CONFIRM] git reset --hard on dev. Allow?
You: Yes
→ Action proceeds
→ Next action is protected again
```

### Session Bypass (Bulk Work)

For merge conflicts or maintenance requiring many protected operations:

```text
# Bypass protection (dev/git skill — ask naturally)
ask "unprotect for a merge conflict"

# Do your work — branch protection is off (`rm -rf .git` and `git branch -D` still ask)
# Edit files, write new code, etc.

# Re-enable when done
ask "protect"
```

### Dry-Run Mode (Testing)

See what the guard would block without actually blocking:

```bash
# Enable dry-run
touch .claude/branch-guard-dryrun

# Guard will log "[DRY-RUN] branch-guard would block: ..." but allow everything
# Check stderr for what would have been blocked

# Disable dry-run
rm .claude/branch-guard-dryrun
```

---

## Step 6: Check Guard Status

### Via git status (dev/git skill)

Asking "git status" shows guard information:

```text
ask "git status"
# Output includes:
# │ Guard: smart (3 confirms) · one-shot: inactive  │
```

### Via protect --show (dev/git skill)

See detailed protection status:

```text
ask "show protection status"
# Shows:
# - Current protection level
# - Session counter (confirms this session)
# - One-shot marker status
# - Bypass status
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Guard not triggering | Check `~/.claude/settings.json` has the hook registered |
| Guard blocking everything | Verify you're on the right branch (`git branch --show-current`) |
| `jq: command not found` | Install jq (`brew install jq`) or the hook falls back to Python |
| Permission denied | `chmod +x ~/.claude/hooks/branch-guard.sh` |
| Config not loading | Verify `.claude/branch-guard.json` is valid JSON (`jq . .claude/branch-guard.json`) |
| Session counter stale | Delete `.claude/guard-session-counts` or ask "reset protection counters" (dev/git skill) |
| Need to bypass everything | ask "unprotect for maintenance" (dev/git skill) |

---

## What's Next?

- Read the [Smart Mode Guide](../guide/branch-guard-smart-mode.md) for detailed risk classification
- Check the [Quick Reference Card](../reference/REFCARD-BRANCH-GUARD.md) for at-a-glance lookup
- Learn the [Git Feature Workflow](../workflows/git-feature-workflow.md) that the guard supports
- Review [Safety Rails](https://github.com/Data-Wise/craft/blob/dev/skills/dev/git/references/safety-rails.md) for progressive trust philosophy

---

## Summary

```text
1. Install hook → ~/.claude/hooks/branch-guard.sh
2. Register in settings.json (PreToolUse matchers: "Edit|Write" and "Bash")
3. Auto-detects: main=block-all, dev=smart, feature=unrestricted
4. Customize with .claude/branch-guard.json (optional)
5. Approve [CONFIRM] prompts for one-shot access
6. ask "unprotect" (dev/git skill) for bulk bypass
7. ask "protect" (dev/git skill) to re-enable
```
