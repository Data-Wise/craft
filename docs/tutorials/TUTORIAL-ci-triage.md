# Tutorial: ci:triage — Diagnose a Failing CI Check

By the end of this tutorial you will have:

- Triaged a failing CI run to determine if it's PR-caused or pre-existing
- Received a recommended action (re-run / `--admin` merge / fix)
- Used JSON output to script triage decisions

**Prerequisites:** craft installed, `gh` CLI authenticated, a PR with a failing check.

---

## Step 1: Triage the Current PR

```
/craft:ci:triage
```

The command fetches the failing check logs, analyzes them, and classifies the failure:

```text
┌─ CI TRIAGE ─ Validate Plugin Structure ─────────────────────────┐
│ Verdict:    PRE-EXISTING   (confidence: HIGH)                    │
│ Evidence:   tests/test_mermaid_dogfood.py:42                     │
│             tests/test_mermaid_e2e.py:45                         │
│ Recommend:  --admin merge may be justified; confirm the         │
│             failure is unrelated to your diff first.            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 2: Triage a Specific PR

```
/craft:ci:triage 176
```

Or specify a different repo:

```
/craft:ci:triage 176 --repo OWNER/NAME
```

---

## Step 3: Understand Classification

| Classification | Meaning | Recommended Action |
|----------------|---------|-------------------|
| `DIFF-CAUSED` | The failure is in files this PR changed | Fix the code, then re-push |
| `PRE-EXISTING` | The failure is outside this PR's diff | `--admin` merge may be justified; confirm it is unrelated first |
| `INFRA-FLAKE` | Runner or network problem, not the code | Re-run: `gh run rerun <run-id> --failed` |
| `INFRA-STUCK` | The check is stuck pending | `--admin` candidate after about 3 minutes |
| `PARTIAL` | Some failures are in the diff, some are not | Fix the diff-owned failures, then re-evaluate the rest |

---

## Step 4: JSON Output

```
/craft:ci:triage --json
```

Returns:

```json
{
  "checks": [
    {"name": "...", "state": "FAILURE", "run_id": "123",
     "class": "PRE-EXISTING", "confidence": "HIGH",
     "evidence": ["tests/x.py:42"], "recommendation": "..."}
  ],
  "summary": {"diff_caused": 0, "pre_existing": 1, "infra_flake": 0, "partial": 0}
}
```

---

## What's Next

- If `DIFF-CAUSED`, fix the failing code and push a new commit
- If `PRE-EXISTING` or `INFRA-STUCK`, consider `gh pr merge --admin` after confirming the failure is unrelated to your diff
- If `INFRA-FLAKE`, re-run the failed jobs
- Use `/craft:ci:watch` to monitor a re-triggered run
