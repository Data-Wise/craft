<!-- markdownlint-disable MD046 -->
# Integration Testing Guide

⏱️ **15 minutes** • 🟢 Beginner • ✓ Complete guide

> **TL;DR** (30 seconds)
>
> - **What:** Integration tests for the dependency system, orchestrator workflows, branch guard, brainstorm questions, CLAUDE.md sync, the `--orch` flag, and release surfaces
> - **Why:** Ensure new features work end-to-end with all dependencies
> - **How:** Run `python3 -m pytest tests/test_integration_*.py`
> - **Next:** Read about [Complexity Scoring](complexity-scoring-algorithm.md) or [Claude Code 2.1.0 Integration](claude-code-2.1-integration.md)

Craft has comprehensive integration tests in `tests/test_integration_*.py`. This guide covers the three main categories, then shows how to run them all.

## Quick Start

!!! abstract "Run All Integration Tests"
    ```bash
    # Run all integration tests
    python3 -m pytest tests/test_integration_*.py

    # Run specific category
    python3 -m pytest tests/test_integration_dependency_system.py
    python3 -m pytest tests/test_integration_orchestrator_workflows.py
    python3 -m pytest tests/test_integration_branch_guard.py
    ```

## Test Categories

### Category 1: Dependency Management System

**File:** `tests/test_integration_dependency_system.py`

**Purpose:** Validates the complete dependency checking workflow.

**What It Tests:**

- ✅ Full dependency check workflow
- ✅ Explicit spec handling (missing tools, paths with spaces, missing, empty, or malformed specs)
- ✅ Health check validation of installed tools
- ✅ Tool detection
- ✅ Version comparison logic
- ✅ Session caching
- ✅ Batch conversion of multiple files
- ✅ Consent prompt script loads without errors
- ✅ Graceful handling of missing tools
- ✅ Valid bash syntax in the dependency scripts

**Components Tested:**

- `scripts/dependency-manager.sh` - Main orchestration script
- `scripts/tool-detector.sh` - Tool detection on `PATH`
- `scripts/health-check.sh` - Installation validation
- `scripts/version-check.sh` - Version comparison
- `scripts/session-cache.sh` - Session caching
- `scripts/consent-prompt.sh` - Consent prompt
- `scripts/batch-convert.sh` - Batch conversion

**Run It:**

```bash
python3 -m pytest tests/test_integration_dependency_system.py
```

### Category 2: Orchestrator Workflows

**File:** `tests/test_integration_orchestrator_workflows.py`

**Purpose:** Validates the task routing decisions made by the complexity scorer, plus the hot-reload validator files.

**What It Tests:**

- ✅ Simple tasks (score 0-3) route to direct commands
- ✅ Moderate tasks (score 4-7) route to a longer command sequence
- ✅ Complex tasks (score 8-10) route to the orchestrator
- ✅ The five complexity factors (multi-step, cross-category, planning, research, multi-file)
- ✅ Scores stay within 0-10, and equal scores route the same way
- ✅ Empty or minimal tasks are handled
- ✅ Hot-reload validators are found and have correct frontmatter

**Components Tested:**

- `utils/complexity_scorer.py` - Task complexity calculation (0-10 scale)
- `.claude-plugin/skills/validation/` - Hot-reload validators

**Run It:**

```bash
python3 -m pytest tests/test_integration_orchestrator_workflows.py
```

### Category 3: Branch Guard

**File:** `tests/test_integration_branch_guard.py`

**Purpose:** Validates the branch protection hook system including the bypass marker, config loading, auto-detection, and the guard registry.

**What It Tests:**

- ✅ New code files on `dev` are allowed with a note; the same file on a feature branch is silent
- ✅ Bypass marker turns protection off and on (`.claude/allow-dev-edit`)
- ✅ Custom config (`.claude/branch-guard.json`): listed production branch blocked, unlisted branch allowed
- ✅ Auto-detection for repos with `dev`, with `draft`, or with neither
- ✅ Disabling a guard in the registry takes effect on the next call

**Components Tested:**

- `scripts/branch-guard.sh` - PreToolUse hook
- `.claude/branch-guard.json` - Per-project config

**Run It:**

```bash
python3 -m pytest tests/test_integration_branch_guard.py
```

**Also: Bash test suites and dogfooding tests:**

```bash
bash tests/test_branch_guard.sh            # Unit tests
bash tests/test_branch_guard_e2e.sh        # End-to-end tests
python3 tests/test_branch_guard_dogfood.py # Dogfooding tests (real repo)
```

## Running Integration Tests

### Run Everything

```bash
# Run all tests (all categories)
cd /path/to/craft
python3 -m pytest tests/test_integration_*.py -v
```

### Run Specific Category

