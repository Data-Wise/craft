# Quick Reference: Testing

**Unified test runner and generator** — 2 commands, with tiered execution.

**Version:** 2.22.0 | **Engine:** `utils/test_generator.py`

> **Note (2026-07 v4 consolidation):** `/craft:test:gen` was renamed to
> `/craft:code:test-gen`. `/craft:test:template` was removed with no
> replacement.

---

## Quick Decision Tree

```text
What do you need?
│
├─ Run existing tests?
│   └─ /craft:test [category] [mode]
│
├─ Generate tests?
│   └─ /craft:code:test-gen
│
└─ Coming from old commands?
    └─ See migration table below
```

---

## Commands at a Glance

| Command | Purpose | Example |
|---------|---------|---------|
| `/craft:test` | Run tests | `/craft:test unit` |
| `/craft:code:test-gen` | Generate tests (renamed from `/craft:test:gen`, v4) | `/craft:code:test-gen` |

---

## /craft:test — Runner

```bash
/craft:test                          # All tests, default mode
/craft:test unit                     # Unit tier only
/craft:test e2e debug                # E2E with verbose output
/craft:test "unit and hub"           # Combined filter
/craft:test --coverage               # With coverage report
/craft:test --watch                  # Re-run on changes
/craft:test --dry-run                # Preview plan
```

### Tiers

| Tier | Speed | Scope |
|------|-------|-------|
| `smoke` | < 30s | Subset for quick validation |
| `unit` | < 2s each | Pure functions, no I/O |
| `integration` | < 10s each | Subprocess, filesystem |
| `e2e` | < 60s each | Full workflows |

### Modes

| Mode | Flags | Use Case |
|------|-------|----------|
| `default` | `-x -q --tb=short` | Quick check |
| `debug` | `-v --tb=long --capture=no` | Troubleshooting |
| `optimize` | `-n auto --dist loadfile` | Parallel |
| `release` | `--cov -v --maxfail=5` | Pre-release |

### Domain Markers

```text
hub  claude_md  branch_guard  orchestrator  teaching  commands
structure  docs  badge  brainstorm  release  marketplace
formatting  dependency  site  snapshot  property  contract
```

---

## /craft:code:test-gen — Generator (renamed from `/craft:test:gen`, v4)

```bash
/craft:code:test-gen    # Generate tests for the code you name
```

The tables below describe the template engine, `python3 utils/test_generator.py <path>`. It writes test files unless you add `--dry-run`.

### Project Detection

| Indicator | Type | Templates |
|-----------|------|-----------|
| `.claude-plugin/plugin.json` | plugin | 7 test files + conftest |
| `*.plugin.zsh` | zsh | 5 bash test files |
| `pyproject.toml` + `[project.scripts]` | cli | 7 test files + conftest |
| `mcp-server/` | mcp | 5 test files + conftest |

### Template Variables

| Variable | Plugin | ZSH | CLI | MCP |
|----------|--------|-----|-----|-----|
| `project_name` | plugin.json | dir name | manifest | manifest |
| `commands` | glob | - | --help | - |
| `skills` | glob | - | - | - |
| `agents` | glob | - | - | - |
| `functions` | - | grep | - | - |
| `tools` | - | - | - | manifest |
| `resources` | - | - | - | manifest |

---

## Migration from Old Commands

| Old | New | Notes |
|-----|-----|-------|
| `/craft:test:run` | `/craft:test` | Same modes |
| `/craft:test:coverage` | `/craft:test --coverage` | Flag instead of command |
| `/craft:test:debug` | `/craft:test debug` | Mode argument |
| `/craft:test:watch` | `/craft:test --watch` | Flag instead of command |
| `/craft:test:cli-gen` | `/craft:code:test-gen` | Renamed |
| `/craft:test:generate` | `/craft:code:test-gen` | Renamed |
| `/craft:test:cli-run` | `/craft:test` | Consolidated |

---

## Template Directory

```text
templates/
├── _base/                    # Shared partials
│   ├── conftest_shared.py.j2 # sys.path, project_root, temp_dir
│   ├── helpers.py.j2         # read_file, extract_frontmatter
│   └── bash_header.sh.j2     # pass_test, fail_test, summary
├── plugin/  (7 templates)    # Claude Code plugins
├── zsh/     (5 templates)    # ZSH plugins
├── cli/     (7 templates)    # Python/Node CLIs
└── mcp/     (5 templates)    # MCP servers
```

---

## Key Files

| File | Purpose |
|------|---------|
| `pyproject.toml` | Pytest markers, addopts |
| `tests/conftest.py` | Shared fixtures |
| `tests/helpers.py` | Shared utilities |
| `templates/registry.json` | Detection rules, variable schemas |
| `utils/test_generator.py` | Rendering engine |

---

## See Also

- [Testing Quickstart](../tutorials/testing-quickstart.md) — Step-by-step tutorial
- [Test Commands Reference](../guide/test-commands.md) — Full options and examples
- [Test Architecture Guide](../guide/test-architecture.md) — How the system works
- [Migration Guide](../guide/test-migration.md) — Old commands to new
