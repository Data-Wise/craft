# /craft:refine

> **Rewrites a rough prompt into a clear one, then asks what to do with it.**

---

## Synopsis

```bash
/craft:refine "your rough prompt"
```

## What it does

1. Reads the project context.
2. Rewrites your prompt and shows the before and after, plus a block you can copy.
3. Asks what to do next: **Execute now**, **Copy for elsewhere**, **Edit first** or **Skip**.

Run on its own, the command stops after that question.

## Refine inside another command

Several commands accept `--refine`, which improves the request before they act on it. See
[Refine flag help](../help/refine-flag.md) for the list and the details.

## See Also

- [Refine flag tutorial](../tutorials/TUTORIAL-refine-flag.md)
- [Refine a prompt before running](../cookbook/recipes/refine-before-running.md)
- [/craft:hub](hub.md): browse all commands
- Source: `commands/refine.md` and the `prompt-refiner` skill
