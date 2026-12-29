# Tutorial: code:release-watch — Track Claude Code Releases

By the end of this tutorial you will have:

- Fetched recent Claude Code releases and identified plugin-relevant changes
- Filtered by product and version
- Used the output to plan your next plugin update

**Prerequisites:** craft installed, internet access, `gh` CLI authenticated.

---

## Step 1: Check Recent Releases

```
/craft:code:release-watch
```

Fetches recent releases from Claude Code and Claude Desktop and surfaces plugin-relevant changes:

```text
RELEASE WATCH — Claude Code + Desktop

Code: <latest tag> (<date>)
  Releases checked: 3
Desktop: <latest date>
  Entries checked: <n>
```

The report sorts findings into NEW, DEPRECATED, BREAKING and FIXED, then lists action items for craft.

---

## Step 2: Limit to Recent Releases

```
/craft:code:release-watch --count 5
/craft:code:release-watch --since v1.0.25
```

---

## Step 3: Filter by Product

```
/craft:code:release-watch --product code
/craft:code:release-watch --product desktop
```

---

## Step 4: Choose Output Format

```
/craft:code:release-watch --format terminal  # Default
/craft:code:release-watch --format json      # Machine-readable
/craft:code:release-watch --format markdown  # Markdown report
```

---

## What's Next

- Use `--product desktop` for Desktop-only monitoring
- Use action items to create issues or feature branches for plugin updates
- Run before every `/release` to check for compatibility changes since the last craft version
