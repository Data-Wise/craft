# Codex Delegation Plugin for Claude

This page covers the Claude Code plugin `codex@openai-codex`, which hands work
from Claude Code to Codex. For Craft's restore, finish, and do skills inside
Codex, see [Craft OpenAI Skills](../guide/craft-openai.md). They are separate
plugins with different installation paths.

## What it does

Hands a coding task to OpenAI Codex through a shared runtime, for a second
implementation pass, a deeper root-cause dig, or when Claude Code itself is
stuck. Exposes the `codex:codex-rescue` agent.

## Setup

```bash
claude plugin install codex@openai-codex
```

No further config needed — the plugin starts a broker process per working
directory the first time it's used in that directory.

## When to Use This vs OpenCode

See the routing table in
[`TUTORIAL-opencode-mcp-plugin.md`](TUTORIAL-opencode-mcp-plugin.md#when-to-use-which-routing-table)
and [`SPEC-codex-opencode-delegation-2026-08-08.md`](https://github.com/Data-Wise/craft/blob/main/docs/specs/_archive/SPEC-codex-opencode-delegation-2026-08-08.md)
for the full rationale — short version: Codex for hard, well-scoped SWE tasks (deep bugs,
tricky refactors); OpenCode for one-shot questions or long background tasks.

## Always Monitor a Delegation (mandatory, not optional)

Never fire `codex exec`/`codex review` and silently wait. `--json` emits JSONL events —
hand this to the `Monitor` tool so it reports the terminal event + token usage only, not raw
logs. The four-step procedure and the templates for all three tools live in
[`TUTORIAL-opencode-mcp-plugin.md`](TUTORIAL-opencode-mcp-plugin.md#always-monitor-a-delegation-mandatory-not-optional).

```bash
LOG="${TMPDIR:-/tmp}/codex-exec.jsonl"
codex exec --json "<task>" </dev/null 2>&1 | tee "$LOG" | while IFS= read -r line; do
  case "$line" in
    '{"type":"turn.completed"'*|'{"type":"turn.failed"'*|'{"type":"error"'* )
      echo "[codex] $(echo "$line" | cut -c1-400)" ;;
  esac
done
echo "[codex] exited"
```

Match the start of the line only: `item.completed` events can carry a nested
`"type":"error"` for mere warnings, which a looser match reports as failures. Close stdin
(`</dev/null`) or `codex exec` may wait on it under a background runner.

If the inline `usage` numbers read all-zeros, the real total is in a *child* rollout file
under `~/.codex/sessions/**/rollout-*.jsonl` — find the one whose `parent_thread_id` matches
the run's own `thread_id` and grep for `"type":"token_count"`.

## Gotchas

1. **One broker per cwd, not global.** Each project directory that uses
   Codex gets its own `app-server-broker.mjs` process with its own Unix
   socket (`/var/folders/.../cxc-*/broker.sock`). Don't expect one broker to
   serve multiple projects.
2. **Brokers linger after use.** They show up in `ps aux` as
   `node .../app-server-broker.mjs serve --cwd <path>` and don't
   auto-exit when idle — check for stray ones with
   `ps aux | grep app-server-broker` if you're auditing background
   processes.
3. **Invoke it by intent, not by name.** Say "get a second opinion from
   Codex" or "this is stuck, hand it off" rather than trying to call the
   agent directly — the `codex-rescue` agent is meant to trigger
   proactively when Claude Code is stuck.
