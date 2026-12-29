# Craft Plugin - Version History

> **Evolution of Craft**: From command automation tool to intelligent orchestration platform

**This timeline stops at v2.61.1 (2026-07-08).** For later releases, including 3.x and 4.x, see
[CHANGELOG.md](CHANGELOG.md) and [NEWS.md](NEWS.md). Command names below are the ones in use at the time.

---

## Release Timeline

### v2.61.1 (2026-07-08) — Patch: Guard Suite Consolidation

**Status:** Released
**Stats:** 115 commands | 45 skills | 8 agents | 2056+ tests passing

- Guard suite consolidated into `skills/dev/git/` (PR #272): `guard.md`/`protect.md` replaced
  by skill-driven operations layer with `baseline.json` drift detection.
- `--classify` / `GUARD_DRY_RUN=1` ground-truth mode added to both guard hooks.
- Portable `sedi()` wrapper replaces inline `sed -i` for GNU/BSD compatibility.
- 4 stale shims thinned, 3 orphan docs archived, 62 new tests added.

### v2.61.0 (2026-07-06) — Minor: Token-Usage Reduction & Post-Release Follow-ups

**Status:** Released
**Stats:** 115 commands | 45 skills | 8 agents | 1994 tests passing

### v2.38.2 (2026-06-15) — Patch: surfaces/branch-guard hardening

**Status:** Released
**Stats:** 112 commands | 39 skills | 8 agents | 1801 tests passing

- `verify-surfaces.sh` now **blocks** on a corrupt (present-but-unparseable) craft-controlled
  surface instead of silently warning.
- `cache-prune.sh` no longer leaks version-named symlinks; `aggregator-sync.sh` rejects a flag
  swallowed as a value; `branch-guard.sh` probes the integration branch in a subshell (no CWD change).

### v2.38.1 (2026-06-15) — Patch: green main CI + surfaces-tooling fixes

**Status:** Released
**Stats:** 112 commands | 39 skills | 8 agents | 1801 tests passing

- Fixed the post-v2.38.0 **red main CI** — branch-guard dogfood payload-format tests are now
  branch-aware (block-all on main, allow on dev/feature).
- `cache-prune.sh` no longer risks deleting real/installed versions (semver-only filter +
  force-keep the installed version).
- `verify-surfaces.sh` git-tag leg now compares the latest release tag to the source of truth
  (it was a structural no-op that could never flag drift).

### v2.38.0 (2026-06-15) — Multi-Surface Release + Branch-Guard `draft`

**Status:** Released
**Stats:** 112 commands | 39 skills | 8 agents | 1801 tests passing

- **Multi-surface release engine** — `verify-surfaces.sh` asserts one version across all surfaces
  (marketplace, git tag, tap formula, brew, Code registry, + Data-Wise aggregator); **blocks** on
  craft-controlled drift, **warns** on Desktop. Wired as release Step 13.6.
- **`cache-prune.sh`** (Step 13.7) — GCs stale `local-plugins` version dirs, keeping current + 2.
- **Data-Wise aggregator marketplace** — add once → every Data-Wise plugin on Code + Desktop/Cowork
  (`Data-Wise/claude-plugins`); `aggregator-sync.sh` keeps entries current.
- **Branch-guard `draft` = `dev`** — research repos' `draft` branch now gets full integration-branch
  protection (#158); CI runs the branch-guard suites (#159); detection consolidated (#160).

> _Note: v2.36.0 and v2.37.0 timeline entries are not yet backfilled here (pre-existing gap)._

### v2.35.0 (2026-06-03) — Spec-Driven Drive + Prompt Refinement

**Status:** Released
**Stats:** 109 commands | 38 skills | 8 agents | 130 tests passing

- `/craft:orchestrate:drive` — spec-driven autonomous implementation loop wrapping the native `/goal` turn-loop + `drive-engine` skill (file-scoped dispatch) with a **real verify gate** as the authoritative "done"; stops at verified-green and prints the PR command (never auto-opens).
- `--refine` flag on `/brainstorm`, `/craft:do`, `/craft:orchestrate`, `/craft:plan:feature`, `/craft:arch:plan` — sharpens the prompt before the command acts, via the new `prompt-refiner` skill (replaces the deprecated `/refine`).
- Docs/drift cleanup: regenerated hub + REFCARD command tables from `_discovery.py` (removed fabricated commands), consolidated the dual skills-agents catalog, swept stale counts site-wide.

### v2.32.1 (2026-05-10) — Infrastructure: durable Homebrew release auth

**Status:** Released
**Stats:** 108 commands | 26 skills | 8 agents | 112 tests passing

- Migrated `homebrew-release.yml` from PAT (HOMEBREW_TAP_GITHUB_TOKEN, expired) to GitHub App auth via `actions/create-github-app-token@v1`
- Inlined the `update-homebrew` job (replaces `workflow_call` to homebrew-tap reusable workflow); always uses canonical manifest+regen pattern
- 4 sibling-plugin migration PRs opened (aiterm, flow-cli, atlas, mcp-bridge) for the same App-auth pattern; issue #130 tracks deferred himalaya-mcp + nexus-cli
- Updated `commands/dist/homebrew.md` setup guide to recommend GitHub App over PAT
- Removed unused `auto_merge` workflow_dispatch input

### v2.32.0 (2026-05-09) — GitHub-side branch protection + hook contract fix

**Status:** Released
**Stats:** 108 commands | 26 skills | 8 agents | 112 tests passing

- New `/craft:git:protect-baseline` — GitHub-side branch protection (PR required, no force-push, no delete) as defense-in-depth companion to local hook
- Fixed `pretooluse.py` silent no-op — hook was reading env vars Claude Code never sets; now reads stdin JSON contract
- 348-ref cross-reference sweep — 4 parallel agents added missing See Also entries across 49 command files
- macOS portability fix — `protect-baseline.sh --help` (GNU-only `head -n -2` replaced with portable `awk`)
- Site refresh — git command tables expanded 5→10, added 5 missing CI badges, two-layer protection model documented
- 25 command help files — added missing `category:` frontmatter

### v2.30.0 (2026-02-26) - Unified Release Watch v2 & CI Stability

**Status:** Released
**Stats:** 107 commands | 26 skills | 8 agents | 112 tests passing

- Unified release-watch v2 — Code + Desktop tracking with `--product` flag, CHANGELOG parser, 24h cache, auto-fix proposals
- Pinned markdownlint-cli2 (0.14.0) and markdown-link-check (3.12.2) to eliminate CI flakiness
- 37 new tests across 7 test classes, 5 new documentation files
- Fixed bump-version.sh sed delimiter collision on hub.md count updates

### v2.29.0 (2026-02-26) - Complete Docs Help Pages & Branch Guard Fix

**Status:** Released
**Stats:** 107 commands | 26 skills | 8 agents | 112 tests passing

- 17 new docs help pages for all `/craft:docs:*` sub-commands
- Complete reference table in docs hub, consolidated navigation
- Branch guard false positive fix for feature branches

### v2.28.0 (2026-02-25) - Desktop Release Pipeline and Post-Release Sweep

**Status:** Released

**Highlights:**

- **Desktop app release pipeline:** Homebrew Cask distribution for Tauri desktop apps with multi-arch DMG builds, local-first SHA256, and 3-zone cask update model
- **Post-release sweep script:** Tier 2+ drift detection for stale version strings, counts, and content in secondary docs
- **`/craft:dist:homebrew cask`** subcommand: auto-detect Tauri projects, build serial multi-arch, generate and update cask files
- **Documentation improvements:** command routing flowchart, skills coverage fixes, nav completeness, broken link fixes

**Stats:** 107 commands | 26 skills | 8 agents | 112 tests passing

---

### v2.27.0 (2026-02-21) - Mermaid MCP Validation Pipeline

**Status:** Released

**Highlights:**

- **Mermaid MCP validation pipeline:** 12-rule validation engine, auto-fix with reverse-order processing, health score metric (0-100)
- **Pre-commit hook:** Mermaid syntax errors caught automatically on commit
- **MCP integration:** mcp-mermaid server for diagram validation, SVG rendering, and NL creation
- **Release pipeline hardening:** CI concurrency groups, badge validation, formula desc checks, downstream verification (Steps 11-13)
- **Documentation:** Mermaid Authoring Guide, updated release workflow docs

**Stats:** 107 commands | 26 skills | 8 agents | 109 tests passing

---

### v2.26.0 (2026-02-21) - Mermaid MCP Validation Pipeline (Pre-release)

**Status:** Superseded by v2.27.0

**Stats:** 107 commands | 26 skills | 8 agents | 109 tests passing

---

### v2.25.0 (2026-02-21) - Release Watcher & Command Sync

**Status:** Released

**Highlights:**

- **Release watcher:** `/craft:code:release-watch` fetches Claude Code releases via GitHub API
- **Command audit:** `/craft:code:command-audit` validates all frontmatter against schema
- **Desktop watch:** `/craft:code:desktop-watch` tracks Claude Desktop releases
- **Sync features:** `/craft:code:sync-features` chains tools into prioritized action plan

**Stats:** 107 commands | 26 skills | 8 agents | 74 core tests

---

### v2.24.0 (2026-02-20) - Claude Code v2.1.49 Integration

**Status:** Released

**Highlights:**

- **Agent platform features:** `background: true` on doc agents, `memory: project` and `skills` on orchestrator-v2
- **E2E test suite:** 21 tests validating cross-component wiring
- **Dogfood test suite:** 28 tests running craft's own scripts against the live repo
- **Multi-repo workflow guide:** 484-line guide for cross-repo worktree coordination

**Stats:** 107 commands | 26 skills | 8 agents | 62 core tests

---

### v2.22.2 (2026-02-19) - Bump-Version Feature & Documentation Overhaul

**Status:** Released

**Highlights:**

- **bump-version.sh:** Automated version bumping across 13 files with dry-run, verify, and counts-only modes
- **CI status dashboard:** Cross-repo CI monitoring command and reference card
- **Documentation cleanup:** Fixed stale ORCHESTRATE reference, corrected spec/test counts, rebuilt skills-agents pages

---

### v2.22.1 (2026-02-19) - Documentation Overhaul & Test Fixes

**Status:** Released

**Highlights:**

- **Tutorials index rebuilt:** 1 listed → 23, organized into 7 categories (Getting Started, Git, Testing, Documentation, Orchestration, Release, Infrastructure)
- **REFCARD tables expanded:** Tutorials 5→15, reference cards 5→14 with line counts
- **New REFCARD-INSIGHTS:** Consolidated quick-reference for insights, friction prevention, version sync
- **Dogfood test fix:** Branch guard verbosity-level assertions now handle full/brief/minimal encounter modes
- **CLAUDE.md layered docs:** Token budget breakdown, on-demand loading trigger explanation, budget enforcement
- **Stale fixes:** Footer versions, command counts, mkdocs nav, worktree syntax

**Stats:** 107 commands | 25 skills | 8 agents | 15 reference cards | 23 tutorials

---

### v2.22.0 (2026-02-19) - Unified Test System, CLAUDE.md Refactor & Friction Prevention

**Status:** Released

**Highlights:**

- **Unified test commands:** 7 old commands → 3: `/craft:test` (runner), `/craft:test:gen` (generator), `/craft:test:template` (manager)
- **Jinja2 template engine:** `utils/test_generator.py` auto-detects project type and renders test suites from 27 templates across 4 project types (plugin, zsh, cli, mcp)
- **Pytest infrastructure:** 25 markers for two-dimensional filtering (tier + domain), shared conftest.py fixtures, shared helpers.py utilities
- **Layered CLAUDE.md Architecture**: Restructured from flat ~8300 tokens/session to layered ~4000 tokens/session. Reference material loads on-demand from `.claude/reference/`.
- **ReferenceFileGenerator**: New class in `claude_md_sync.py` with `--generate-reference` flag.
- **Instruction Health Check**: New check in `/craft:check` validates count accuracy, line budget, reference file freshness.
- **Session-End Sync**: `/workflow:done` now runs CLAUDE.md staleness check and .STATUS auto-refresh at session completion.
- **Version Sync**: Three-layer protection (PreToolUse hook, pre-commit hook, `/craft:check`) prevents version drift across project files.
- **Friction Detection in `/craft:check`**: Four new checks — stale reference scan, hook conflict audit, CLAUDE.md health, version consistency.
- **CI Monitoring Loop**: New Step 6.5 in `/release` pipeline polls CI, diagnoses failures, and auto-fixes safe categories.
- **Doc Sync Automation**: `/workflow:done` drift detection, `--headless` flag for CI, GitHub Actions safety net after merge.
- **Codebase cleanup:** 52 commands got YAML frontmatter, 66 test files got pytest markers, 9 test files migrated from CheckResult to native assertions

**Stats:** 107 commands | 25 skills | 8 agents | 27 templates | 4 project types

---

### v2.21.0 (2026-02-16) - Orchestrate Pipeline & Insights Lifecycle

**Status:** Released

**Highlights:**

- **`/craft:orchestrate:plan` Command**: New pipeline from spec → ORCHESTRATE → worktree. Discovers specs, parses phases, generates session-ready ORCHESTRATE files with friction prevention, and creates worktrees for isolated development.
- **`/craft:insights` Command**: Generates usage pattern reports from session facets data. Aggregates friction patterns, goal categories, and CLAUDE.md suggestions. Supports `--format html|terminal|json` and `--since <days>` filtering.
- **Brainstorm → Orchestrate Pipeline**: New Step 6 in brainstorm offers ORCHESTRATE + worktree creation after spec capture, connecting the full workflow: brainstorm → spec → ORCHESTRATE → worktree → implement → PR.
- **Brainstorm Insights Integration**: New Step 1.8 checks session insights for relevant past friction patterns before brainstorming. Surfaces known risks and prior approaches. Auto-adds "Known Risks" to spec generation.
- **Worktree Types Taxonomy**: Consistent 4-type system (Manual, Pipeline, Swarm, Cross-Repo) documented across REFCARD, orchestrate command, worktree reference, and tutorials.
- **Swarm Clarity**: Enhanced `--swarm` documentation with practical dry-run examples, ORCHESTRATE file agent mapping, and when-to-use decision guidance.
- **Cross-Command Integration**: Insights wired into `/craft:do` routing, `/craft:hub` discovery, and `/craft:check --context` mode.
- **Insights Lifecycle**: Full documented flow from sessions → facets → insights → CLAUDE.md rules + ORCHESTRATE friction prevention + brainstorm context.

**New Files:**

| File | Purpose |
|------|---------|
| `commands/orchestrate/plan.md` | Spec → ORCHESTRATE → worktree pipeline command |
| `commands/workflow/insights.md` | Session insights report command |

**Updated Files:**

| File | Changes |
|------|---------|
| `commands/workflow/brainstorm.md` | Added Step 6 (orchestration) and Step 1.8 (insights integration) |
| `commands/orchestrate.md` | Added Worktree Types taxonomy, swarm examples, decision guidance |
| `commands/do.md` | Added insights report routing |
| `commands/hub.md` | Added `/craft:insights` and `/craft:orchestrate:plan` entries |
| `commands/check.md` | Added insights integration to `--context` mode |
| `docs/REFCARD.md` | Added pipeline section with Mermaid, worktree types, insights lifecycle |
| `docs/guide/getting-started.md` | Added "Complex Feature Workflow" section |
| `docs/guide/orchestrator.md` | Added "When to Use What" comparison table |
| `docs/guide/insights-improvements-guide.md` | Added Workflows 7-9 with insights lifecycle Mermaid diagram |
| `docs/guide/interactive-commands.md` | Added end-to-end pipeline example |
| `docs/reference/REFCARD-GIT-WORKTREE.md` | Added "Worktree Types" section |
| `docs/tutorials/TUTORIAL-worktree-setup.md` | Added "After Brainstorm" section |

**Pipeline Flow (new end-to-end):**

```text
/brainstorm "topic" → SPEC.md → /orchestrate:plan → ORCHESTRATE.md → worktree → implement → PR
```

**Stats:** 107 commands | 25 skills | 8 agents

---

### v2.20.0 (2026-02-15) - Homebrew Refactor: Security, Subcommands & Release Hardening

**Status:** Released

**Highlights:**

- **Workflow Security Hardening**: Env indirection for script injection prevention, `sha256sum` on CI, `--retry 3`, 64-char SHA guard in `homebrew-release.yml`
- **Subcommand Consolidation**: 8 → 6 subcommands — renamed `validate` → `audit` (with `--build` flag), folded `token` into setup Step 4, dropped `release-batch`, expanded `deps` with inter-formula graph and system deps matrix
- **Formula Name Mapping**: `.craft/homebrew.json` config with 3-priority lookup chain (config → git remote → basename fallback)
- **Release Skill Hardening**: Step 10 (Homebrew tap update) with config lookup, `shasum -a 256` (macOS-portable), `ruby -c` syntax validation, SHA guard
- **New Documentation**: Homebrew Automation Guide (310 lines), Homebrew Setup Tutorial, Homebrew Quick Reference Card

**Stats:** 109 commands | 25 skills | 8 agents | ~1575 tests passing

---

### v2.19.0 (2026-02-14) - Marketplace & Insights-Driven Improvements

**Status:** Released

**Highlights:**

- **Marketplace Distribution**: First-class `dist:marketplace` command for publishing to Claude Code marketplace (`marketplace.json`)
- **Insights-Driven Improvements**: Guard audit skill, insights apply skill, autonomous releases, context-only checks
- **Guard Audit Skill**: 5-step pipeline analyzing branch-guard.sh for false positives (read-only)
- **Insights Apply Skill**: Extracts CLAUDE.md suggestions from `/insights` reports and applies via sync pipeline
- **Release `--autonomous` Flag**: Unattended release pipeline with `--admin` safety warnings
- **Check `--context` Flag**: Context-only mode detecting dev phase without running validators
- **Worktree `validate` Action**: Health checks for branch tracking, remote sync, and stale detection
- **Orchestrate `--swarm` Flag**: Unlimited parallel agents for large-scale tasks
- **PreToolUse Hook**: Python hook warning when file operations target paths outside current worktree

**Stats:** 109 commands | 25 skills | 8 agents | ~1575 tests passing

---

### v2.18.0 (2026-02-14) - Insights-Driven Improvements

**Status:** Released

**Highlights:**

- **Guard Audit Skill**: 5-step audit pipeline for branch-guard.sh (read-only analysis, never modifies)
- **Insights Apply Skill**: Extracts CLAUDE.md suggestions from /insights reports, applies via sync pipeline
- **Release `--autonomous` Flag**: Full unattended release pipeline with auto-confirm checkpoints
- **Check `--context` Flag**: Context-only mode that detects dev phase and shows relevant context without running validators
- **Worktree `validate` Action**: Validates worktree health (branch tracking, remote sync, stale detection)
- **PreToolUse Hook**: Python hook that warns when file operations target paths outside current worktree
- **Orchestrate `--swarm` Flag**: Unlimited parallel agents for large-scale tasks (no concurrency cap)
- **Smart Help Updates**: Context-aware suggestions now include guard-audit and insights-apply
- **Do Routing Updates**: Smart router recognizes guard audit and insights apply patterns
- **Hub Updates**: Command and skill counts updated, new entries for guard-audit and insights-apply

**New Files:**

| File | Purpose |
|------|---------|
| `skills/guard-audit/SKILL.md` | Branch guard audit skill (5-step pipeline) |
| `skills/insights-apply/SKILL.md` | Insights-to-CLAUDE.md apply skill |
| `.claude-plugin/hooks/pretooluse.py` | Worktree path validation hook |
| `tests/test_insights_improvements_e2e.sh` | 30 e2e tests for new features |
| `tests/test_insights_improvements_dogfood.py` | 59 dogfood tests for new features |

**Updated Files:**

| File | Changes |
|------|---------|
| `skills/release/SKILL.md` | Added `--autonomous` flag for unattended releases |
| `commands/check.md` | Added `--context` flag for context-only mode |
| `commands/git/worktree.md` | Added `validate` action for worktree health checks |
| `commands/orchestrate.md` | Added `--swarm` flag for unlimited parallelism |
| `commands/smart-help.md` | Added guard-audit and insights-apply suggestions |
| `commands/do.md` | Added routing patterns for new skills |
| `commands/hub.md` | Updated counts and added new skill entries |

---

### v2.17.0 (2026-02-13) - Branch Guard v2: Smart Mode with Progressive Trust

**Status:** Released

**Highlights:**

- **Smart Mode**: Replaces binary block/allow with 3-tier risk classification (LOW/MEDIUM/HIGH)
- **Fade-to-Brief Learning**: Teaching verbosity decreases over session (full → brief → minimal)
- **One-Shot Approval**: `[CONFIRM]` prompts create single-use bypass markers automatically
- **Destructive Command Detection**: Catches `git reset --hard`, `checkout --`, `restore`, `clean -f`
- **Critical File Protection**: Guards `.env`, `.pem`, `.key`, `.secret`, `branch-guard.json`
- **Bash Write-Through Detection**: Catches file creation via `>`, `tee`, `cp` in shell commands
- **Universal Catastrophic Checks**: `rm -rf .git` blocked on ALL branches (HIGH risk)

**Risk Classification:**

| Risk | Behavior | Examples |
|------|----------|----------|
| **LOW** | Note on first encounter, then silent | Edit existing file, write markdown |
| **MEDIUM** | Teaching box + `[CONFIRM]` prompt | New code file, force push, destructive commands |
| **HIGH** | Hard block (never allowed) | Repository deletion |

**New Files:**

| File | Lines | Purpose |
|------|-------|---------|
| `docs/guide/branch-guard-smart-mode.md` | ~280 | Comprehensive smart mode guide |
| `docs/reference/REFCARD-BRANCH-GUARD.md` | ~200 | Quick reference card |
| `docs/tutorials/TUTORIAL-branch-guard-setup.md` | ~220 | Step-by-step setup tutorial |

**Updated Files:**

| File | Changes |
|------|---------|
| `scripts/branch-guard.sh` | ~700 lines — complete rewrite with smart mode |
| `commands/git/protect.md` | Added `--level`, `--show`, `--reset` flags |
| `commands/git/unprotect.md` | Added one-shot relationship documentation |
| `commands/git/docs/safety-rails.md` | Added progressive trust cross-reference |
| `docs/commands/git/protect.md` | Smart mode tiers, new flags |
| `docs/commands/git/unprotect.md` | One-shot vs session bypass comparison |
| `docs/commands/git/status.md` | Guard indicator with session counter |
| `docs/workflows/git-feature-workflow.md` | Branch guard integration section |

**Stats:**

- Hook: ~700 lines (up from ~290 in v2.16.0)
- New tests: 35 unit tests (84 total) + 31 e2e = 115 branch guard tests
- Total tests: ~1470
- New docs: 3 files (~700 lines)
- Updated docs: 5 files
- Commits: 5

**Release Skill (v2.17.0):**

- **`/craft:release`**: End-to-end release pipeline automation (13-step pipeline)
- **`--dry-run` / `-n`**: Preview release plan without side effects (HIGH risk level)
- **Version detection**: Priority cascade (plugin.json > package.json > git tag)
- **Semver suggestion**: Analyzes commit history (fix-only=patch, feat=minor, breaking=major)
- **Per-project-type checklists**: Craft, Python, Node, R package support
- **Reference files**: `release-checklist.md` with edge cases and version detection priority
- **Tests**: E2E bash tests + dogfooding Python tests
- **Docs**: Quick reference card, release pipeline tutorial, mkdocs navigation

---

### v2.15.0 (2026-02-06) - Brainstorm v2.5.0: Spec Simplification + Smart Questions

**Status:** Released ✅

**Highlights:**

- **Spec Simplification**: brainstorm.md reduced from 1,919 → 312 lines (84% reduction)
- **Context-Aware Smart Questions**: New `utils/brainstorm_context.py` scans project state before asking questions
- **Project-Type Question Extensions**: 12 new questions across 6 project types (R, Python, Node, Quarto, Plugin, Teaching)
- **Dynamic Questions**: Auto-generated questions based on matching specs, prior brainstorms, and test failures
- **Extracted Documentation**: 4 new reference files (question bank spec, power user tutorial, reference card, version history)

**New Files:**

| File | Lines | Purpose |
|------|-------|---------|
| `utils/brainstorm_context.py` | ~280 | Context scanning + smart question pre-filling |
| `docs/specs/SPEC-brainstorm-question-bank.md` | ~300 | Full question bank with all Q&A text + project-type extensions |
| `docs/tutorials/TUTORIAL-brainstorm-power-user.md` | ~230 | Advanced examples and patterns |
| `docs/reference/REFCARD-BRAINSTORM.md` | ~160 | Flowcharts and quick reference |
| `tests/test_brainstorm_context.py` | ~350 | 38 unit tests for context scanner |

**Smart Question Features:**

- `.STATUS` scanning: Pre-fills version info in technical questions
- Spec matching: Finds relevant specs by keyword search, offers "load as context?"
- Prior brainstorm detection: Offers to resume from previous brainstorm
- Failing test detection: Suggests addressing test failures first
- Project-type detection: Adds 2 specialized questions per project type

**Stats:**

- Brainstorm spec: 1,919 → 312 lines (-84%)
- New tests: 38 (all passing)
- Total tests: 1432
- New utility: ~280 lines Python
- Files changed: 8

---

### v2.14.0 (2026-02-05) - Unified Bash Formatting Library

**Status:** Released ✅

**Highlights:**

- **New Library**: `scripts/formatting.sh` (~180 lines) — shared bash library for box-drawing, colors, and ANSI-aware padding
- **Double/Single Box Styles**: `╔═╗` and `┌─┐` with auto-matching borders and consistent 63-char width
- **ANSI-Aware Padding**: `box_row` strips escape codes to calculate visible width, ensuring borders align with colored content
- **8 Box-Drawing Migrations**: install.sh, migrate-from-workflow.sh, convert-cast.sh, health-check.sh, consent-prompt.sh, dependency-installer.sh, dependency-manager.sh
- **15 Color-Only Migrations**: validate-counts, pre-release-check, batch-convert, repair-tools, 3 installers, tool-detector, version-check, sync-version, verify-phase1/2, install-hooks, test-fix-flag, pre-commit-markdownlint
- **Source Guard**: `_FMT_LOADED` variable prevents double-loading

**API Functions:**

| Function | Purpose |
|----------|---------|
| `box_header` | Double-line box top with title |
| `box_single` | Single-line box top with title |
| `box_row` | Content row with ANSI-aware padding |
| `box_separator` | Mid-box divider (matches current style) |
| `box_footer` | Close box and reset state |
| `box_table` | Column-padded table rows |
| `fmt_set_width` | Override default width (63) |
| `fmt_divider` | Standalone divider line |

**Documentation Added:**

- Formatting Library Guide (`docs/guide/bash-formatting-library.md`)
- Migration Tutorial (`docs/tutorials/TUTORIAL-formatting-migration.md`)
- Quick Reference Card (`docs/reference/REFCARD-FORMATTING.md`)
- Specification (`docs/specs/SPEC-styled-output-v2.14.0-2026-02-05.md`)

**Stats:**

- New tests: 74 (28 unit + 30 integration + 16 edge cases)
- Total tests: 1248
- Files changed: 24 (+1,100/-300)

**Branch:** `feature/styled-output` (PR #52)

---

### v2.13.1 (2026-02-05) - Plugin Loading Fix

**Status:** Released ✅

**Highlights:**

- **Plugin loading fix**: Moved `claude_md_budget` from `plugin.json` to `.claude-plugin/config.json` — Claude Code's strict schema rejects unrecognized keys
- **Homebrew formula**: Added dual-protection JSON cleanup in `post_install`

---

### v2.13.0 (2026-02-05) - Documentation Gap-Fill & Release Automation

**Status:** Released ✅

**Highlights:**

- 30 new documentation pages (beginner recipes, troubleshooting, command pages)
- Documentation: 98% → 99%
- Pre-release validation script (`scripts/pre-release-check.sh`)
- CI version-tag consistency check

---

### v2.12.0 (2026-02-05) - CLAUDE.md v3 Command Refactoring

**Status:** Released ✅

**Highlights:**

- Command consolidation (5→3): `init`, `sync`, `edit`
- Pointer templates, 4-phase sync pipeline, budget enforcement
- 71 new tests (51 unit + 9 integration + 11 audit)

---

### v2.11.0 (2026-02-03) - Test Suite Cleanup & CRAFT-001

**Status:** Released ✅

**Highlights:**

- Eliminated 236 pytest warnings, refactored 13 test files
- CRAFT-001 emoji-attribute spacing lint rule with 50 tests
- Test count: 847 → 1171

---

### v2.10.0 (2026-01-30) - Claude-MD Command Suite

**Status:** Released ✅

**Highlights:**

- 3 new CLAUDE.md commands + 4 deprecation aliases
- 7 utility modules (2,713 lines Python)
- 81 tests, 0.003s detection performance

---

### v2.9.0 (2026-01-29) - Command Behavior Enhancements

**Status:** Released ✅

**Highlights:**

- **"Show Steps First" Pattern**: All 4 most-used commands now show a plan before executing and ask for confirmation
- **Interactive Orchestration**: Mode selection via AskUserQuestion, task analysis display, wave checkpoints between agent groups
- **Worktree Auto-Setup**: Scope detection from branch name patterns, auto-creates ORCHESTRATE/SPEC/STATUS files
- **Post-Merge Pipeline**: `--post-merge` flag for docs:update with 5-phase detection and auto-fix workflow
- **Check Step Preview**: Mode-specific check lists with skip/dry-run options
- **Orchestrator-v2 Alignment**: Updated agent definition with Claude Code subagent constraints

**Commands Enhanced:**

| Command | Enhancement |
|---------|-------------|
| `/craft:orchestrate` | Mode selection, plan confirmation, wave checkpoints |
| `/craft:git:worktree` | Scope detection, auto-create workflow files |
| `/craft:docs:update` | `--post-merge` flag, 5-phase auto-fix pipeline |
| `/craft:check` | Step preview, mode-specific check lists |

**Documentation Added:**

- Interactive Commands Guide (`docs/guide/interactive-commands.md`)
- Interactive Orchestration Tutorial (`docs/tutorials/interactive-orchestration.md`)
- Interactive Commands Reference Card (`docs/reference/REFCARD-INTERACTIVE-COMMANDS.md`)
- Command Enhancement Spec (`docs/specs/SPEC-command-enhancements-2026-01-29.md`)

**Stats:**

- New tests: 145 (93 e2e + 52 orch handler)
- Total tests: 770+
- Files changed: 17 (PR #36)
- Lines: +3,329 / -287

**Branch:** `dev` (20 commits ahead of main)

---

### v2.8.1 (2026-01-28) - Markdown Lint Style Fixes

**Status:** Released ✅

**Highlights:**

- **Auto-Fixed 191 Files**: MD031, MD032, MD034, MD003 violations resolved
- **MD025 Fixes**: Fixed duplicate H1 headings in 6 files
- **MD060 Fixes**: Table alignment in 5 critical files (CLAUDE.md, README.md, commands/do.md)
- **Emoji-Aware Formatter**: Table padding accounts for emoji display width
- **Configuration Update**: Added `front_matter_title` to ignore YAML titles in MD025

**Stats:**

- Files modified: 191
- Tables formatted: 40 (in critical files)
- Heading fixes: 6 files
- Config additions: MD025 front_matter_title setting

**Key Changes:**

- Blank lines around code blocks and lists (MD031, MD032)
- Bare URLs wrapped with angle brackets (MD034)
- Setext headings converted to ATX style (MD003)
- Duplicate H1 → `## Implementation` in command files

**Release:** <https://github.com/Data-Wise/craft/releases/tag/v2.8.1>

---

### v2.8.0 (2026-01-25) - Markdown Linting Execution Layer

**Status:** Released ✅

**Highlights:**

- **Markdown Linting Execution Layer**: Bash script (`scripts/docs-lint.sh`) for markdown quality checks
- **Auto-Detect Tool Installation**: Global `markdownlint-cli2` or fallback to `npx`
- **MVP Features**: Basic linting (30+ rules), auto-fix (`--fix`), path targeting, pre-commit integration
- **Clear Roadmap**: Feature status table distinguishes v2.8.0 MVP from v2.9.0+ planned features
- **Production Ready**: All 706+ tests passing (100%), pre-commit hook validated

**Stats:**

- New execution script: `scripts/docs-lint.sh` (74 lines)
- Updated command: `commands/docs/lint.md` (execution layer documentation)
- Configuration: `.markdownlint.json` (30 rules enabled)
- Tests: 706+ tests all passing (100% pass rate)
- Implementation time: 40 minutes MVP

**MVP Features (v2.8.0):**

- Basic linting: Check markdown against 30+ configured rules
- Auto-fix: Apply safe fixes with `--fix` flag
- Path targeting: Check specific files or directories
- Tool detection: Global install detection or npx fallback
- Pre-commit integration: Works with existing git hooks

**Planned for v2.9.0+:**

- Styled output boxes (formatted with colors)
- Execution modes (debug, optimize, release)
- Interactive prompts (MD001, MD040 language detection)
- Language detection for code fences
- Rule expansion (30 → 42 rules)

**Key Files:**

- `scripts/docs-lint.sh` - Markdown linting execution script (74 lines)
- `commands/docs/lint.md` - Command documentation with trigger and feature status
- `RELEASE-v2.8.0.md` - Comprehensive release notes
- `.markdownlint.json` - 30 configured markdown rules
- `.pre-commit-config.yaml` - Pre-commit hook integration

**Usage Examples:**

```bash
# Basic linting
/craft:docs:lint

# Auto-fix issues
/craft:docs:lint --fix

# Check specific path
/craft:docs:lint docs/guide/
/craft:docs:lint README.md
```

**Implementation:**

- Execution layer bridges configuration and command documentation gap
- Auto-detection of tool installation (global or npx)
- Support for auto-fix workflow with confirmation
- Full pre-commit hook integration
- Backward compatible with existing workflows

**PR:** #34
**Merge Commits:** aaa1914 (dev) + e4a132d (main)
**Release Tag:** v2.8.0
**Files Changed:** 3 (+132 lines)

---

### v2.7.0 (2026-01-23) - Interactive Documentation Update System

**Status:** Released ✅

**Highlights:**

- **Interactive Documentation Update**: 9-category detection with category-level prompts
- **Smart Detection Engine**: 1,331 documentation issues found across craft project
- **Production-Ready Error Handling**: 22 tests for edge cases (corrupted files, unicode, binary data)
- **Comprehensive Testing**: 29 tests total (7 integration + 22 error handling), 100% passing
- **User Control**: Dry-run preview, category-specific updates, batch mode

**Stats:**

- New utilities: `docs_detector.py` (690 lines), `help_file_validator.py` (457 lines)
- New tests: 29 total (7 integration + 22 error handling), 100% pass rate
- Documentation: Tutorial (484 lines), reference card (244 lines), examples (254 lines)
- Real impact: 1,331 documentation problems detected (545 version refs, 289 command counts, 366 cross-refs)

**9 Detection Categories:**

1. Version references (545 found in craft)
2. Command counts (289 found)
3. Broken links
4. Stale examples
5. Missing help files (60 found)
6. Outdated status markers
7. Inconsistent terminology
8. Missing cross-references (366 found)
9. Outdated diagrams

**Key Features:**

- **Interactive Mode**: Category-level approval with AskUserQuestion integration
- **Dry-Run Preview**: `--dry-run` flag to preview changes without applying
- **Category-Specific**: `--category=NAME` to update only specific categories
- **Batch Mode**: `--auto-yes` for automated updates without prompts
- **Error Resilience**: Handles corrupted files, unicode errors, binary data gracefully

**Key Files:**

- `utils/docs_detector.py` - 9-category detection system (690 lines)
- `utils/help_file_validator.py` - 8-type help validation (457 lines)
- `tests/test_docs_utilities.py` - Integration tests (7 tests, 100% passing)
- `tests/test_docs_utilities_error_handling.py` - Error handling tests (22 tests, 100% passing)
- `docs/tutorials/interactive-docs-update-tutorial.md` - Step-by-step guide (484 lines)
- `docs/reference/REFCARD-DOCS-UPDATE.md` - Quick reference (244 lines)
- `docs/examples/docs-update-interactive-example.md` - Real-world walkthrough (254 lines)
- `docs/specs/SPEC-docs-update-interactive-2026-01-22.md` - Implementation spec

**Usage Examples:**

```bash
/craft:docs:update --interactive              # Category-level prompts (9 categories)
/craft:docs:update --category=version_refs    # Update only version references
/craft:docs:update --interactive --dry-run    # Preview without applying changes
/craft:docs:update --auto-yes                 # Batch mode (no prompts)
```

**Implementation:**

- Detection system with 9 specialized validators
- Graceful error handling for edge cases
- Production-ready with comprehensive test coverage
- Backward compatible with existing workflows
- No breaking changes to existing commands

**PR:** #32
**Merge Commit:** 0080e3d
**Files Changed:** 11 (+3,917/-179 lines)

---

### v2.5.1 (2026-01-19) - User Experience Enhancements

**Status:** Released ✅

**Highlights:**

- **Interactive Mode Prompt**: Enhanced `prompt_user_for_mode()` with fallback behavior
- **Error Handling**: Graceful orchestrator spawn failures with actionable suggestions
- **Mode Recommendations**: Smart mode selection based on complexity scores (0-10 scale)
- **Manual Testing**: Comprehensive 10-scenario testing checklist
- **Troubleshooting**: 6 detailed troubleshooting scenarios with solutions

**Gap Coverage:**
Addresses 4 of 12 gaps identified in v2.5.0 gap analysis:

- ✅ Gap #1 (HIGH): Interactive mode prompt stub implementation
- ✅ Gap #4 (MED): Error handling for orchestrator spawn failures
- ✅ Gap #10 (LOW): Manual testing checklist for interactive features
- ✅ Gap #5 (MED): User guidance for prompt failures

**Stats:**

- Enhanced file: `utils/orch_flag_handler.py` (complete rewrite with error handling)
- New tests: 15 tests (6 prompt + 5 error + 4 recommendation)
- Total tests: 51 (18 existing + 15 new + 18 integration)
- New checklist: `TESTING-CHECKLIST.md` (10 manual test scenarios)
- Documentation updates: troubleshooting section + VERSION-HISTORY + CLAUDE.md

**Key Files:**

- `utils/orch_flag_handler.py` - Enhanced with error handling and recommendations
- `tests/test_orch_flag_handler.py` - Added 15 new tests (51 total)
- `TESTING-CHECKLIST.md` - 10-scenario manual testing guide
- `docs/guide/orch-flag-usage.md` - Added comprehensive troubleshooting
- `CLAUDE.md` - Added orch guide reference

**Implementation:**

- `prompt_user_for_mode()`: Documents expected Claude Code behavior with fallback
- `spawn_orchestrator()`: Returns bool for error handling, try/except wrapper
- `handle_orchestrator_failure()`: User-friendly error messages with 4 suggestions
- `recommend_orchestration_mode()`: Complexity-based recommendations (0-3→default, 4-7→optimize, 8-10→release)
- Test coverage: 100% for new functions, maintains 95%+ overall

**Deferred to v2.6.0:**

- 8 remaining gaps (all low priority)
- Website documentation sync
- Integration with /craft:hub for mode recommendations
- Performance metrics for mode selection

---

### v2.5.0 (2026-01-19) - --orch Flag Integration

**Status:** Released ✅

**Highlights:**

- **--orch Flag**: Explicit orchestration mode for 5 commands
  - `/craft:do`, `/craft:workflow:brainstorm`, `/craft:check`
  - `/craft:docs:sync`, `/craft:ci:generate`
- **Mode Selection**: Interactive prompts when mode not specified
- **Dry-Run Support**: Preview orchestration without spawning agents
- **4 Orchestration Modes**: default, debug, optimize, release

**Stats:**

- New file: utils/orch_flag_handler.py (core handler)
- New tests: 36 tests (15 unit + 21 integration), 95% coverage
- Updated: 5 command files with --orch flag support
- Documentation: User guide + updates to CLAUDE.md and VERSION-HISTORY.md

**Key Files:**

- utils/orch_flag_handler.py (core orchestration logic)
- tests/test_orch_flag_handler.py (15 unit tests)
- tests/test_integration_orch_flag.py (21 integration tests)
- docs/guide/orch-flag-usage.md (user guide)
- commands/do.md, brainstorm.md, check.md, docs/sync.md, ci/generate.md

**Implementation:**

- Core handler: `utils/orch_flag_handler.py`
- 58 tests (unit + integration), 95% coverage
- Backward compatible (opt-in flag)
- No breaking changes to existing commands

---

### v2.4.0 (2026-01-18) - Brainstorm Question Control (Phase 1)

**Status:** Released ✅

**Highlights:**

- Phase 1 MVP: Question Control for brainstorming
- Colon notation: `d:5`, `m:12`, `q:3` for custom question counts
- Categories flag: `--categories` or `-C` to filter question types
- 8-category question bank (16 questions total)
- Unlimited questions with milestone prompts every 8 questions
- 53 unit tests, 24 integration tests, 100% coverage

**Stats:**

- Commands: 100 (100% implementation)
- Tests: 581+ (90%+ coverage)
- Question categories: 8 (requirements, users, scope, technical, timeline, risks, existing, success)

**Key Files:**

- commands/workflow/brainstorm.md (v2.4.0)
- tests/test_brainstorm_phase1.py (53 tests)
- tests/test_integration_brainstorm_phase1.py (24 tests)

**Brainstorm Spec Internal Evolution:**

| Spec Version | Changes |
|-------------|---------|
| v2.4.0 | Colon notation `d:5`, categories flag `-C`, milestone prompts, 8-category question bank |
| v2.3.1 | Three-layer argument system (depth/focus/action), single-letter shortcuts |
| v2.3.0 | Spec capture integration (`save` action), SPEC.md generation |
| v2.2.0 | `--save-spec` flag, Step 5.5 spec capture flow |
| v2.1.3 | AskUserQuestion compliance (two-question flow, max 4 options each) |
| v2.1.0 | Interactive menu UX (two-step depth + focus selection) |

---

### v1.24.0 (2026-01-18) - Hub v2.0: Zero-Maintenance Command Discovery

**Status:** Released ✅

**Highlights:**

- Hub v2.0 Zero-Maintenance Command Discovery system
- 3-layer progressive disclosure (Main → Category → Detail + Tutorial)
- Auto-detection from YAML frontmatter (eliminates manual maintenance)
- 52 tests (98% coverage), <2ms cached performance, 94% faster than target
- Dependency Management System (79 tests, 100% passing)
- Claude Code 2.1.0 Integration support
- Integration tests for 27 workflows (100% passing)

**Stats:**

- Commands: 99 (100% implementation)
- Documentation: 87% complete (3 gaps identified)
- Tests: 516+ (90%+ coverage)
- Hub v2.0 performance: 12ms uncached (vs 200ms target)

**Key Files:**

- commands/_discovery.py (680 lines)
- tests/test_hub_*.py (52 tests)
- docs/GAP-ANALYSIS-2026-01-18.md (comprehensive)

---

### v1.23.1 (2026-01-17) - Test Coverage & Build Cleanup

**Status:** Released ✅

**Highlights:**

- Test Coverage & Build Cleanup merge from dev to main
- 253 files changed, +30,857/-151,299 lines
- 92% test pass rate
- Website organization Phase 1 & 2 merged
- Broken link validation integration
- Teaching workflow system complete
- asciinema default GIF recording method

**Stats:**

- Commands: 97 (up from 92)
- New validators: 3 (test-coverage, broken-links, lint-check)
- Tests added: 160 (139 teaching + 21 linkcheck)
- Navigation reduced: 14+ → 6 sections (50% reduction)

---

### v1.23.0 (2026-01-17) - Documentation Quality Automation

**Status:** Released ✅

**Highlights:**

- /craft:docs:check-links with internal link validation
- /craft:docs:lint with markdown linting + auto-fix
- Broken link validation system with .linkcheck-ignore parser
- CI pre-commit hooks for document validation
- 21 comprehensive link validation tests

**New Commands:**

- /craft:docs:check-links (4 modes: quick, thorough, interactive, ci)
- /craft:docs:lint (markdown formatting, embedded rules)

**Files Changed:**

- 21 files, +4,609 lines
- Dependencies: markdown-link-check, markdownlint-cli2
- Test coverage: 100% of new code

**Impact:**

- Prevents broken links in production
- Auto-fixes 90% of formatting issues
- Eliminates manual documentation validation

---

### v1.22.0 (2026-01-17) - Teaching Workflow System

**Status:** Released ✅

**Highlights:**

- Teaching mode auto-detection (.flow/teach-config.yml)
- Preview-before-publish safe deployment workflow
- Semester progress tracking dashboard
- Content validation (syllabus, schedule, assignments)
- 5 new teaching-aware commands
- 139 teaching-specific tests

**New Commands:**

- /craft:site:publish (preview + validation workflow)
- /craft:site:progress (semester tracking)
- Enhanced: /craft:git:status, /craft:site:build

**New Utilities:**

- detect_teaching_mode.py
- teaching_validation.py
- teach_config.py
- semester_progress.py

**Impact:**

- 80% time reduction: 15 min → 3 min
- Zero production bugs from deployments
- Safe preview-before-publish workflow

**Stats:**

- 44 files changed, +12,241 lines
- 139 tests (100% passing)
- 8 documentation guides

---

### v1.21.0 (2026-01-17) - Hub v2.0 Smart Discovery (Foundation)

**Status:** Released ✅

**Highlights:**

- Zero-maintenance command discovery engine
- Auto-detection from YAML frontmatter
- 3-layer progressive disclosure UI
- JSON caching with auto-invalidation
- Auto-generated tutorials
- 16 categories, 97 commands, always accurate

**Implementation:**

- Discovery engine: commands/_discovery.py (680 lines)
- Cache system: timestamp-based invalidation
- YAML parser: pure Python, no dependencies

**Performance:**

- Uncached: 12ms (target: <200ms) - 94% faster
- Cached: <2ms (target: <10ms) - 80% faster
- Scales to 500+ commands with no degradation

**Test Coverage:**

- 34 comprehensive tests (100% coverage)
- 12 discovery tests
- 7 layer 2 tests (category view)
- 8 layer 3 tests (command detail)
- 7 integration tests

**Enhanced:**

- 18 additional YAML edge case tests (v1.21.1)
- E2E workflow tests (6 tests)
- Total: 52 tests, 98% coverage

**Stats:**

- 26 files changed, +9,149 lines
- 3,527 lines documentation
- 4 Mermaid diagrams
- 15 API functions documented

---

### v1.20.0 (2026-01-15) - Phase 3 Dry-Run Completion

**Status:** Released ✅

**Target Exceeded:** 57% vs 52% target (Target: +5%)

**Phases:**

- Phase 1: /craft:git:clean, /craft:git:worktree, /craft:git:branch, /craft:git:sync (4 commands)
- Phase 2: CI detection, validation, docs quality (9 commands)
- Phase 3: Smart routing, task detection, code/test utilities (10 commands)

**New Features:**

- Complexity scoring system (0-10 scale)
- Task router with agent delegation
- Hot-reload validators
- Orchestration hooks

**Stats:**

- 27 of 47 target commands (57%)
- 17 of 90 total commands (19% dry-run coverage)
- All P0 commands: 100% complete
- All P1 commands: 100% complete

---

### v1.19.0 (2025-12-27) - Phase 2 Dry-Run Implementation

**Status:** Released ✅

**Highlights:**

- 9 new dry-run capable commands
- CI detection & validation system
- Documentation quality automation
- Site building & updating
- Navigation updates

**Commands Added:**

- /craft:ci:detect
- /craft:ci:validate
- /craft:docs:sync
- /craft:docs:changelog
- /craft:docs:check
- /craft:docs:update
- /craft:site:check
- /craft:site:update
- /craft:docs:claude-md

**Impact:**

- Full documentation workflow support
- CI/CD integration readiness
- Site building automation

---

### v1.18.0 (2025-12-20) - Phase 1 Dry-Run Implementation

**Status:** Released ✅

**Highlights:**

- 4 new dry-run capable commands
- Git workflow utilities
- Worktree management
- Branch cleanup & syncing

**Commands Added:**

- /craft:git:clean
- /craft:git:worktree
- /craft:git:branch
- /craft:git:sync

**Infrastructure:**

- utils/dry_run_output.py (dry-run output rendering)
- templates/dry-run-pattern.md (reusable template)
- 17 comprehensive tests

---

### v1.17.0 (2025-12-15) - Smart Routing Foundation

**Status:** Released ✅

**Highlights:**

- /craft:do smart routing command
- Complexity scoring system
- Task type detection
- Agent delegation framework
- Command vs agent vs orchestrator routing

**Features:**

- 0-10 complexity scale
- 5 classification factors
- 5 specialized agents
- Mode-aware routing

---

### v1.16.0 (2025-12-10) - Orchestrator v2 Enhancement

**Status:** Released ✅

**Highlights:**

- Orchestrator v2 improved
- Multi-agent coordination
- Context management
- Agent monitoring

**Versions:**

- orchestrator-v2: 2.0 → 2.1 → 2.3.0

---

### v1.15.0 - v1.1.0 (2025-06-01 - 2025-09-15)

**Foundation Releases:**

| Version | Focus                      | Status   |
| ------- | -------------------------- | -------- |
| v1.15.0 | Command coverage expansion | Released |
| v1.14.0 | Documentation framework    | Released |
| v1.13.0 | Site building system       | Released |
| v1.12.0 | CI/CD workflow             | Released |
| v1.11.0 | Git workflow commands      | Released |
| v1.10.0 | Testing framework          | Released |
| v1.9.0  | Architecture analysis      | Released |
| v1.8.0  | Brainstorming workflow     | Released |
| v1.7.0  | Code quality tools         | Released |
| v1.6.0  | Plugin system              | Released |
| v1.5.0  | Agent framework            | Released |
| v1.4.0  | Skills system              | Released |
| v1.3.0  | Documentation system       | Released |
| v1.2.0  | Command framework          | Released |
| v1.1.0  | Initial release            | Released |

---

## Major Feature Evolution Timeline

### Dry-Run Support (v1.18-v1.20)

- Phase 1 (4 commands): Git workflows
- Phase 2 (9 commands): Docs & CI
- Phase 3 (10 commands): Smart routing & orchestration
- **Progress:** 27 of 47 target commands (57%)

### Documentation Quality (v1.23)

- /craft:docs:check-links
- /craft:docs:lint
- .linkcheck-ignore parser
- CI pre-commit hooks

### Teaching Mode (v1.22)

- Auto-detection system
- Preview-before-publish workflow
- Progress tracking
- Content validation

### Hub v2.0 (v1.21-v1.24)

- Auto-discovery engine
- 3-layer UI
- Progressive disclosure
- Zero-maintenance design

### Claude Code Integration (v1.23.1+)

- Complexity scoring
- Hot-reload validators
- Orchestration hooks
- Agent delegation
- Session teleportation

### Dependency Management (v1.24)

- Dependency checking
- Auto-installation with consent
- Batch conversion
- Health monitoring

---

## Statistics by Release

| Version | Commands | Scripts | Tests | Skills | Agents | Documentation |
| ------- | -------- | ------- | ----- | ------ | ------ | ------------- |
| v1.24.0 | 99       | 20+     | 516+  | 21     | 8      | 87%           |
| v1.23.1 | 97       | 18      | 516+  | 21     | 8      | 85%           |
| v1.23.0 | 92       | 15      | 491   | 21     | 8      | 80%           |
| v1.22.0 | 92       | 12      | 369   | 21     | 8      | 75%           |
| v1.21.0 | 89       | 8       | 230   | 20     | 8      | 70%           |
| v1.20.0 | 85       | 6       | 150   | 18     | 6      | 60%           |
| v1.19.0 | 75       | 4       | 100   | 15     | 5      | 50%           |
| v1.18.0 | 66       | 2       | 50    | 12     | 4      | 40%           |
| v1.17.0 | 60       | 1       | 30    | 10     | 3      | 30%           |

---

## Development Insights

### 1. Complexity Scoring Evolution

- v1.17.0: Initial 5-factor algorithm
- v1.20.0: 7-factor algorithm with improved accuracy
- v1.24.0: Validated across 27+ integration test scenarios

### 2. Test Coverage Growth

- v1.18.0: 50 tests
- v1.20.0: 150 tests
- v1.23.0: 491 tests
- v1.24.0: 516+ tests (90%+ coverage)

### 3. Documentation Approach

- v1.21.0: Zero-maintenance via auto-detection
- v1.23.0: Quality automation + link validation
- v1.24.0: Gap analysis + targeted guides (87% complete)

### 4. Agent Coordination

- v1.17.0: Basic delegation
- v1.20.0: Task complexity detection
- v1.24.0: Session teleportation + resilience

### 5. Teaching Workflow

- v1.22.0: Detection + preview workflow
- Impact: 80% time reduction (15 min → 3 min)
- Outcome: Zero production bugs

---

## Key Milestones

**Foundation (v1.1-v1.6)** - Plugin & framework infrastructure
**Expansion (v1.7-v1.16)** - Command breadth & feature diversity
**Intelligence (v1.17-v1.20)** - Complexity awareness & agent delegation
**Quality (v1.21-v1.23)** - Hub discovery, documentation, teaching workflows
**Maturity (v1.24)** - Dependency management, full integration testing

---

## Next Roadmap

### Phase 3 Enhancements (Current)

- Documentation completeness: 87% → 95%
- Feature status matrix
- Complexity algorithm visualizations
- Version history documentation (THIS FILE)

### Planned Features

1. **Help Template System** (v1.21.0) - Standardized help format
2. **Spec Integration** (v1.21.0) - Embedded spec system
3. **Teaching Command Flags** (v1.22.0) - Enhanced teaching support
4. **Advanced Validators** (v1.25.0) - Community ecosystem

### Stretch Goals

- 100% command documentation
- 95%+ test coverage
- Community validator marketplace
- Multi-language support

---

## Resources

- **GitHub:** <https://github.com/Data-Wise/craft>
- **Documentation:** <https://data-wise.github.io/craft/>
- **Specifications:** docs/specs/ (6 total)
- **Test Suite:** tests/ (516+ tests)
- **Status Tracking:** .STATUS (detailed history)

---

*Generated: 2026-01-18 | Last Updated: 2026-01-18*
