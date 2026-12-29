# Guard Suite Design

Architecture notes for the two-hook safety system. See [Guard Suite Guide](guard-suite.md) for user-facing documentation.

---

## Why Two Separate Hooks

The Guard Suite uses two PreToolUse hooks (`branch-guard.sh` and `no-switch-guard.sh`) rather than one monolithic guard. The reason is rooted in the Claude Code hook output contract.

### Two distinct emission mechanisms

**`branch-guard.sh` — model-mediated confirm pattern**

Branch-guard protects commit/push operations. When it fires, it writes a `[CONFIRM]` block to stderr and exits with code 2. The Claude Code runtime sees exit code 2, blocks the call, and surfaces the stderr content to the model. The model then presents the confirmation to the user in natural language.

```bash
# branch-guard emission (stderr + exit 2)
echo "[CONFIRM] Force push on dev. Allow?" >&2
exit 2
```

This pattern is correct for commit/push because the model needs to synthesize context (what branch, what files, why blocked) before presenting the decision.

**`no-switch-guard.sh` — platform-native permission decision**

No-switch-guard protects branch-switch, checkout, restore, and worktree operations. When it fires, it emits a `permissionDecision` JSON object on stdout. The Claude Code runtime reads this JSON directly and renders a native permission prompt — bypassing the model entirely.

```bash
# no-switch-guard emission (stdout JSON)
jq -nc --arg r "$1" \
  '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",permissionDecisionReason:($r + "...")}}'
```

This pattern is correct for switch/restore operations because they need a low-latency yes/no without model round-trip overhead. Dirty-tree switches and destructive restores are time-sensitive: the user needs to respond before the operation has a chance to proceed.

**Why merging them would break things**

If both guards were merged into one script, the script would need to choose one emission contract. Choosing stderr + exit 2 would make switch/restore confirmations go through the model (slower, wordy). Choosing stdout JSON would make commit/push confirmations bypass model context (less informative). Keeping them separate preserves the right contract for each operation class.

---

## Hook Precedence

Both hooks are registered as PreToolUse hooks in Claude Code settings. Claude Code runs matching hooks in parallel, so neither one runs "first", and one hook's block does not stop the other from running. A block from either hook stops the command.

Because of this, each operation class belongs to one guard. For operations that only no-switch-guard covers (branch switches, restores), branch-guard exits 0 and no-switch-guard makes the decision.

---

## The jq Quirk: `false // true → true`

The registry is read with `jq`. A subtle trap exists with the `enabled` field.

In jq, the `//` operator is an "alternative" that returns the right side when the left side is `false` or `null`. This is different from most languages where `false || true` returns `true` only when the left side is falsy but not when it is literally `false` — in jq, `false` is falsy for `//`.

```
$ echo '{"enabled": false}' | jq '.enabled // true'
true   # WRONG — this would ignore an explicit false
```

**Consequence:** if the guards read `enabled` with a `// true` fallback to handle missing fields, `"enabled": false` in the registry would be silently ignored and the guard would activate anyway. Disabling a guard would have no effect.

**The fix:** guards read `enabled` without any fallback:

```bash
enabled=$(jq -r '.guards["no-switch-guard"].enabled' ~/.claude/guards.json)
```

The guard turns itself off only when the value is exactly `false`.

Missing field: guard stays active. Explicit `false`: disabled. Explicit `true`: active.

---

## The `--staged` Exclusion on `git restore`

`git restore` has two very different behaviors:

| Invocation | What it does | Harm tier |
|------------|--------------|-----------|
| `git restore --staged <file>` | Moves file from staging area back to working tree (un-stages). Does NOT touch working-tree content. | GREEN |
| `git restore --staged --worktree <file>` | Un-stages the file and discards its working-tree changes. | RED |
| `git restore <file>` | Discards working-tree changes from `<file>` (restores them from the index). Irreversible without stash. | RED |

No-switch-guard allows `--staged` (or `-S`) only when `--worktree` (or `-W`) is absent:

