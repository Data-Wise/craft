# Tutorial: code:command-audit — Validate Command Frontmatter

By the end of this tutorial you will have:

- Audited all command, skill and agent files for frontmatter health
- Identified deprecated fields and structural issues
- Used `--fix` to auto-correct safe violations

**Prerequisites:** craft installed, working in the craft plugin repo.

---

## Step 1: Run the Audit

```
/craft:code:command-audit
```

Scans `commands/`, `skills/` and `agents/` for frontmatter validity and prints a report like this:

```
╔═════════════════════════════════════════════════════════════╗
║  COMMAND AUDIT                                              ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║  Scanning commands/, skills/, agents/...                    ║
║                                                             ║
║  ✓ 104 files scanned                                        ║
║  ✗ 1 errors found                                           ║
║  ⚠ 0 warnings found                                         ║
║                                                             ║
╠═════════════════════════════════════════════════════════════╣
║  ERRORS                                                     ║
║  ✗ commands/foo/bar.md: invalid field 'trigger'             ║
╠═════════════════════════════════════════════════════════════╣
║  Health Score: 95/100                                       ║
╚═════════════════════════════════════════════════════════════╝
```

The score is 100 − (5 × errors) − (2 × warnings), floored at 0.

---

## Step 2: Strict Mode

```
/craft:code:command-audit --strict
```

Treats warnings as errors (exit code 2). Use before releases to ensure zero-tolerance compliance.

---

## Step 3: Auto-Fix Safe Issues

```
/craft:code:command-audit --fix
```

`--fix` removes invalid frontmatter fields and renames `args` to `arguments`. Other issues need a manual fix.

---

## Step 4: Choose Output Format

```
/craft:code:command-audit --format terminal  # Default
/craft:code:command-audit --format json      # Machine-readable
/craft:code:command-audit --format markdown  # Markdown report
```

---

## What's Next

- Run before every PR that adds or modifies commands
- Run `./scripts/docs-staleness-check.sh` to check that each command is covered in the docs
- Use `./scripts/validate-counts.sh` to verify command count consistency across all docs
