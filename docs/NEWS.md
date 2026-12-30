# News

Release announcements and notable changes for the Craft plugin.

---

## v4.9.0 — nested skills load, safer branch cleanup

**Released:** 2026-12-29 · **Type:** Minor

### Highlights

- **Nested skills now load** — Claude Code looks only in `skills/<name>/`, and 28 of craft's 41
  sit one folder deeper, so commands such as `/craft:restore` could not load the skills they rely on.
  `plugin.json` now lists them.
- **Leftover stashes are reported** — `/craft:restore`, `/craft:finish` and git sync list stashes,
  which exist only on one machine. Restore and git sync also say `No upstream` for a branch that is
  not linked to a remote branch.
- **`/craft:finish` works in any repo** — it also checks `CLAUDE.md`, `AGENTS.md` and memory, and
  updates `.STATUS` and the roadmap.
- **Safer branch triage** — every branch gets a verdict with its evidence, and a delete is offered
  only when the work is proven to be in the base branch and the branch has not moved since the scan.
- **Commands work outside the craft repo** — `repo-triage`, `brainstorm`, `finish`, `grill`, `refine`,
  `code:command-audit` and `code:skill-standards` now find their own instructions in any repo.
- **Stricter CI** — Dependabot PRs merge only after CI passed on their exact commit, and 35
  branch-guard tests now also run on pull requests.

See [CHANGELOG](CHANGELOG.md) for the full list.

---

## v4.8.2 — MCP SDK patch

**Released:** 2026-10-31 · **Type:** Patch

### Highlights

- **MCP SDK 1.32.2** — the bundled `@modelcontextprotocol/sdk` moves from 1.32.1 to
  1.32.2 (build, smoke and validate checks green).
- **Shorter `AGENTS.md`** — now a working contract; the detail lives in the Codex
  reference outside the repo.

---

## v4.8.1 — restore guidance and dependency checks

**Released:** 2026-10-31 · **Type:** Patch

### Highlights

- **Better restore guidance** — `/craft:restore` prioritizes issues and suggestions by impact,
  evidence, ownership, holds, and dependencies, and suggests repository/task session titles
  (renaming only on an explicit request). The Codex `craft-restore` skill resolves the selected
  checkout and separates cached refs from stale handoffs, staying read-only.
- **Dependency checks restored** — the retained dependency-helper checks work again after the demo
  command moved to Folio, with an explicit trusted `CRAFT_DEMO_SPEC` and an isolated test fixture.
- **Craft OpenAI 0.1.1** — packaged with the restore improvements, plus the reviewed markdownlint update.

See [CHANGELOG](CHANGELOG.md) for the full list.

---

## v4.8.0 — plugin eval harness

**Released:** 2026-10-04 · **Type:** Minor

### Highlights

- **Plugin eval harness** — `scripts/run-evals.sh` wraps `claude plugin eval` with safe defaults
  (no publish, a cost cap, a private output directory), with 11 skill trigger evals, 11
  command-routing evals, and 3 body cases. See the [eval harness guide](guide/eval-harness.md).
- **Lint baseline** — `ruff check .` is clean under a pinned rule set; 296 findings fixed across
  88 files, including two real bugs (a missing `import yaml` and a bare `except:`).
- **Safer release gates** — in release mode a missing pytest or coverage tool now fails the
  coverage validator instead of skipping, and a rename note is no longer reported as a stale command.

See [CHANGELOG](CHANGELOG.md) for the full list.

---

## v4.7.0 — Craft OpenAI workflow skills + branch-guard updates

**Released:** 2026-09-29 · **Type:** Minor

### Highlights

- **Skills-first Codex workflows** — `craft-restore`, `craft-do`, and `craft-finish` are available
  through the `craft-openai` package, with local installation and usage documented on the site.
- **Branch-guard improvements** — synced command behavior and remediation details with cc-config,
  including clearer confirmations and safer force-delete/push-refspec detection.
- **Release reliability** — expanded regression coverage above the 90% release threshold and fixed
  CLAUDE.md updater replacement handling and allowlist reset ownership.

See [CHANGELOG](CHANGELOG.md) for the full list.

---

## v4.6.1 — docs accuracy pass + pinned MCP server

**Released:** 2026-09-23 · **Type:** Patch

### Highlights

- **Three docs pages that 404'd now build** — an unanchored `exclude_docs` pattern had silently
  dropped `/craft:orch:drive` and `/craft:orch:workflow` (and a stale exclude hid
  `VALIDATOR-BEST-PRACTICES`), with a new test so a nav page can't be excluded again.
