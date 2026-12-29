<!-- markdownlint-disable MD046 -->
# Test Commands Reference

> **Complete reference for `/craft:test` and `/craft:code:test-gen`**

> **Note:** For the names these commands had before v4, see the
> [Migration Guide](test-migration.md).

---

## /craft:test — Unified Test Runner

### Synopsis

```bash
/craft:test [category] [mode] [--path PATH] [--filter PATTERN]
            [--coverage] [--watch] [--dry-run]
```

### Quick Examples

```bash
/craft:test                         # Run all tests (default mode)
/craft:test unit                    # Unit tests only
/craft:test e2e                     # End-to-end tests only
/craft:test hub                     # Hub domain tests only
/craft:test debug                   # Verbose output with traces
/craft:test unit --filter="auth"    # Unit tests matching "auth"
/craft:test --coverage              # Run with coverage report
/craft:test --watch                 # Re-run on file changes
/craft:test --dry-run               # Preview execution plan
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `category` | Test category filter (see [Category Filtering](#category-filtering)) | All tests |
| `mode` | Execution mode: `default`, `debug`, `optimize`, `release` | `default` |
| `--path PATH` | Test file or directory to run | `tests/` |
| `--filter PATTERN` | Test name filter (`-k` flag) | All tests |
| `--coverage` | Enable coverage reporting | `false` |
| `--watch` | Re-run tests on file changes | `false` |
| `--dry-run`, `-n` | Preview execution plan without running | `false` |

### Category Filtering

Filter by tier (mutually exclusive) or domain (combinable with tiers):

**Tiers:**

| Tier | Marker | Typical Count | Speed |
|------|--------|---------------|-------|
| `unit` | `@pytest.mark.unit` | ~489 | < 2s |
| `integration` | `@pytest.mark.integration` | ~568 | < 30s |
| `e2e` | `@pytest.mark.e2e` | ~333 | < 60s |
| `smoke` | `@pytest.mark.smoke` | subset | < 30s |

**Domains:** `hub`, `claude_md`, `branch_guard`, `orchestrator`, `commands`, `structure`, `docs`, `badge`, `brainstorm`, `release`, `marketplace`, `formatting`, `dependency`, `site`

**Combining filters:**

```bash
/craft:test "unit and hub"              # Unit tests for hub only
/craft:test "integration and not slow"  # Fast integration tests
/craft:test "e2e and branch_guard"      # Branch guard e2e only
```

### Modes

| Mode | Budget | pytest Flags | Use Case |
|------|--------|-------------|----------|
| **default** | < 30s | `-x -q --tb=short` | Quick smoke check |
| **debug** | < 120s | `-v --tb=long --capture=no` | Verbose traces |
| **optimize** | < 180s | `-n auto --dist loadfile` | Parallel execution |
| **release** | < 300s | `--cov --cov-report=term -v --maxfail=5` | Full suite + coverage |

### Replaces

- `/craft:test:run` — Now `/craft:test` (modes work the same)
- `/craft:test:coverage` — Now `/craft:test --coverage`
- `/craft:test:debug` — Now `/craft:test debug`
- `/craft:test:watch` — Now `/craft:test --watch`

---

## /craft:code:test-gen — Test Generator

The command takes no arguments or flags. Describe the tests you want in plain words:

- "Generate tests for my calculate_effect_size function"
- "Create edge case tests for data validation"
- "Write tests to achieve 90% coverage on this module"
- "Add regression test for the bug I just fixed"

It helps to say which framework to use (testthat, Jest, pytest), what coverage you want, and where the existing tests are.

To generate a starter suite from the Jinja2 templates instead, use the separate script `python3 utils/test_generator.py <path>`. See the [Test Architecture Guide](test-architecture.md).

### Replaces

- `/craft:test:cli-gen` — Now `/craft:code:test-gen` (say that the project is a CLI)
- `/craft:test:generate` — Now `/craft:code:test-gen`

---

## See Also

- [Testing Quickstart Tutorial](../tutorials/testing-quickstart.md) — Step-by-step getting started
- [Test Architecture Guide](test-architecture.md) — Template system, detection, tiers
- [Migration Guide](test-migration.md) — Old commands to new commands
- [/craft:check](../commands/check.md) — Pre-flight validation
