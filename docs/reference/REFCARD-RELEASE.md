# Quick Reference: Release Pipeline

**End-to-end release automation** — version detection, pre-flight checks, PR creation, merge, GitHub release, downstream verification.

**Version:** 2.28.0 | **Skill:** `skills/release/SKILL.md` | **13-step pipeline** with downstream CI verification

---

## Quick Decision Tree

```text
Ready to release?
│
├─ Just want to see what would happen?
│   └─ /release --dry-run
│
├─ Know the version already?
│   └─ /release v2.18.0
│
├─ Want auto-suggested version?
│   └─ /release (analyzes commits)
│
├─ Not on dev branch?
│   └─ git checkout dev first
│
└─ Feature work still in progress?
    └─ Finish and merge to dev first
```

---

## Pipeline Steps at a Glance

| Step | Action | Side Effects |
|------|--------|-------------|
| 1 | Detect version | Read-only |
| 2a | `/craft:check --for release` | Read-only (full CI mirror, badge URLs, formula desc) |
| 2b | `pre-release-check.sh` | Read-only (metadata, badge URLs, formula desc) |
| 2c | Marketplace validation | Read-only |
| 3 | Bump version | Modifies files |
| 3b | Semantic doc updates | Modifies files (changelog, release text) |
| 3b.5 | Staleness gate (`docs-staleness-check.sh`) | Read-only |
| 4 | Commit and push | Creates commit, pushes |
| 5 | Create release PR | Creates PR (dev to main) |
| 6 | Monitor CI on the PR | Read-only (polls) |
| 6.5 | CI monitoring loop | Polls, diagnoses, fixes, retries |
| 7 | Merge PR | Merges to main |
| 8 | Create GitHub release | Creates tag and release |
| 9 | Post-release docs | Deploys docs (if applicable) |
| 10a | Update Homebrew formula | Modifies tap formula (CLI tools) |
| 10b | Build + publish cask | Multi-arch DMGs + cask update (Tauri desktop apps) |
| 11 | Sync dev with main | Updates dev |
| 12 | Verify CI on main | Read-only (polls main branch workflows) |
| 13 | Verify downstream workflows | Read-only (polls docs deploy and Homebrew workflows) |
| 13.4 | Doc coverage gate | Checks that new commands are documented |
| 13.5 | Post-release sweep | Auto-fixes Tier 2 drift, reports Tier 3 |
| 13.6 | Verify surfaces | Asserts one version across all surfaces — **blocks** on craft-leg drift, **warns** Desktop (`--skip-surfaces` to bypass). To inspect drift on its own, run `/craft:dist:surfaces`. |
| 13.7 | Prune version cache | GC stale `local-plugins` dirs, keep current + 2 (maintenance, never blocks) |

### Release Pipeline Flow

```mermaid
flowchart TD
    A["/release"] --> B{Version Detection}
    B --> C[Pre-flight Checks]
    C --> C1["/craft:check --for release"]
    C --> C2["pre-release-check.sh"]
    C --> C3{"marketplace.json?"}
    C3 -->|Yes| C4["Validate marketplace"]
    C3 -->|No| D
    C1 --> D{All Passed?}
    C2 --> D
    C4 --> D
    D -->|No| E["Fix & Re-run"]
    E --> C
    D -->|Yes| F["Version Bump"]
    F --> G["Commit & Push"]
    G --> H["Create PR dev → main"]
    H --> J["CI Monitoring Loop"]
    J --> K{CI Green?}
    K -->|No| L{"Auto-fixable?"}
    L -->|Yes| M["Fix & Retry"]
    M --> J
    L -->|No| N["Ask User"]
    K -->|Yes| I["Merge PR"]
    I --> O["Create GitHub Release"]
    O --> P["Deploy Docs"]
    P --> Q["Update Homebrew Tap"]
    Q --> R["Sync dev with main"]
    R --> S["Downstream Verification"]
    S --> S1["Verify main CI"]
    S --> S2["Verify docs deploy"]
    S --> S3["Verify Homebrew tap CI"]
    S1 --> T{All Green?}
    S2 --> T
    S3 --> T
    T -->|Yes| U["Release Complete"]
    T -->|No| V["Report failures"]

    style A fill:#4a9eff,color:#fff
    style D fill:#ffa94d,color:#fff
    style K fill:#ffa94d,color:#fff
    style U fill:#51cf66,color:#fff
```

---

## Dry-Run Mode

```text
/release --dry-run    # or: /release -n
```

Shows the full action plan without executing anything. No commits, PRs, tags, or deploys.

**Risk level:** HIGH

---

## Version Detection Priority

