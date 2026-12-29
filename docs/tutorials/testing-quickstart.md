<!-- markdownlint-disable MD046 -->
# Testing Quickstart

⏱️ **12 minutes** · 🟢 Beginner · ✓ Complete guide

> **TL;DR** (30 seconds)
>
> - **What:** Unified test commands plus a validation suite (unit, e2e, dogfood)
> - **Why:** One command to remember, with category filtering and execution modes
> - **How:** `/craft:test unit` runs unit tests, `pytest -m "e2e"` runs cross-component validation
> - **Next:** Read the [full reference](../guide/test-commands.md) or [architecture guide](../guide/test-architecture.md)

> **Note (2026-07 v4 consolidation):** `/craft:test:gen` was renamed to
> `/craft:code:test-gen`. `/craft:test:template` was removed with no
> replacement.

---

## Step 1: Run Your First Test

The simplest invocation runs all tests with default mode:

```bash
/craft:test
```

This executes `pytest tests/ -x -q --tb=short` — fail-fast, quiet output, short tracebacks.

---

## Step 2: Filter by Category

Tests are organized into **tiers** (how thorough) and **domains** (what they test):

```bash
# By tier
/craft:test unit              # Fast, pure function tests (< 2s)
/craft:test integration       # Tests with subprocess/filesystem (< 30s)
/craft:test e2e               # Full end-to-end validation (< 60s)

# By domain
/craft:test hub               # Hub discovery tests
/craft:test branch_guard      # Branch protection tests
/craft:test claude_md         # CLAUDE.md sync tests

# Combined
/craft:test "unit and hub"    # Unit tests for hub only
```

---

## Step 3: Choose an Execution Mode

Four modes optimize for different workflows:

```bash
/craft:test                   # default — quick smoke check (< 30s)
/craft:test debug             # verbose traces, no capture (< 120s)
/craft:test optimize          # parallel execution (< 180s)
/craft:test release           # full suite + coverage (< 300s)
```

Combine category and mode:

```bash
/craft:test unit debug        # Unit tests with verbose output
/craft:test e2e release       # E2E tests with coverage
```

---

## Step 4: Use Flags for Coverage and Watch

```bash
# Coverage report
/craft:test --coverage

# Watch mode (re-run on file changes)
/craft:test unit --watch

# Preview what would run
/craft:test release --dry-run
```

---

## Step 5: Generate Tests for a New Project

Generate tests for a function or module:

```bash
/craft:code:test-gen
```

Then name the function or module to test and the framework (pytest, testthat, Jest).

(Renamed from `/craft:test:gen` in the 2026-07 v4 consolidation.)

---

## Step 6: Manage Templates

> **Removed (v4 consolidation):** `/craft:test:template` no longer exists;
> there is no replacement command or skill for Jinja2 template management.

---

## Step 7: Run the E2E and Dogfood Suites

Beyond `/craft:test`, craft has dedicated test suites that validate the plugin against itself:

```bash
# E2E: validates cross-component wiring
python3 -m pytest tests/test_plugin_e2e.py tests/test_mermaid_e2e.py -v

# Dogfood: runs craft's own scripts against the live repo
python3 -m pytest tests/test_plugin_dogfood.py tests/test_mermaid_dogfood.py -v

# Both together with the unit suite
python3 -m pytest tests/test_craft_plugin.py tests/test_plugin_e2e.py tests/test_plugin_dogfood.py tests/test_mermaid_validation.py tests/test_mermaid_e2e.py tests/test_mermaid_dogfood.py -v
```

**What each suite catches:**

| Suite | Catches |
|-------|---------|
| Unit (`test_craft_plugin.py`) | Missing files, broken links, wrong counts |
| E2E (`test_plugin_e2e.py`) | Version drift, stale frontmatter, orphan references |
| Dogfood (`test_plugin_dogfood.py`) | Script regressions, performance budget violations, schema drift |

---

## Step 8: Filter by Pytest Marker

Every test file uses pytest markers for selective execution:

```bash
# By tier
python3 -m pytest -m "structure"     # Plugin structure tests
python3 -m pytest -m "e2e"           # End-to-end tests
python3 -m pytest -m "dogfood"       # Dogfood tests

# By domain
python3 -m pytest -m "branch_guard"  # Branch protection hook tests
python3 -m pytest -m "hub"           # Hub discovery tests
python3 -m pytest -m "orchestrator"  # Orchestrator feature tests

# Combine markers
python3 -m pytest -m "e2e and not dogfood"  # E2E without dogfood
```

Available markers are defined in `pyproject.toml` under `[tool.pytest.ini_options]`.

---

## Migration from Old Commands

| Old Command | New Command |
|-------------|-------------|
| `/craft:test:run` | `/craft:test` |
| `/craft:test:run debug` | `/craft:test debug` |
| `/craft:test:coverage` | `/craft:test --coverage` |
| `/craft:test:debug` | `/craft:test debug` |
| `/craft:test:watch` | `/craft:test --watch` |
| `/craft:test:cli-gen` | `/craft:code:test-gen` (further renamed from `/craft:test:gen` in v4) |
| `/craft:test:generate` | `/craft:code:test-gen` (further renamed from `/craft:test:gen` in v4) |

See the [full migration guide](../guide/test-migration.md) for details.

---

## Next Steps

- [Test Commands Reference](../guide/test-commands.md) — Full argument and flag reference
- [Test Architecture Guide](../guide/test-architecture.md) — Template system and tier design
- [/craft:check](../commands/check.md) — Pre-flight validation (includes test run)
