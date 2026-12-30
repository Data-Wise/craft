---
title: "Generate Tests for a Project"
description: "Generate tests for your code with /craft:code:test-gen (renamed from /craft:test:gen in v4)"
category: "cookbook"
level: "beginner"
time_estimate: "5 minutes"
related:
  - guide/test-commands.md
  - guide/test-architecture.md
  - tutorials/testing-quickstart.md
---

# Generate Tests for a Project

> **Note (2026-07 v4 consolidation):** renamed from `/craft:test:gen` to
> `/craft:code:test-gen`. `/craft:test:template` was removed with no
> replacement.

## Problem

You have code with few or no tests and want Claude to write them.

## Solution

### 1. Ask for tests

```bash
/craft:code:test-gen
```

The command takes no flags. Describe what you want in plain language:

- **Code to test**: the functions or module
- **Framework**: testthat, Jest, pytest, etc.
- **Coverage goals**: which scenarios to cover
- **Existing tests**: any you already have, to avoid duplicates

For example: "Generate pytest tests for `src/parser.py`, covering malformed input."

### 2. Review the test plan

The command analyzes the code, designs test cases, then writes the tests. Check that the plan covers the cases you care about.

### 3. Run generated tests

```bash
/craft:test unit
```

## Explanation

The command works in 4 steps:

1. **Analyze** — Identifies inputs, outputs, decision points and dependencies
2. **Design** — Plans happy path, edge case, error and boundary tests
3. **Generate** — Writes one test per behavior, with clear names
4. **Review coverage** — Checks for gaps and adds tests where needed

## Variations

### Generate only unit tests

Say so in the request: "Generate unit tests only for `src/parser.py`."

### Generate a template-based suite

Craft's repository also has a template engine that detects the project type (plugin, ZSH plugin, CLI or MCP server) and renders a full suite. From a clone of the craft repository:

```bash
python3 utils/test_generator.py /path/to/project --dry-run   # preview
python3 utils/test_generator.py /path/to/project             # write the files
```

Existing test files are skipped, never overwritten.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Tests fail after generation | Read the failing assertion first: fix the code if it found a real bug, or correct the test |
| `utils/test_generator.py` says `jinja2` is required | `pip install jinja2` |

## Related

- [Testing Quickstart](../../tutorials/testing-quickstart.md) — Full step-by-step tutorial
- [Test Architecture](../../guide/test-architecture.md) — How the template system works
- [Test Commands Reference](../../guide/test-commands.md) — Running tests