| Priority | Source | Project Type |
|----------|--------|-------------|
| 1 | `.claude-plugin/plugin.json` | Craft plugins |
| 2 | `package.json` | Node projects |
| 3 | `pyproject.toml` | Python projects |
| 4 | `DESCRIPTION` | R packages |
| 5 | Latest git tag | Fallback |

---

## Semver Suggestion

| Commits Since Last Release | Suggested Bump |
|---------------------------|---------------|
| Only `fix:`, `chore:`, `docs:` | **patch** (x.y.Z) |
| Any `feat:` | **minor** (x.Y.0) |
| Any `!:` or `BREAKING CHANGE` | **major** (X.0.0) |

---

## Marketplace Integration

The release pipeline automatically handles marketplace distribution:

| Step | Action | What It Does |
|------|--------|-------------|
| 2c | `claude plugin validate .` | Validates marketplace.json if present |
| 3 | Version bump | Updates `metadata.version` and `plugins[0].version` |
| 10 | Tap auto-update | Updates Homebrew formula with new SHA256 |

**Step 3 uses `bump-version.sh`** (single command replaces manual edits):

```bash
./scripts/bump-version.sh <version>
# Updates all version files atomically
# See: docs/reference/REFCARD-BUMP-VERSION.md
```

**Files bumped in Step 3:**

| File | Fields |
|------|--------|
| `plugin.json` | `version`, description counts |
| `marketplace.json` | `metadata.version`, `plugins[0].version`, description counts |
| `package.json` | `version`, description counts |
| `CLAUDE.md` | Version string, bold counts |
| `README.md` | Version badge, bold counts |
| `docs/index.md` | Version badge, `Latest: vX.Y.Z` info box, count strings |
| `docs/REFCARD.md` | Header version, box interior version + summary |
| `docs/DEPENDENCY-ARCHITECTURE.md` | `**Version**: X.Y.Z` footer |
| `docs/reference/configuration.md` | `bump-version.sh X.Y.Z` example, file count |
| `mkdocs.yml` | Version + counts in site_description |
| `.STATUS` | Version line, count string |
| `commands/hub.md`, `docs/commands/hub.md` | Banner version, counts |
| `docs/skills-agents.md` | Skill counts |

---

## CI Monitoring Loop (NEW v2.22.0)

Before merge (Steps 6 and 6.5), the release pipeline automatically monitors CI:

```text
Poll → Diagnose → Fix/Ask → Retry (up to 3x)
```

**Two-Tier Fix Strategy:**

| Category | Action | Examples |
|----------|--------|---------|
| Auto-fix | Fix and retry silently | version_mismatch, lint_failure, changelog_format |
| Ask-first | Pause and ask user | test_failure, security_audit, build_failure |

**Configuration:** `.claude/release-config.json`

```json
{
  "ci_timeout": 600,
  "ci_max_retries": 3,
  "ci_poll_interval": 30
}
```

**Script:** `scripts/ci-monitor.sh` — Returns structured JSON on stdout, progress on stderr. It polls and diagnoses; the release skill applies the fixes.

---

## Common Flags

| Flag | Effect |
|------|--------|
| `--dry-run` / `-n` | Preview only, no execution |
| `--skip-surfaces` | Skip Step 13.6 multi-surface version assertion |
| `--autonomous` / `--auto` | Run without user prompts |
| `v2.18.0` | Use this specific version |
| (no args) | Auto-detect and suggest version |

---

## Error Recovery

| Problem | Solution |
|---------|----------|
| Pre-flight fails | Fix issues, re-run |
| PR body triggers branch guard | Rephrase to avoid literal command strings |
| Branch protection blocks merge | `--admin` with user confirmation |
| Tag already exists | Delete stale tag, retry |
| Docs deploy fails | `mkdocs build` to check errors first |
| Bad release landed | Follow [`release-rollback.md`](../runbooks/release-rollback.md) per-surface undo steps |

---

## Critical Rules

- **NEVER** use `--delete-branch` on release PRs (head is `dev`)
- **ALWAYS** use `--merge` (not `--squash` or `--rebase`) for release PRs
- **ALWAYS** confirm version with user before bumping
- **ALWAYS** use specific `git add <files>`, never `git add -A`

---

## See Also

- [Release Checklist](https://github.com/Data-Wise/craft/blob/dev/skills/release/references/release-checklist.md) - Per-project-type checklists
- [Release Workflow](../workflows/release-workflow.md) - Full workflow documentation
- [Release Pipeline Tutorial](../tutorials/TUTORIAL-release-pipeline.md) - Step-by-step guide
- [Release Rollback Runbook](../runbooks/release-rollback.md) - Manual per-surface undo steps
- [Surfaces Tutorial](../tutorials/TUTORIAL-dist-surfaces.md) - Surface-registry workflow
- [Branch Guard Reference](REFCARD-BRANCH-GUARD.md) - Branch protection during releases
