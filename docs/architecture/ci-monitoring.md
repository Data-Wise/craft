# CI Monitoring Architecture

## Overview

The CI monitoring loop (`scripts/ci-monitor.sh`) polls GitHub Actions CI status after PR creation and diagnoses failures. The system operates between PR creation and merge. The script never changes files, commits, or pushes: it reports a failure category, and the caller (the release skill) applies the fix while the monitor keeps polling.

**Key capability:** Fire-and-forget releases with failure diagnosis, with fixes applied by the release skill.

## Design Goals

- **Fire-and-forget releases** - No manual CI back-and-forth after release trigger
- **Safe auto-fixes** - Apply only to well-understood failure categories
- **User approval gates** - Require explicit approval for risky or complex fixes
- **Configurable timeouts** - Per-project CI timing and retry limits
- **Programmatic output** - JSON reports for automation pipelines

## Architecture

### Polling Loop

The CI monitor implements a poll → check → diagnose → report cycle:

```text
Start monitoring
    ↓
Poll gh run list (every N seconds)
    ↓
Parse status (success|failure|in_progress|unknown)
    ↓
Status check
  ├─ success → stop polling, return to release pipeline
  ├─ in_progress → wait, re-poll
  └─ failure → diagnose, print JSON (needs_fix), re-poll
    ↓
Repeat at a fixed interval until success, timeout, or the retry limit
```

**Polling parameters:**

- `ci_poll_interval`: Time between polls (default: 30 seconds)
- `ci_timeout`: Maximum wait time before giving up (default: 600 seconds / 10 minutes)
- `ci_max_retries`: Fix-and-retry rounds allowed before the monitor gives up on the next failure (default: 3)

**Status determination:**

- Query: `gh run list --branch <branch> --limit 1`, where the branch is the PR head
- On success: all checks passed, safe to merge
- On failure: retrieve the failed-job log and diagnose

### Failure Diagnosis

When CI returns failure status, the monitor retrieves logs and applies pattern matching:

```bash
gh run view <run-id> --log-failed | tail -100
```

**Failure categories and detection patterns:**

| Category | Pattern | Severity | Group |
|----------|---------|----------|-------|
| version_mismatch | `version.*mismatch\|expected.*v[0-9]\|version.*drift` | High | Auto-fix |
| lint_failure | `lint.*error\|eslint.*error\|ruff.*error\|markdownlint` | Medium | Auto-fix |
| changelog_format | `changelog.*invalid\|changelog.*missing\|CHANGELOG` | Medium | Auto-fix |
| test_failure | `test.*fail\|FAILED\|AssertionError\|expect.*to` | High | Ask first |
| security_audit | `vulnerabilit\|security.*audit\|CVE-` | Critical | Ask first |
| build_failure | `build.*fail\|compilation.*error\|TypeError\|SyntaxError` | High | Ask first |

The patterns run against the last 100 lines of the failed-job log, in the order shown. Multiple patterns may match; first match wins. A log that matches none is reported as `unknown`.

### Fix Strategy (Two-Tier)

The release pipeline applies different strategies based on the reported category:

#### Auto-Fixable (Applied Without Approval)

These are low-risk, deterministic fixes with high success rates:

**version_mismatch**

- Run `scripts/version-sync.sh --fix`, which lists the files to update
- The caller edits those files, commits, and pushes
- The monitor then re-polls CI

**lint_failure**

- Run the project's linter with its fix flag, for example `npm run lint -- --fix` or `ruff check --fix`
- The caller commits and pushes
- The monitor then re-polls CI

**changelog_format**

- The caller fixes `CHANGELOG.md` by hand, commits, and pushes
- The monitor then re-polls CI

#### Ask-Before-Fix (Require User Approval)

These failures indicate potential real issues that need human judgment:

**test_failure**

- Indicates failing unit or integration tests
- May reflect real bugs or environment issues
- Fix: User reviews logs, determines if the test is legitimate or flaky

**security_audit**

- Indicates vulnerability scan found issues
- CVEs need review before patching
- Fix: User reviews CVE details, approves version bump

**build_failure**

- Indicates compilation or bundling errors
- Root cause may be complex or environment-dependent
- Fix: User reviews build logs, determines if environment or code issue

In both tiers the monitor prints a JSON result (`status: needs_fix`, with a `diagnosis`) for the release pipeline to act on. It stops with an error only on timeout or after the maximum retries.

### Configuration

**File:** `.claude/release-config.json`

**Schema:**

```json
{
  "ci_poll_interval": 30,
  "ci_timeout": 600,
  "ci_max_retries": 3
}
```

**Configuration fields:**

- `ci_poll_interval` (int): Seconds between status checks
- `ci_timeout` (int): Maximum seconds to wait for CI
- `ci_max_retries` (int): Fix-and-retry rounds allowed before the monitor gives up on the next failure

A key that is missing keeps its default. The command-line flags `--interval`, `--timeout`, and `--max-retries` set the same values and win over the config file. `--config` names another config file. The category lists are fixed arrays in the script, not config keys.

Projects can override defaults by creating `.claude/release-config.json` in repo root.

### Integration with /release

