# /craft:code:release-watch

> **Unified release tracker for Claude Code CLI and Claude Desktop — structured CHANGELOG parsing, 24h cache, auto-fix proposals**

---

## Synopsis

```bash
/craft:code:release-watch [--count N] [--since vX.Y.Z] [--format fmt] [--product all|code|desktop] [--refresh] [--no-cache] [--auto-fix]
```

**Quick examples:**

```bash
# Check latest 3 releases (default)
/craft:code:release-watch

# Check latest 5 releases
/craft:code:release-watch --count 5

# Only releases after a specific version
/craft:code:release-watch --since v1.0.25

# JSON output for CI
/craft:code:release-watch --format json

# Claude Desktop only
/craft:code:release-watch --product desktop
```

---

## Description

Fetches Claude Code releases from `anthropics/claude-code` via the GitHub API and Claude Desktop notes from the Anthropic support docs, scans release notes for plugin-relevant keywords, categorizes findings, cross-references craft state, and generates action items.

---

## Requirements

- **gh CLI** must be installed and authenticated (`gh auth login`)

---

## Options

| Option | Description | Default |
|--------|-------------|---------|
| `--count` | Number of Code releases to check | 3 |
| `--since` | Only show releases after this version | - |
| `--format` | Output format (terminal\|json\|markdown) | terminal |
| `--product` | Product to track (all\|code\|desktop) | all |
| `--refresh` | Force refresh all cached data | false |
| `--no-cache` | Skip cache entirely | false |
| `--auto-fix` | Generate a `.patch` for safe fixes | false |

---

## Keyword Categories

| Category | Keywords Scanned |
|----------|-----------------|
| Plugin system | `plugin`, `skill`, `command`, `agent`, `hook`, `frontmatter` |
| Schema | `schema`, `field`, `property`, `validation` |
| Deprecation | `deprecated`, `removed`, `breaking`, `migration` |
| New features | `new`, `added`, `support`, `feature`, `capability` |
| Models | `sonnet`, `opus`, `haiku`, `model` |
| Environment | `environment`, `variable`, `CLAUDE_` |

---

## Output Example (JSON)

```json
{
  "version": 2,
  "product": "all",
  "releases_checked": 3,
  "latest_version": "v2.1.59",
  "findings": { "new": [], "deprecated": [], "breaking": [], "fixed": [] },
  "desktop": {
    "entries_checked": 20,
    "latest_date": "February 25, 2026",
    "findings": { "new": [], "deprecated": [], "breaking": [], "fixed": [] }
  },
  "craft_state": { "hardcoded_models": [], "agent_features": {}, "hook_events": [] },
  "action_items": []
}
```

---

## See Also

- [/craft:code:command-audit](command-audit.md) -- Frontmatter validation
- [/craft:code:deps-audit](deps-audit.md) -- Security vulnerability scan
