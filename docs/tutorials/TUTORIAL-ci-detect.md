# Tutorial: ci:detect — Detect Project CI Requirements

By the end of this tutorial you will have:

- Detected your project's build tools, test frameworks, and CI requirements automatically
- Understood the detection output format
- Used detection as the first step in CI generation

**Prerequisites:** craft installed, a project directory with code.

---

## Step 1: Run Detection

```
/craft:ci:detect
```

The command scans your project root and outputs a structured summary:

```text
╭─ Project Detection ─────────────────────────────────────╮
│  📦 Type:      Python                                   │
│  🔧 Build:     uv (pyproject.toml + uv.lock)           │
│  🧪 Tests:     pytest (tests/)                         │
│  📊 Coverage:  ✓ configured                            │
│  🔍 Linting:   ruff                                    │
│  📝 Types:     mypy                                    │
│  📚 Docs:      mkdocs                                  │
│  🔄 CI:        ❌ not configured                       │
├─────────────────────────────────────────────────────────┤
│  📋 Recommended: python-uv-ci.yml                       │
╰─────────────────────────────────────────────────────────╯
```

---

## Step 2: Detect a Non-Root Path

For monorepos or scoped detection:

```
/craft:ci:detect --path packages/api
```

---

## Step 3: Output as JSON

For scripting or piping into other tools:

```
/craft:ci:detect --output json
```

---

## Step 4: Preview the File List

```
/craft:ci:detect --dry-run
```

Lists the files that would be analyzed, without reading them. The command is read-only either way.

---

## What's Next

- Use `/craft:ci:generate` to turn detection output into a full GitHub Actions workflow
- Use `/craft:ci:validate` to check an existing workflow against the detected requirements
- Run `/craft:ci:local` to execute the detected steps locally before pushing