```bash
# Dependency system tests only
python3 -m pytest tests/test_integration_dependency_system.py

# Orchestrator tests only
python3 -m pytest tests/test_integration_orchestrator_workflows.py

# Branch guard tests only
python3 -m pytest tests/test_integration_branch_guard.py
```

### With Verbose Output

```bash
python3 -m pytest tests/test_integration_dependency_system.py -v
```

## Understanding Test Structure

The `unittest`-based files follow this pattern (others use plain pytest classes):

```python
#!/usr/bin/env python3
"""
Integration Tests: [Category Name]
==================================
Tests the full [system] end-to-end...

Components tested:
- File 1
- File 2
- File 3

Run with: python3 -m pytest tests/test_integration_[category].py
"""

class Test[Category]Integration(unittest.TestCase):
    """Integration tests for [category]."""

    @classmethod
    def setUpClass(cls):
        # Set up test environment once

    def test_01_feature_name(self):
        # Arrange: Set up test data
        # Act: Run the feature
        # Assert: Verify results
```

## What Each Category Validates

### Dependency System Tests Validate

The dependency scripts check whether the tools a spec declares are installed. Tests verify:

1. **Specs** - Bad or missing specs never report success
2. **Detection** - Finding installed tools
3. **Health** - Validating tool functionality
4. **Versioning** - Comparing versions correctly
5. **Caching** - Avoiding repeated checks in one session
6. **Consent** - Loading the consent prompt script
7. **Degradation** - Handling missing tools without crashing

### Orchestrator Tests Validate

The complexity scorer decides how a task is routed. Tests verify:

1. **Routing** - Picking commands, a longer command sequence, or the orchestrator
2. **Scoring** - Calculating complexity from five factors
3. **Boundaries** - Keeping scores between 0 and 10
4. **Validators** - Hot-reload validators are found and well formed

## Troubleshooting Integration Tests

| Issue | Solution |
|-------|----------|
| Tests fail with "module not found" | `python3 -m pip install pytest pyyaml jinja2` |
| Permission denied on scripts | `chmod +x scripts/*.sh` |
| Tests timeout | Some dependency tests may take 5-10 seconds if tools need checking |
| Dependency detection fails | Make sure tools being detected are in PATH or installed via homebrew/cargo |

## Key Files Reference

| Component | File | Purpose |
|-----------|------|---------|
| **Dependency System** | | |
| Main orchestrator | `scripts/dependency-manager.sh` | Checks dependencies and reports status |
| Tool detection | `scripts/tool-detector.sh` | Finds tools on `PATH` |
| Health validation | `scripts/health-check.sh` | Verifies tool functionality |
| Version checking | `scripts/version-check.sh` | Compares versions for upgrades |
| Brew installer | `scripts/installers/brew-installer.sh` | Homebrew installation |
| Cargo installer | `scripts/installers/cargo-installer.sh` | Rust package installation |
| Binary installer | `scripts/installers/binary-installer.sh` | Direct binary download |
| Consent prompt | `scripts/consent-prompt.sh` | Interactive approval |
| Session cache | `scripts/session-cache.sh` | Performance caching |
| **Orchestrator** | | |
| Complexity scorer | `utils/complexity_scorer.py` | Calculates task complexity (0-10) |
| Task routing | `commands/do.md` | Routes tasks to correct handler |
| Orchestration | `commands/orch.md` | Multi-agent coordination |
| Validators | `.claude-plugin/skills/validation/` | Hot-reload validators |
| Hooks | `.claude-plugin/hooks/orchestrate-hooks.sh` | Lifecycle hooks |
| Orchestrator v2 | `agents/orchestrator-v2.md` | Orchestrator agent |
| **Branch Guard** | | |
| Hook script | `scripts/branch-guard.sh` | PreToolUse hook with jq parsing |
| Config | `.claude/branch-guard.json` | Per-project branch protection config |
| Protect/unprotect | `skills/dev/git/SKILL.md` | Re-enable protection / bypass |
| Unit tests | `tests/test_branch_guard.sh` | Bash unit tests |
| E2E tests | `tests/test_branch_guard_e2e.sh` | End-to-end tests |
| Dogfooding tests | `tests/test_branch_guard_dogfood.py` | Dogfooding tests (real repo) |

## Next Steps

1. **Run the tests** - `python3 -m pytest tests/test_integration_*.py`
2. **Explore components** - Read files in the "Key Files Reference" table
3. **Learn related features:**
   - [Complexity Scoring Algorithm](complexity-scoring-algorithm.md) - Scoring details
   - [Claude Code 2.1.0 Integration Guide](claude-code-2.1-integration.md) - Hooks and validators

## Summary

The main integration tests cover three systems:

- **Dependency System** - Spec checking, tool detection, version comparison, caching
- **Orchestrator** - Complexity scoring, routing decisions, validator files
- **Branch Guard** - Branch protection, bypass marker, config loading, guard registry

Run them regularly to ensure features continue working end-to-end.
