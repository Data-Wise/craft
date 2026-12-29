# Version Sync Architecture

## Overview

The version sync system prevents version drift across project files using a three-layer defense-in-depth pattern. Each layer catches mismatches at a different stage of the development lifecycle: during editing (soft warning), at commit time (hard block), and during pre-flight validation (contextual report).

**Key capability:** Version mismatches are caught before they reach CI, eliminating a common class of release failures.

## Design Goals

- **Defense in depth** - Three independent layers, any one of which can catch drift
- **Non-blocking early warnings** - Layer 1 warns without interrupting flow
- **Hard block at commit** - Layer 2 prevents mismatches from entering history
- **Context-aware reporting** - Layer 3 adjusts detail level based on validation context
- **Convention-based discovery** - Auto-detects source of truth without configuration
- **macOS compatible** - All pattern matching uses BSD `grep -oE`, not GNU `-oP`

## Architecture

### Three-Layer Overview

```
Edit/Write operation
    ↓
Layer 1: PreToolUse hook (soft warning, exit 0)
    ↓
git commit
    ↓
Layer 2: Pre-commit hook (hard block, exit 1 on mismatch)
    ↓
/craft:check / pre-PR / pre-release
    ↓
Layer 3: Validation integration (contextual report)
```

Each layer operates independently. A mismatch caught by Layer 1 still proceeds to Layer 2 if the user ignores the warning.

---

### Layer 1: PreToolUse Hook (Soft Warning)

**File:** `~/.claude/hooks/version-sync-hook.sh`

**Trigger:** Edit or Write operations on version-bearing files during Claude Code sessions.

**Behavior:** Walks up the directory tree from the file being modified to locate the project root (identified by a manifest such as `package.json` or `.claude-plugin/plugin.json`), then compares the first version number in the new text with the source of truth. If they differ, prints a warning and exits 0 — work continues unblocked.

**Why exit 0:** This layer is an early-warning system, not a gate. Blocking edits mid-session would interrupt the very workflow that fixes mismatches. The user may be in the process of updating multiple files to a new version; blocking after the first file would make the fix impossible.

**Implementation notes:**

- Hook lives globally in `~/.claude/hooks/`, not per-project; craft does not ship or install it
- Project root walk stops at filesystem root with no false positive if no project found
- Prints nothing when the versions match (zero noise on clean state)

---

### Layer 2: Git Pre-Commit Hook (Hard Block)

**File:** `scripts/version-sync-precommit.sh`

**Installation:** `ln -sf ../../scripts/version-sync-precommit.sh .git/hooks/pre-commit`

**Trigger:** Every `git commit` that includes version-bearing files in the staged set.

**Behavior:** Extracts version strings from staged files using `git show ":$FILE"` (reads staged content, not working tree), compares against the resolved source of truth, and exits 1 if any mismatch is found. Commit is blocked with a human-readable error listing each mismatched file.

**Why read staged content:** Working tree may contain additional in-progress edits. The commit should be internally consistent — all staged files must agree on version. Reading staged content via `git show ":$FILE"` ensures the check applies to what will actually be committed.

**Example block output:**

```text
❌ Version mismatch: CLAUDE.md has v2.21.0 (expected v2.22.0 from .claude-plugin/plugin.json)

Fix: Update the 1 file(s) above to v2.22.0
Or update .claude-plugin/plugin.json if the version should change.
```

**Version extraction patterns** (each reads the staged file from `git show ":$FILE"`):

```bash
# *.json
jq -r '.version // empty'

# CLAUDE.md
grep -E 'Current Version:' | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1

# *.py
grep -E '(__version__|VERSION)\s*=' | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1
```

---

### Layer 3: /craft:check Integration (Validation)

**Trigger:** the preflight-check skill, by context.

| Context | Version check |
|---------|---------------|
| Commit (`--for commit`) | Basic version-sync |
| Release (`--for release`) | Full version audit; drift is fatal |

**Why this layer exists:** Catches anything that bypassed Layers 1 and 2 — for example, files modified outside Claude Code sessions, manual `git commit --no-verify`, or files that don't trigger the PreToolUse hook pattern.

---

## Source of Truth Discovery

`version-sync.sh` resolves the authoritative version file using a priority-ordered convention scan:

| Priority | File | Ecosystem |
|----------|------|-----------|
| 1 | `.claude-plugin/plugin.json` | Claude Code plugins |
| 2 | `plugin.json` (project root) | Claude Code plugins |
| 3 | `package.json` | Node.js |
| 4 | `pyproject.toml` | Python |
| 5 | `DESCRIPTION` | R packages |
| 6 | `Cargo.toml` | Rust |

The first file found at project root wins. Version is extracted from the canonical field for each format (`version` for JSON/TOML, `Version:` for DESCRIPTION).

If no known manifest is found, version-sync exits 0 with the message `No version source of truth found. Skipping version sync check.` — it does not fail on projects that opt out of versioning.

---

## What Gets Checked

**Manifest files** — a fixed list of known files at the project root:

- `plugin.json`, `package.json`, `pyproject.toml`, `Cargo.toml`, `DESCRIPTION`

**`.STATUS`** — the `version:` field

**CLAUDE.md version references** — inline version strings in the plugin header block:

```
**Current Version:** v2.22.0 | **Latest Release:** v2.22.0
```

**Source code constants** — project-specific version constants in Python, TypeScript, JavaScript, or Ruby:

```python
PROJECT_VERSION = "2.22.0"
```

**Test expectations** — lines in `tests/` or `test/` that name `expected_version`, `PROJECT_VERSION`, `current_version`, or `PLUGIN_VERSION`:

```python
expected_version = "2.22.0"
```

---

## Configuration

`version-sync.sh` reads no config file. Discovery is convention-based, and these are the only options:

