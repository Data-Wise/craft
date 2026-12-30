# /craft:next

> **Picks one next task for you and says why.**

Use it when several tasks are open and choosing between them is the hard part.

---

## Synopsis

```bash
/craft:next
```

It takes no arguments.

## What it does

1. Reads the "Next Action" section of the project's `.STATUS` file, what you just finished, and what is blocked.
2. Ranks the open tasks: newly unblocked work first, then work in progress, then quick wins under 15 minutes, then important work that is not urgent.
3. Suggests **one** task, with the file to open, a time estimate and the reason.
4. Lists two or three alternatives, including a quick win.

If it finds no clear task, it says so and offers ways to get unstuck.

## See Also

- [/craft:restore](restore.md): recover the context of an earlier session
- [/craft:finish](finish.md): close a session and record what comes next
- [/craft:hub](hub.md): browse all commands
- Source: `commands/next.md`