- **Install instructions that actually work** — the "recommended" `claude plugin add github:…`
  command never existed; every quick-start now uses the marketplace install.
- **Command reference pages rebuilt from source** — 15 pages showed a fake `[mode]` argument;
  a new generator fills them from each command's real arguments and examples.
- **README rewritten for v4** — accurate 48 commands / 41 skills / 2 agents, and its Version
  footer can no longer drift.
- **`mcp-mermaid` pinned to 0.4.1** — no more silent upgrades of the bundled MCP server.
- **Delegation docs** — verified Monitor templates for Codex and OpenCode.

See [CHANGELOG](CHANGELOG.md#461-2026-09-23) for the full list.

---

## v4.6.0 — prose-staleness checks, hardened same day

**Released:** 2026-08-15 · **Type:** Minor

### Highlights

- **Two new prose-staleness checks in `docs-staleness-check.sh` Phase 7**
  ([#334](https://github.com/Data-Wise/craft/pull/334)) — a release-date consistency check and a
  count-prose check scoped to four structured line shapes, closing a blind spot where
  `CLAUDE.md`'s stale "8 agent definitions" read GREEN for five minor releases.
- **Hardened the same day** ([#335](https://github.com/Data-Wise/craft/pull/335)) after a
  high-effort review found 9 defects (2 HIGH) in #334's initial ship. The release-date check was
  redesigned from a single git-tag authority — unreachable in CI and nonexistent at release time
  — to cross-file consistency, then promoted to `error` once a clean live-repo run confirmed it.
  The count-prose matcher's boundary handling was fixed so hyphenated compounds and markdown-bold
  badges both classify correctly.
- **Teaching Mode feature removed** — dead since the v4 command-prune split craft's teaching
  surface out to the `scholar` plugin.

---

## v4.5.0 — repo-triage skill + ecosystem-tool tutorials

**Released:** 2026-08-07 · **Type:** Minor

### Highlights

- **New `repo-triage` skill** ([#328](https://github.com/Data-Wise/craft/pull/328)) — batch-grounds
  open GitHub issues and stale worktrees/branches against current repo state, offers confirmed
  (never automatic) deletion/closure with itemized evidence, and sorts the remainder into
  grill-ready / plan-ready / defer buckets.
- **8 new ecosystem-tool cheat-sheet tutorials** — Codex, Remember, ADHD Mode, Token Optimizer,
  Security Guidance, Claude HUD, Dropbox, and Agent Skills.
- **9 fixes**, notably: `branch-guard` no longer mis-parses compound `git push` refspecs
  ([#326](https://github.com/Data-Wise/craft/pull/326)), squash-merged branches now force-delete
  through a confirm gate instead of silently no-op-ing or hard-blocking, and
  `craft-repo` cwd-detection is tightened to require `plugin.json` specifically
  ([#324](https://github.com/Data-Wise/craft/pull/324)).

---

## v4.4.2 — preflight-check skill identity fix + Python 3.14 pin

**Released:** 2026-07-27 · **Type:** Patch

### Highlights

- **`preflight-check` skill made reachable by its declared identity** ([#316](https://github.com/Data-Wise/craft/issues/316)) —
  its skill directory didn't match its declared `name: preflight-check`, so directory-based skill
  discovery couldn't find it. Moved to its canonical `skills/preflight-check/` path; `/craft:check`'s
  public argument contract is unchanged. New recursive fixture-backed identity tests inventory
  every command/skill directory-vs-frontmatter mismatch and command/skill name collision
  plugin-wide, rejecting new or drifted debt; 8 pre-existing mismatches and 3 intentional shim
  collisions are explicitly ledgered as owned debt through v5.0.0.
- **Test automation now targets the stable Python 3.14 series** — added a local `.python-version`
  pin, aligned every GitHub Actions Python runtime, and added a policy test that prevents
  workflow pins from drifting apart (skips rather than fails on a contributor's non-3.14 local
  interpreter).

---

## v4.4.1 — branch-guard 2>&1 fix + docs-drift patches

**Released:** 2026-07-26 · **Type:** Patch

### Highlights

- **`branch-guard.sh`'s `2>&1`/`1>&2` false-positive fixed in the repo's canonical copy** — a
  command like `git commit -m "...(7 -> 9)" 2>&1` was being misdetected as file creation. The fix
  was live on the installed hook but never ported to `scripts/branch-guard.sh`, leaving
  `test_repo_copy_matches_installed` red and the bug reintroducible on reinstall. Now ported,
  with two regression tests.
- **`--refine` command-count drift fixed** — `docs/help/refine-flag.md` said 7 commands
  (actually 9) and was missing `/craft:plan` and `/craft:smart-help`;
  `docs/reference/COMMAND-PARAMETERS.md` was missing `smart-help`'s `refine` row. A new dogfood
  test guards the help doc against the same drift class going forward.
- **`docs/index.md` and `docs/NEWS.md` synced** — the "Latest" info box was still describing
  v4.3.0's content under a v4.4.0 label, and NEWS.md had no v4.4.0 entry at all.

---

## v4.4.0 — smart-help --refine + exhaustive Default Policy table

**Released:** 2026-07-26 · **Type:** Minor · **PR:** [#313](https://github.com/Data-Wise/craft/pull/313)

### Highlights

- **`smart-help` declares `--refine`** (D7) — opt-in, default-OFF, closing the last dangling item
  on #268's prompt-refiner umbrella (originally from `SPEC-interactive-commands-2026-06-25.md`
  §8).
- **`prompt-refiner`'s Default Policy table is now exhaustive and file-path-keyed** — fixed 3
  stale display names (`workflow:brainstorm`, `orchestrate`, `orchestrate:workflow`) and added 2
  live callers the table was silently missing (`commands/plan.md`, `commands/arch/plan.md`). A
  new dogfood test (`test_refine_default_policy_table_exhaustive`) keeps it from drifting again.

### Notes

Issue #268's other two proposed items (named "Copy for elsewhere" destinations, `--scope global`)
and #266 (multi-round grill mode) were grilled, then killed on adversarial review before
implementation — see `docs/specs/GRILL-prompt-refiner-remaining-2026-07-26.md`'s amendment for
the reasoning.

---

## v4.3.0 — Guard-Bypass Escape Hatch + Reference-Scope Guard

**Released:** 2026-07-25 · **Type:** Minor · **PRs:** [#305](https://github.com/Data-Wise/craft/pull/305), [#306](https://github.com/Data-Wise/craft/pull/306)

### Highlights

- **`CRAFT_GUARD_ALLOW_DEV_EDIT`** (#281) — closes a self-referential deadlock: creating the
  `.claude/allow-once`/`allow-dev-edit` branch-guard bypass marker was itself gated by the guard it
  was meant to bypass. Reuses the `CRAFT_GUARD_ALLOW_FORCE_DELETE` (#168) env-var
  pre-authorization pattern.
- **`reference-scope-guard.sh`** (#286, NEW) — advisory-only PreToolUse hook warning (never
  blocking) when a Write/Edit targets `~/.claude/reference/` with a non-conforming filename.
  Shares `install-guards.sh` and the `guards.json` registry with `branch-guard`/`no-switch-guard`.

See the [full changelog](CHANGELOG.md) for details.

---

## v4.2.0 — /craft:finish Rename + Homebrew CI Gate Repair

**Released:** 2026-07-19 · **Type:** Patch (breaking rename, no version-major bump) · **PR:** [#296](https://github.com/Data-Wise/craft/pull/296)

**BREAKING:** `/craft:done` renamed to `/craft:finish` ([ADR-006](adr/ADR-006-done-renamed-to-finish.md))
— matches the existing zsh `finish` alias, no back-compat shim. Command count unchanged (48; a
rename, not an addition).

### Highlights

- **`/craft:finish`** replaces `/craft:done` everywhere — the old slash entry point no longer resolves.
- **`/craft:restore` docs corrected** — its spec/report status fixed from `DRAFT` to `SHIPPED` (it had
  already shipped in v4.1.0, below — this NEWS page itself was one of the places that correction never
  reached until now).
- **Homebrew tap recovery** — `homebrew-tap`'s `main` gained branch protection since
  `homebrew-release.yml` was last touched, breaking the automated formula push; recovered manually,
  fixed the workflow to push via a bot-branch PR instead of a direct push, and closed 2 latent
  CI-gate bugs surfaced in `homebrew-tap` along the way.

See the [full changelog](CHANGELOG.md) for details.

---

## v4.1.0 — /craft:restore + /craft:refine Confirm-Flow Fix

**Released:** 2026-07-17 · **Type:** Minor · **PR:** [#295](https://github.com/Data-Wise/craft/pull/295)

### Highlights

- **`/craft:restore`** (NEW) — combines git-activity recap (`dev/git` skill) with `.STATUS`-based
  session recap (`adhd-workflow` skill) into one read-only "restore my context" entry point.
  Replaces the deleted `git-recap`/`recap` commands. See the
  [architecture doc](architecture/craft-restore-pipeline.md).
- **`/craft:refine` confirm-flow fix** — the fenced refined-prompt block + 4-way confirm
  (Execute now / Copy for elsewhere / Edit first / Skip) design was locked but never implemented;
  now shipped across all 5 `--refine` callers plus the standalone command.
- **Full post-v4.0.0 doc-staleness cleanup** — 47→48 count-drift sweep across ~35 files, mermaid
  diagram health score 82.3→100.

See the [full changelog](CHANGELOG.md) for details.

---

## v4.0.0 — Folio Split

**Released:** 2026-07-16 · **Type:** Major (breaking) · **PR:** [#294](https://github.com/Data-Wise/craft/pull/294)

### Highlights

- **BREAKING: docs/publishing surface extracted** to the new standalone [`folio`](https://github.com/Data-Wise/folio)
  plugin — 24 commands, 6 agents, 6 skills moved out. See
  [docs/MIGRATION-v4.md](https://github.com/Data-Wise/craft/blob/main/docs/MIGRATION-v4.md) for the
  full command migration table.
- **Counts: 94→47 commands / 45→41 skills / 8→2 agents.**
- **Guard suite hardening bundled** — `cd`-target resolution across compound Bash commands,
  `guards.json` write-race lock, orchestrate-dispatch self-containment (closes 4 live false
  positives).
- **`ci-bash-suites` validator** — closes the gap where `/craft:check` never ran the shell test
  suites CI invokes directly (pytest doesn't collect them).

See the [full changelog](CHANGELOG.md) for details.

---

## v2.61.1 — Guard Suite Consolidation

**Released:** 2026-07-08 · **Type:** Patch · **PR:** [#272](https://github.com/Data-Wise/craft/pull/272)

The branch-guard and no-switch-guard systems are now unified under a single
skill-driven operations layer. Four stale shims were thinned and 62 new tests
added.

### Highlights

- **`--classify` / `GUARD_DRY_RUN=1`** — ground-truth output for both guard
  hooks, useful for testing and debugging guard rules without side effects.
- **Portable `sedi()` wrapper** — detects GNU/BSD sed at runtime; replaces all
  inline `sed -i` calls for cross-platform compatibility.
- **`baseline.json`** — drift detection for guard configuration state.
- **4 stale shims thinned** — `git/branch.md`, `git/clean.md`, `git/status.md`,
  `git/sync.md` reduced to redirect-only stubs.

### Documentation

- 3 orphan docs archived to `docs/archive/`.
- `VALIDATOR-BEST-PRACTICES.md` added to nav with corrected `.claude-plugin`
  paths.
- Tutorial and refcard contents updated for PR #270 and #272 features.

See the [full changelog](CHANGELOG.md) for details.

---

## v2.61.0 — Token-Usage Reduction & Post-Release Follow-ups

**Released:** 2026-07-06 · **Type:** Minor · **PRs:** [#232](https://github.com/Data-Wise/craft/pull/232), [#270](https://github.com/Data-Wise/craft/pull/270)

Cuts the always-loaded orchestration path by moving procedure out of
commands/agents and into skills that load conditionally. Introduces the
`command-skill-token-efficiency` skill for future authoring.

### Highlights

- **Orchestration token reduction** — `/refine` 631→42 lines, `/brainstorm` split
  with 4→2 decision points, `orchestrator-v2.md` 1473→1212 lines.
- **Model-pinned orchestrator agents** — `sonnet`/`haiku` for the first time.
- **Dead agent-dispatch removed** from `/craft:do` and `/release`.
- **`verify-surfaces.sh --report-only` / `--version`** — never-blocking
  drift inspection for release-state verification.
- **`release-rollback.md` runbook** — manual per-surface undo steps for a bad
  release.

See the [full changelog](CHANGELOG.md) for details.

---

## v2.60.0 — Command Namespace Reorganization

**Released:** 2026-07-05 · **Type:** Minor

Major namespace cleanup: root-level promotions, `orchestrate` → `orch` rename,
`ci:` consolidation, and dead commands removed.

### Highlights

- **Root promotions** — `/craft:next`, `/craft:done`, `/craft:refine`,
  `/craft:brief`, `/craft:brainstorm` promoted from `workflow:`.
- **`orchestrate` → `orch`** — renamed across ~110 files.
- **`docs:generate` router** — unified entry point for all 9 doc generators.
- **`task:` namespace** — `task-cancel`/`task-output`/`task-status` dedicated.
- **`/craft:quota` deleted** — logic folded into `/craft:orch` Step 1.5.

See the [full changelog](CHANGELOG.md) for details.

---

## Older Releases

For releases prior to v2.60.0, see the [Changelog](CHANGELOG.md) or
[Version History](VERSION-HISTORY.md).