The CI monitor is called in Step 6.5 of the release pipeline:

```text
Step 5: Create release PR
   ↓
Step 6: Monitor CI on the PR
   ↓
Step 6.5: CI monitoring loop ← You are here
   ├─ Success → continue to Step 7
   ├─ Auto-fixable → release skill applies the fix, pushes, re-polls
   └─ Needs approval → ask the user
   ↓
Step 7: Merge PR
   ↓
Step 8: Create GitHub release
```

Flow control:

- If CI succeeds: continue to merge
- If auto-fixable: apply fix, push, re-poll (up to `ci_max_retries`)
- If retry limit exceeded: return to user with diagnostic report
- If needs approval: pause and ask user for fix decision

## Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Release as /release Skill
    participant Monitor as ci-monitor.sh
    participant GitHub as GitHub Actions
    participant Repo as Repository

    User->>Release: "release v2.18.0"
    Release->>Repo: Create PR (dev to main)
    Release->>Monitor: Start CI monitoring

    Monitor->>GitHub: Poll gh run list
    GitHub-->>Monitor: in_progress
    Monitor->>Monitor: Wait 30s

    Monitor->>GitHub: Poll gh run list
    GitHub-->>Monitor: failure
    Monitor->>GitHub: gh run view --log-failed
    Monitor-->>Release: needs_fix (lint_failure)

    Release->>Repo: Run lint fix, commit, push

    Monitor->>GitHub: Poll gh run list (new run)
    GitHub-->>Monitor: success
    Monitor-->>Release: CI passed

    Release->>Repo: Merge PR
    Release->>GitHub: Create GitHub release v2.18.0
    Release-->>User: Release complete
```

## Known Failure Patterns

"Auto-fix" means the release skill applies the fix without asking.

| Failure | Root Cause | Detection | Auto-fix | Fix Strategy |
|---------|-----------|-----------|----------|--------------|
| Version mismatch | Version files disagree | grep `version.*mismatch` | Yes | Run `version-sync.sh --fix`, update the listed files |
| ESLint errors | Formatting inconsistencies | grep `eslint.*error` | Yes | npm run lint -- --fix |
| Python ruff errors | Formatting inconsistencies | grep `ruff.*error` | Yes | ruff check --fix |
| CHANGELOG format | Entry missing or malformed | grep `changelog.*invalid` | Yes | Edit CHANGELOG.md |
| CVE found | Security vulnerability | grep `CVE-` | No | User approves patch |
| Compilation error | Type errors or syntax | grep `TypeError\|SyntaxError` | No | User fixes code |

## Security Considerations

**Zero-trust for high-risk failures:**

- Security audit failures are NEVER auto-fixed
- CVE vulnerabilities require user review before patching
- No auto-acceptance of breaking version changes

**API key scope:**

- GitHub token used for CI monitoring should be read-only where possible
- If write access needed (pushing fixes), use personal token with narrowest scope
- Token rotation recommended quarterly

**Destructive operations:**

- Never auto-fix test failures (might mask real bugs)
- Never auto-fix build failures (might hide environment issues)
- Never auto-fix security issues (might introduce vulnerabilities)

## Extending

To add support for new failure categories:

### 1. Add Pattern to Diagnosis

Edit `scripts/ci-monitor.sh`, function `diagnose_failure()`. Add an `elif` branch that greps the log for your pattern and sets the category and summary. Order matters: the first match wins.

### 2. Add the Category to a List

Add the category name to the `CI_AUTO_FIX` or `CI_ASK_BEFORE_FIX` array in the same script.

### 3. Tell the Caller How to Fix It

The monitor only reports. Add the fix for the new category to the release skill (`skills/release/references/pipeline-steps.md`).

### 4. Document Failure Pattern

Update the tables in this document with detection logic and fix strategy.

## Performance Tuning

**Timeout vs. CI speed:**

- Default 600s assumes ~5 min CI run + buffer
- If CI typically takes 10+ min, increase `ci_timeout` to 720
- If CI is fast (< 2 min), reduce to 300

**Poll frequency:**

- Default 30s balances responsiveness with API rate limits
- GitHub Actions API allows 5000 requests/hour per user
- For multiple releases: space them 2+ minutes apart

**Retry interval:**

- The wait between polls is fixed at `ci_poll_interval`; there is no backoff
- Configure max retries to prevent infinite loops

## Troubleshooting

| Issue | Diagnosis | Fix |
|-------|-----------|-----|
| Monitor hangs indefinitely | Check `ci_timeout` setting | Increase timeout or cancel with Ctrl+C |
| False positive diagnosis | Pattern too broad | Refine grep pattern to be more specific |
| Auto-fix broke something | Fix strategy incomplete | Review logs, revert commit, improve fix logic |
| GitHub API rate limit | Too many quick releases | Space releases 2+ min apart, batch monitor calls |
| Monitor not starting | Check script permissions | `chmod +x scripts/ci-monitor.sh` |

## Related Documentation

- `/release` skill: `skills/release/SKILL.md`
- Branch guard: `docs/guide/branch-guard-smart-mode.md`
- Configuration: `.claude/release-config.json` schema
