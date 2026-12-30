# Tutorial: Guard Suite

A hands-on walkthrough of the Guard Suite. By the end you will have:

- Installed the three guard hooks
- Triggered a YELLOW announcement and a RED confirmation
- Muted a guard for 30 minutes
- Checked guard state
- Applied the `spec` profile for spec-only work
- Run the guard tests

**Prerequisites:** a craft checkout, `jq` on your PATH. Run the scripts below from the root of the checkout.

---

## Step 1: Install the Guards

The Guard Suite ships as three PreToolUse hooks. The install script registers them in your Claude Code settings and creates the registry file.

- `branch-guard` protects `main` and asks before risky operations on `dev`.
- `no-switch-guard` announces or asks before branch switches.
- `reference-scope-guard` warns about file names in `~/.claude/reference/`. It never blocks.

```bash
bash scripts/install-guards.sh
```

On a first install, the output includes these lines (with your full home path):

```text
✓ branch-guard.sh installed to ~/.claude/hooks/
✓ no-switch-guard.sh installed to ~/.claude/hooks/
✓ reference-scope-guard.sh installed to ~/.claude/hooks/
✓ Registered branch-guard in ~/.claude/settings.json
✓ Registered no-switch-guard in ~/.claude/settings.json
✓ Registered reference-scope-guard in ~/.claude/settings.json
✓ Created guards.json registry at ~/.claude/guards.json

Guards installed.
```

Verify the install:

Ask "guard status" (dev/git skill)

You should see a numbered table of the guards, each marked `🛡️ enabled`, plus the registry path.

All guards active. You are protected.

---

## Step 2: See the Guards in Action

### Trigger a YELLOW announcement

With a clean working tree, ask Claude to switch to `dev`:

```
switch to dev
```

Claude will run `git switch dev`. Before the switch executes, no-switch-guard fires and emits a YELLOW announcement:

```text
🔀 no-switch-guard: switching to 'dev' (clean tree, existing branch) — allowed. Heads-up so your next command isn't on the wrong branch.
```

The switch proceeds without confirmation. YELLOW operations are just noted, not blocked. You see the announcement in the model's response and the branch changes normally.

### Trigger a RED confirmation

Switching onto `main` always asks, even with a clean tree. Ask Claude to switch to `main`:

```
switch to main
```

Claude will attempt `git switch main`. No-switch-guard fires and emits a RED permission prompt:

```text
Switch ONTO 'main' detected. main/master is protected — approve only if you intend to be on it (no edits/commits there).

To mute this guard: ask "disable no-switch-guard" (dev/git skill)
```

The switch does not proceed until you answer. Decline to cancel. The working tree is unchanged.

---

## Step 3: Mute a Guard

Sometimes you know you'll be switching branches repeatedly and don't want to approve each one. Asking "guard disable no-switch-guard" turns the guard off until you enable it again. For a temporary bypass, mute the guards with a profile:

```
ask "guard profile yolo"
```

This mutes all guards for 30 minutes.

Now switch to `main`:

```
switch to main
```

The switch proceeds silently — no announcement, no confirmation. The guard checked the registry, saw `muted_until` is in the future, and returned GREEN immediately.

After your session, the mute expires automatically. No cleanup needed.

---

## Step 4: Check Guard State

At any point, check what is active:

```
ask "guard status"
```

During a mute, each muted guard shows `⚠️ muted (Nm)`, where N is the minutes left. After expiry, it shows `🛡️ enabled` again. A guard you turned off shows `⛔ disabled`.

To re-enable guards immediately without waiting for expiry:

```
ask "guard profile focus"
```

---

## Step 5: Use Profiles for Spec-Only Work

The `spec` profile is designed for the common pattern of doing spec or doc work on `dev` while needing to freely read branches for context.

Set the spec profile:

```
ask "guard profile spec"
```

This keeps `branch-guard` enabled and mutes `no-switch-guard` for 30 minutes.

`branch-guard` stays active — `main` is still blocked, and risky operations on `dev` still ask. But `no-switch-guard` is muted, so reading `feature/*` branches, checking out old commits, and running `git restore --staged` all proceed without confirmation prompts.

