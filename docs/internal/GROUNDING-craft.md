# Grounding prompt: craft plugin work

Paste this at the start of a fresh session to re-establish context before diving into craft work.

---

This session is about **craft**, a Claude Code plugin, and only that repo. Do not touch other repos unless asked.

**What craft is:** a 48-command, 41-skill, 2-agent Claude Code plugin (`.claude-plugin/plugin.json`) for general dev-tools workflow automation — git, docs, site, testing, CI, distribution, release pipeline, plus ADHD-friendly features (brainstorming, task management, spec capture). It is its own git repo with its own conventions, distinct from any other repo on the machine.

**Git workflow (read `CLAUDE.md` in the repo root for full detail, this is the critical part):**

```
main (protected) ← PR only, never direct commits
  ↑
dev (integration) ← plan here, branch from here
  ↑
feature/* (worktrees) ← all implementation work
```

Always start from `dev`. Never commit directly to `main`. Never write feature code directly on `dev` — branch first. Verify branch with `git branch --show-current` before any edit.

**Status tracking:** `.STATUS` (root) is the live ADHD-format status file — dense, single-line-per-field, append-only session log at the bottom (`✅ Session <date> (...)`). Read it first to know what's in flight. `docs/specs/SPEC-*.md` holds locked-decision design docs (look at a recent one for the exact format before writing a new one — locked-decisions table, dimensioned sections, status/date/driver header line). `docs/adr/ADR-*.md` holds architecture decisions with consequences sections worth reading before touching anything they govern (especially ADR-002, the deprecated-command-rich-body pattern).

**Verification scripts that matter, always run before claiming something is done:**

- `./scripts/validate-counts.sh` — command/skill/agent counts match `plugin.json`
- `./scripts/bump-version.sh --verify` — separately checks `docs/REFCARD.md`'s own count claim
- `./scripts/docs-staleness-check.sh --json` — nav completeness, count consistency, skill/agent doc coverage, cross-doc freshness
- `python3 -m pytest tests/` — full suite is over 2,600 tests; if sandboxed with a short tool timeout, chunk by file list and run in parallel (`-n 4` via pytest-xdist) rather than trusting a partial run
- `python3 governance/checks/status_drift.py .` — `.STATUS` claims match git/manifest reality

**If git fails inside a sandboxed shell:** some sandboxes cannot delete files under `.git/` (lock files, temporary objects, worktree metadata), so `git worktree add` and `git commit` fail with "Operation not permitted". The repo is fine. Run the same git command from a normal shell on the machine instead of working around it with low-level git commands.

**Before assuming `git push` is safe:** check `git log origin/<branch>..<branch> --oneline` first — `dev` has had local-only unpushed commits sit around before (a squash merge once swallowed some). Don't assume the local checkout is in sync with origin.

**Before doing real work:** check `.STATUS` for in-flight branches and the "Next Action" block at its top, check for any open `docs/specs/SPEC-*.md` relevant to the task, and check git branch state before editing anything. Also worth a quick `gh pr list` / `gh issue list` — `.STATUS` can lag actual GitHub state by a session or two.