```bash
if printf '%s' "$cmd" | grep -Eq 'restore[[:space:]].*(--staged|[[:space:]]-S)' \
   && ! printf '%s' "$cmd" | grep -Eq 'restore[[:space:]].*(--worktree|[[:space:]]-[A-Za-z]*W)'; then
  : # staged-only restore — not destructive, allow
else
  ask "Destructive restore detected ..."
fi
```

This distinction is important for daily use. The model frequently runs `git restore --staged` to un-stage files before a commit (a benign, reversible operation). Without the `--staged` exclusion, every un-stage would trigger a RED confirmation prompt, making the guard annoying in normal workflows.

---

## Phase A vs Phase B

The Guard Suite shipped in two phases. Phase A is what is currently in the codebase. Phase B is deferred work.

### Phase A (shipped)

- `no-switch-guard.sh` — new hook, full harm taxonomy, registry reads
- `branch-guard.sh` — duplicate restore/checkout checks removed (now owned by no-switch-guard)
- `~/.claude/guards.json` — registry schema and defaults
- `skills/dev/git/SKILL.md` — guard management, Operation 12 (7 actions; folded from `commands/git/guard.md`, 2026-07 v4 consolidation)
- `skills/guard-audit/SKILL.md` — extended with guard-suite checks
- `.claude-plugin/skills/validation/guard-consistency.md` — new validation skill

### Phase B (deferred)

- `scripts/harm-classify.sh` — shared classification core that both guards call. Currently each guard has its own inline harm-tier logic. Extracting to a shared script would reduce duplication but adds a dependency between two hooks that currently have no shared state. Deferred until there is a third guard that would benefit from the shared classifier.
- Harm taxonomy unit tests — isolated test harness for the classifier logic, separate from the dogfood suite.
- Per-repo registry overrides — allow a repo's `.claude/guards.json` to merge with the global `~/.claude/guards.json` (precedence: repo wins).

---

## The `muted_until` Timestamp Format

The `muted_until` field uses ISO 8601 UTC format:

```
YYYY-MM-DDTHH:MM:SSZ
```

Example: `"2026-06-19T14:30:00Z"`

**Why not Unix epoch?** Epoch integers are harder to inspect in the raw JSON. The ISO format lets you open `~/.claude/guards.json` and immediately see when the mute expires.

**Comparison logic:**

```bash
_now=$(date -u +%s)
# BSD date first, GNU `date -d` fallback (Linux/CI)
_until=$(date -u -j -f "%Y-%m-%dT%H:%M:%SZ" "$_guard_muted" +%s 2>/dev/null || date -u -d "$_guard_muted" +%s 2>/dev/null || echo 0)
if [[ "$_now" -lt "$_until" ]]; then
  # Still muted
  exit 0
fi
```

The guard converts both times to epoch seconds before comparing. It tries BSD `date` first and falls back to GNU `date -d`. A value neither can parse becomes `0`, so the guard is treated as not muted.

---

## Registry File Location

`~/.claude/guards.json` is a user-level file, not a repo-level file. This is intentional:

- Guard preferences are personal (one developer's `yolo` profile should not affect a teammate)
- The registry persists across worktrees and repos without needing to be committed
- A missing registry is safe because the guards stay active — it does not need to be tracked

If a future Phase B adds per-repo overrides, the merge order will be: global `~/.claude/guards.json` → repo `.claude/guards.json` → CLI flags.

---

## Relationship to `branch-guard.sh` Smart Mode

`branch-guard.sh` has a "smart mode" that activates when the repo has a `dev` or `draft` branch. In smart mode, the guard notes new code files on `dev`/`draft` once per session and allows them. It asks before destructive commands such as a force push, `git reset --hard`, `git clean -f`, or a remote branch delete. Commits to `main` stay blocked.

Smart mode is entirely within `branch-guard.sh` and is unaffected by the Guard Suite split. No-switch-guard does not participate in smart-mode decisions. The two guards have orthogonal scopes:

- `branch-guard.sh` — what you commit and where
- `no-switch-guard.sh` — where you move and what you restore

---

## See Also

- [Guard Suite Guide](guard-suite.md) — user-facing documentation
- [Guard Suite Tutorial](../tutorials/TUTORIAL-guard-suite.md) — hands-on walkthrough
- [Branch Guard Smart Mode](branch-guard-smart-mode.md) — smart-mode details