When you are done with spec work, return to full protection:

```
ask "guard profile focus"
```

---

## Step 6: Audit Guard Coverage

The `test` action runs `tests/test_branch_guard.sh` and `tests/test_no_switch_guard.sh`, if they are present in the repository.

```
ask "guard test"
```

It reports pass, fail or missing for each script. This is useful after upgrading craft or modifying hook scripts.

To find false positives and get proposed `branch-guard.json` changes, ask
naturally (`guard-audit` skill):

```
ask "audit guard"
```

---

## Step 7: Classify Operations with Dry-Run Mode

`branch-guard.sh` and `no-switch-guard.sh` support a `--classify` flag (or `GUARD_DRY_RUN=1` env var).
In this mode the hook reads one operation as JSON on stdin and prints the tier it would get, without executing anything.

This is useful for:

- **Verifying** that a guard update didn't change expected behavior
- **Auditing** what a guard would do in a given repo before committing
- **Debugging** unexpected guard behavior

Run it on either hook directly:

```bash
# Via env var
echo '{"tool_name":"Write","tool_input":{"file_path":"test.py"},"cwd":"'"$(pwd)"'"}' | \
  GUARD_DRY_RUN=1 bash scripts/branch-guard.sh

# Via --classify flag (equivalent)
echo '{"tool_name":"Write","tool_input":{"file_path":"test.py"},"cwd":"'"$(pwd)"'"}' | \
  bash scripts/branch-guard.sh --classify
```

Each command prints one line for that operation. For a new `test.py`, it starts with `ALLOW: New .py file on dev: test.py` on `dev` and with `BLOCK:` on `main`.

- `branch-guard` prints `ALLOW`, `ASK` or `BLOCK`.
- `no-switch-guard` prints `ALLOW`, `YELLOW` or `ASK`.
- A muted or disabled `no-switch-guard` prints `SKIP`. A muted or disabled `branch-guard` prints nothing.

Or ask for a command to be explained. This runs it through both hooks and shows the two results in one table:

```text
ask "guard explain git switch main"
```

---

| Action | Command |
|--------|---------|
| Check status | `ask "guard status"` |
| List all guards | `ask "guard list"` |
| Enable all | `ask "guard profile focus"` |
| Mute all 30m | `ask "guard profile yolo"` |
| Spec mode | `ask "guard profile spec"` |
| Re-enable one | `ask "guard enable no-switch-guard"` |
| Disable one | `ask "guard disable no-switch-guard"` |
| Explain a command | `ask "guard explain git switch main"` |
| Classify (env var) | `GUARD_DRY_RUN=1`, with JSON on stdin (see Step 7) |
| Classify (flag) | `--classify`, with JSON on stdin (see Step 7) |
| Run guard tests | `ask "guard test"` |

---

## Troubleshooting

**Guards not firing after install**

Check that the hooks are registered:

```bash
grep -A3 "PreToolUse" ~/.claude/settings.json | grep guard
```

If missing, re-run `bash scripts/install-guards.sh`.

**`jq: command not found` warning**

Install jq:

```bash
brew install jq       # macOS
apt install jq        # Debian/Ubuntu
```

Without jq, `no-switch-guard` allows everything and the installer skips the `settings.json` registration. `branch-guard` falls back to Python. Install jq to get full protection.

**Registry unreadable warning**

Check for JSON syntax errors:

```bash
jq . ~/.claude/guards.json
```

If jq reports an error, the file is corrupt. Move it away and run the installer again. The installer creates the registry when it is missing:

```bash
mv ~/.claude/guards.json ~/.claude/guards.json.bad
bash scripts/install-guards.sh
```

---

## Next Steps

- [Guard Suite Guide](../guide/guard-suite.md) — full reference for all guard behaviors
- [Guard Suite Design](../guide/guard-design.md) — hook internals and architecture
- [Branch Guard Smart Mode](../guide/branch-guard-smart-mode.md) — commit protection on dev/draft
