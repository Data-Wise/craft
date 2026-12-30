# Code & Testing Commands

Development workflow tools: 13 `code` commands plus `/craft:test`. Several support execution modes.

## When to Use What

| Scenario | Command | Why |
|----------|---------|-----|
| Quick style check before commit | `/craft:code:lint` | Fast default mode (< 10s) |
| Full pre-flight validation | `/craft:check` | Runs lint + tests + links together |
| Deep debugging with traces | `/craft:code:lint debug` | Verbose output with fix suggestions |
| Run unit tests | `/craft:test unit` | Runs pytest, filtered by the `unit` marker |
| Run one kind of test | `/craft:test e2e` | Filters by category (unit, integration, e2e, smoke) |
| Run CI checks locally | `/craft:ci:local` | Full CI pipeline without pushing |
| Check for vulnerabilities | `/craft:code:deps-audit` | Security-focused dependency scan |
| Pre-release validation | `/craft:code:lint release` | Comprehensive + types + security |

**Common confusion:**

- **lint vs check** — `lint` checks code style only; `check` validates docs, links, and counts too
- **test vs code:test-gen** — `test` runs tests; `code:test-gen` generates test suites (renamed from `test:gen` in v4)
- **lint vs ci:local** — `lint` checks one thing fast; `ci:local` runs the full CI pipeline locally

---

## Linting & Code Quality

### /craft:code:lint

```bash
/craft:code:lint                # default mode
/craft:code:lint debug          # Verbose with suggestions
/craft:code:lint optimize       # Fast parallel linting
```

## Testing

### /craft:test

```bash
/craft:test                 # default mode
/craft:test debug           # Verbose test output
/craft:test release         # Full suite with coverage
```

## CI/CD Commands

### /craft:ci:fix

Auto-fix common CI/CD issues (linting, formatting, missing files).

### /craft:ci:local

Run CI checks locally before pushing.

## Dependencies

### /craft:code:deps-audit

Security audit of dependencies with vulnerability reports.

### /craft:code:deps-check

Check for outdated dependencies and breaking changes.

## Documentation Integration

### /craft:code:docs-check

Validate code documentation is up-to-date with implementation.

## Release Management

### /craft:code:release

Complete release checklist (tests, docs, changelog, version bump).

## Advanced Testing

### /craft:code:test-gen

Generate test cases for code. (renamed from `test:gen` in v4)

### /craft:test

Run the project's tests, with optional category filters and modes.

### /craft:test --watch

Watch mode for continuous testing during development.

## Release & Compatibility

### /craft:code:command-audit

Validate command frontmatter, find deprecated patterns, report health score.

### /craft:code:release-watch

Unified release tracker for Claude Code CLI and Claude Desktop — structured CHANGELOG parsing, 24h cache, auto-fix proposals, and `--product` flag for scoped tracking (`all`, `code`, or `desktop`).

### /craft:code:skill-standards

Audit skill quality against Anthropic authoring standards.

### Feature sync

Ask "sync features" (`sync-features` skill) to chain command-audit and release-watch (both products) into a prioritized action plan.

## Other Commands

- `/craft:code:debug` - Systematic debugging
- `/craft:code:demo` - Create demonstrations
- `/craft:code:fewer-prompts` - Build a permission allowlist from recent transcripts
- `/craft:code:refactor` - Refactoring guidance
- `/craft:arch:review` - Architecture review
- `test-strategist` skill (ask "plan test strategy") - Testing strategy
