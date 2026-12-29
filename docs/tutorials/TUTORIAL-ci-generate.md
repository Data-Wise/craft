# Tutorial: ci:generate — Generate a GitHub Actions Workflow

By the end of this tutorial you will have:

- Generated a complete GitHub Actions CI workflow for your project
- Picked a template with `--template`
- Used orchestration mode for larger setups

**Prerequisites:** craft installed, `ci:detect` has been run (or will be run automatically).

---

## Step 1: Generate a Workflow

```
/craft:ci:generate
```

This runs `ci:detect` internally, then generates a `.github/workflows/ci.yml` file:

```yaml
name: CI
on:
  push:
    branches: [main, dev]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
      - run: npm ci
      - run: npx eslint .
      - run: npx jest --coverage
      - run: npx tsc --noEmit
```

---

## Step 2: Preview Before Writing

```
/craft:ci:generate --dry-run
```

Shows the generated YAML without writing the file. Review it before committing.

---

## Step 3: Use a Template

```
/craft:ci:generate --template python
```

The default, `auto`, picks the template from project detection. To force one, pass `python`, `node`, `r`, `rust`, `go` or `plugin`.

---

## Step 4: Specify Output Path

```
/craft:ci:generate --output .github/workflows/test.yml
```

Useful for generating a separate workflow for PRs vs. main branch.

---

## Step 5: Generate with Orchestration

For larger setups:

```
/craft:ci:generate --orch
```

Hands workflow generation to the orchestrator. Add `--dry-run` to preview the plan first.

---

## What's Next

- Run `/craft:ci:validate` to verify the generated workflow matches your project config
- Use `/craft:ci:watch` after pushing to monitor the first run
- See `/craft:ci:triage` if the first run fails
