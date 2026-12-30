# Test Command Migration Guide

> **Mapping old test commands to the new unified system**

---

## Command Mapping

| Old Command | New Command | Notes |
|-------------|-------------|-------|
| `/craft:test:run` | `/craft:test` | Same modes (default, debug, optimize, release) |
| `/craft:test:run debug` | `/craft:test debug` | Identical behavior |
| `/craft:test:run release` | `/craft:test release` | Identical behavior |
| `/craft:test:coverage` | `/craft:test --coverage` | Now a flag instead of separate command |
| `/craft:test:debug` | `/craft:test debug` | Now a mode instead of separate command |
| `/craft:test:watch` | `/craft:test --watch` | Now a flag instead of separate command |
| `/craft:test:cli-gen` | `/craft:code:test-gen` | Say in plain words that the project is a CLI |
| `/craft:test:cli-run` | `/craft:test` | Merged into unified runner |
| `/craft:test:generate` | `/craft:code:test-gen` | Describe the project and the tests you want |

---

## What Changed

### Before (7 commands)

```bash
/craft:test:run                    # Run tests
/craft:test:run debug              # Debug mode
/craft:test:coverage               # Coverage report
/craft:test:debug                  # Debug (duplicate of run debug)
/craft:test:watch                  # Watch mode
/craft:test:cli-gen                # Generate CLI tests
/craft:test:cli-run                # Run CLI tests
/craft:test:generate               # Generate test suite
```

### After (2 commands)

```bash
/craft:test                        # Run tests (modes, categories, flags)
/craft:code:test-gen               # Generate tests from a plain-language request
```

---

## New Capabilities

Features that didn't exist in the old commands:

| Feature | Command | Description |
|---------|---------|-------------|
| Category filtering | `/craft:test unit` | Filter by tier (unit/integration/e2e) |
| Domain filtering | `/craft:test hub` | Filter by domain (hub, claude_md, etc.) |
| Combined filters | `/craft:test "unit and hub"` | Two-dimensional filtering |
| Template-based generation | `python3 utils/test_generator.py <path>` | Detect plugin/zsh/cli/mcp and render a starter suite |

---

## Infrastructure Changes

### New Files

| File | Purpose |
|------|---------|
| `pyproject.toml` | pytest configuration with marker definitions |
| `tests/helpers.py` | Shared utilities extracted from 9+ test files |
| `templates/registry.json` | Template metadata and detection rules |
| `templates/{_base,plugin,zsh,cli,mcp}/` | Jinja2 template directories |

### Modified Files

| File | Change |
|------|--------|
| `tests/conftest.py` | Added 6 shared fixtures |
| All 66 test files | Added `pytestmark` assignments |
| 9 CheckResult files | Migrated to native pytest assertions (60% line reduction) |

---

## See Also

- [Test Commands Reference](test-commands.md) — Full argument and flag reference
- [Testing Quickstart](../tutorials/testing-quickstart.md) — Step-by-step getting started
- [Test Architecture Guide](test-architecture.md) — Template system and tier design
