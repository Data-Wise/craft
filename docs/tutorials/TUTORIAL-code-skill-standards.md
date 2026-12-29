# Tutorial: code:skill-standards — Audit Skill Quality

By the end of this tutorial you will have:

- Audited all `skills/**/SKILL.md` files against the Anthropic Skill Standards
- Understood each finding type and its severity
- Applied safe auto-fixes with `--fix`
- Delegated qualitative gaps to `skill-creator` / `plugin-dev:skill-reviewer`

**Prerequisites:** craft installed, working in a Claude Code plugin repo that has a `skills/` directory.

---

## Step 1: Run the Audit

```
/craft:code:skill-standards
```

Scans every `skills/**/SKILL.md` against the vendored standards in
`docs/reference/SKILL-STANDARDS.md`:

```
  🔴 [frontmatter] workflow/example/SKILL.md: missing 'description'
  🟡 [size] workflow/long-example/SKILL.md: SKILL.md is 620 lines, exceeds 500 — move detail to references/

Score: 93/100  (1 errors, 1 warnings)
```

### Reading the Report

| Symbol | Severity | Meaning |
| ------ | -------- | ------- |
| 🔴     | Error    | Required field missing or kebab-case name violation — must fix before releasing |
| 🟡     | Warning  | Size, hygiene, or length guidance — fix when practical |

**Score** = 100 − (5 × errors) − (2 × warnings), floored at 0.

---

## Step 2: Apply Safe Auto-Fixes

```
/craft:code:skill-standards --fix
```

`--fix` strips version tags from headings in reference files, inserts table-of-contents
stubs in long reference files and normalizes `SKILL.md` frontmatter keys. It never rewrites
descriptions or prose.

After `--fix` runs, verify the changes with `git diff`, then re-run without `--fix` to
confirm the score improved.

---

## Step 3: Machine-Readable Output

```
/craft:code:skill-standards --format json
```

Emits a JSON array — one object per finding:

```json
[
  {
    "severity": "warning",
    "category": "size",
    "path": "/path/to/craft/skills/workflow/long-example/SKILL.md",
    "message": "SKILL.md is 620 lines, exceeds 500 — move detail to references/"
  }
]
```

Pipe to `jq` for filtering:

```bash
python3 scripts/skill_standards_audit.py --json | jq '[.[] | select(.severity=="error")]'
```

---

## Step 4: Refresh the Standards Reference

```
/craft:code:skill-standards --refresh-standards
```

Updates the provenance block (date and source URLs) in `docs/reference/SKILL-STANDARDS.md`.
The prose content itself is not overwritten — prose synthesis is a manual step when
Anthropic publishes a substantive update to the authoring guidelines.

Run this once per quarter or whenever Anthropic announces skill-authoring changes.

---

## Step 5: Fix Qualitative Gaps

Auto-fix handles structural issues. For content quality — rewriting a weak description,
adding missing trigger phrases, improving `when_to_use` specificity — delegate to the
skill-authoring tools:

**Rewrite a single skill:**

```
Use skill-creator to improve the description and trigger in skills/workflow/brainstorm/SKILL.md.
Current description: "Brainstorming support" (too vague).
Target: specific, action-oriented, well under the 1536-character limit.
```

**Review a skill for overall quality:**

```
/plugin-dev:skill-reviewer skills/release/SKILL.md
```

The `plugin-dev:skill-reviewer` agent checks trigger effectiveness, example coverage,
and whether the `when_to_use` clause would fire correctly in the Claude Code NL routing path.

---

## Step 6: Pre-Release Gate

Add to your pre-release checklist:

```
/craft:code:skill-standards
```

The script exits 2 on errors, 1 on warnings only and 0 when clean. CI can gate on errors only:

```bash
python3 scripts/skill_standards_audit.py --json | jq 'any(.[]; .severity == "error")' | grep -q false
```

A clean run has no findings and scores 100/100.

---

## Summary

| Flag                    | Effect                                                          |
| ----------------------- | --------------------------------------------------------------- |
| *(none)*                | Terminal report — errors + warnings, score; exits 2 on errors, 1 on warnings only, 0 when clean |
| `--fix`                 | Apply the safe fixes from Step 2, then report what is left |
| `--format json`         | Machine-readable array (pipe to `jq`)                          |
| `--refresh-standards`   | Update provenance block in `docs/reference/SKILL-STANDARDS.md` |

**Reference:** `docs/reference/SKILL-STANDARDS.md` — canonical Anthropic Skill Standards, vendored offline.