- `--quiet`, `-q`: exit code only
- `--fix`: list the files to update (it does not edit them)
- `--root=<path>`: check another project root

To exempt a source constant, add a `# version-sync: ignore` comment on the same line.

---

## Integration Points

### Workflow Diagram

```mermaid
sequenceDiagram
    actor Dev
    participant Hook as PreToolUse Hook<br/>(~/.claude/hooks/)
    participant Script as version-sync.sh
    participant Git as git commit
    participant PreCommit as pre-commit hook<br/>(scripts/)
    participant Check as /craft:check

    Dev->>Hook: Edit file (Claude Code)
    Hook->>Hook: compare versions, mismatch found
    Hook-->>Dev: WARNING (exit 0, work continues)

    Dev->>Git: git commit
    Git->>PreCommit: trigger pre-commit
    PreCommit->>PreCommit: check staged files, mismatch found
    PreCommit-->>Git: exit 1 (BLOCKED)
    Git-->>Dev: commit rejected + fix instructions

    Dev->>Script: --fix
    Script-->>Dev: list of files to update
    Dev->>Dev: edit the listed files
    Dev->>Git: git add + git commit
    Git->>PreCommit: trigger pre-commit
    PreCommit->>PreCommit: check staged files, all match
    PreCommit-->>Git: exit 0
    Git-->>Dev: commit succeeds

    Dev->>Check: /craft:check
    Check->>Script: full validation
    Script-->>Check: clean
    Check-->>Dev: all checks passed
```

### /release Integration

Version consistency is handled at two points in the release pipeline:

```text
Step 3: Version bump
   bump-version.sh <version>   (updates all version files)
   bump-version.sh --verify    (confirms consistency)
   ↓
Step 6.5: CI monitoring loop
   version_mismatch failure → version-sync.sh --fix lists the files to update
```

---

## macOS Compatibility

All version extraction uses BSD `grep -oE` (extended regex, print only match). GNU `grep -oP` (Perl regex) is not used anywhere in the version-sync system.

**Pattern translation examples:**

| GNU (-oP) | BSD (-oE) equivalent |
|-----------|---------------------|
| `\d+\.\d+\.\d+` | `[0-9]+\.[0-9]+\.[0-9]+` |
| `(?<="version": ")[\d.]+` | `"version".*"[0-9][^"]*"` + post-pipe |
| `\s+` | `[[:space:]]+` |

Multi-step extraction (extract field, then extract number from field) is preferred over single complex patterns for readability and cross-platform reliability.

---

## Troubleshooting

| Issue | Diagnosis | Fix |
|-------|-----------|-----|
| A frozen constant is flagged | Test fixture with an old version | Add a `# version-sync: ignore` comment on that line |
| Source of truth not detected | No known manifest at root | Pass the project root with `--root=<path>` |
| Version extracted incorrectly | Pattern mismatch for format | Check extraction regex against actual file format |
| `--fix` changed nothing | It only lists the files to update | Edit the listed files, or run `scripts/bump-version.sh <version>` |
| Hook not running in Claude Code | Hook not present or not wired | Check `~/.claude/hooks/version-sync-hook.sh` and its entry in your settings |
| Pre-commit hook not running | Hook not symlinked | `ln -s ../../scripts/version-sync-precommit.sh .git/hooks/pre-commit` |

## Layer 4: Atomic Version Bump (bump-version.sh)

**File:** `scripts/bump-version.sh` + `scripts/bump-version-helper.py`

**Role:** The *fix* layer — while Layers 1-3 detect drift, Layer 4 prevents it by updating all version-bearing files atomically in a single invocation.

**Modes:**

| Mode | Command | Effect |
|------|---------|--------|
| Full bump | `./scripts/bump-version.sh 2.28.0` | Version + counts across all files |
| Dry run | `./scripts/bump-version.sh 2.28.0 --dry-run` | Preview only |
| Counts only | `./scripts/bump-version.sh --counts-only` | Sync counts without version change |
| Verify | `./scripts/bump-version.sh --verify` | Check consistency (exit 0/1) |

**Architecture:**

```text
bump-version.sh
    |
    +-- bump-version-helper.py (JSON: plugin.json, marketplace.json, package.json)
    |
    +-- sed (text: CLAUDE.md, README.md, docs/index.md, docs/REFCARD.md,
    |         docs/DEPENDENCY-ARCHITECTURE.md, docs/reference/configuration.md,
    |         mkdocs.yml, .STATUS)
    |
    +-- package-lock.json (version fields)
```

**Integration with release pipeline:** Step 3 of `/release` calls `bump-version.sh <version>` instead of manual file-by-file edits. The release skill then runs `bump-version.sh --verify` to confirm consistency.

**Scoped replacements:** To avoid rewriting historical references (e.g., "NEW in v2.22.0"), text file updates use targeted patterns:

- `docs/index.md`: Only `version-X.Y.Z` badges, `Current version:` lines, and `Latest: vX.Y.Z` info box
- `docs/REFCARD.md`: Version badge, header lines, box interior `Version: X.Y.Z` and `vX.Y.Z:` summary
- `CLAUDE.md`: Only `Current Version:** vX.Y.Z` pattern
- `README.md`: Only `version-X.Y.Z` badge pattern

---

## Related Documentation

- CI monitoring: `docs/architecture/ci-monitoring.md`
- Branch guard: `docs/guide/branch-guard-smart-mode.md`
- Release pipeline: `skills/release/SKILL.md`
- Version sync script: `scripts/version-sync.sh`
- Pre-commit hook: `scripts/version-sync-precommit.sh`
- Bump version script: `scripts/bump-version.sh`
- Bump version reference: `docs/reference/REFCARD-BUMP-VERSION.md`
