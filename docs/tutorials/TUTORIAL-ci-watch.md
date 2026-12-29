# Tutorial: ci:watch — Poll a CI Run to Completion

By the end of this tutorial you will have:

- Watched a CI run poll to completion and received a routing decision
- Used `--bg` to get a polling command you can run outside your session
- Handled a green result (merge suggestion) and a red result (triage)

**Prerequisites:** craft installed, `gh` CLI authenticated, a recent push with a CI run in progress.

---

## Step 1: Watch the Latest Run

```
/craft:ci:watch
```

Polls the current branch's latest CI run every 15 seconds until it completes, then prints the next action:

```text
┌─ CI WATCH ─ Craft CI ───────────────────────────────────────────┐
│ Branch:     feature/ci-watch                                    │
│ Conclusion: SUCCESS ✓        Duration: 3m43s                    │
│ Next:       feature → dev — ready to merge:                     │
│             gh pr merge <pr> --squash                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 2: Watch a Specific PR

```
/craft:ci:watch --target "#176"
```

---

## Step 3: Run in the Background

```
/craft:ci:watch --bg
```

Prints a ready-made polling command and exits. Run that command yourself, for example in another terminal; your session stays free for other work.

---

## Step 4: Handle a Red Result

When CI fails, `ci:watch` does a light inline triage of the clear cases and points you to `/craft:ci:triage` when the cause is ambiguous:

```text
┌─ CI WATCH ─ Craft CI ───────────────────────────────────────────┐
│ Branch:     feature/ci-watch                                    │
│ Conclusion: FAILURE ✗        Duration: 3m20s                    │
│ Failed:     Validate Plugin Structure                           │
│ Next:       Pre-existing/infra? → see criteria below.           │
│             Unsure → /craft:ci:triage <pr>                      │
└─────────────────────────────────────────────────────────────────┘
```

If the failing step touches a file in your PR diff, fix it with `/craft:ci:fix`.

---

## Step 5: JSON Output

```
/craft:ci:watch --json
```

Returns `{run_id, workflow, conclusion, next_action}` instead of the box, for scripting.

---

## What's Next

- If green on a feature branch, merge: `gh pr merge <pr> --squash`
- If green on a run bound for `main`, run `/craft:ci:status --post-release`
- If red because of your diff, fix the code and push
- If red and you are unsure why, run `/craft:ci:triage` for the full classification
