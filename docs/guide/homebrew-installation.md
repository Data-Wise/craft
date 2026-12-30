# Homebrew Installation Guide

⏱️ **5 minutes** • 🟢 Beginner • ✓ Complete setup

> **TL;DR** (30 seconds)
>
> - **What:** Install Craft via Homebrew for automatic updates
> - **Why:** Homebrew manages versions and dependencies
> - **How:** `brew install data-wise/tap/craft` → verify with `/craft:hub`
> - **After upgrades:** Just `brew upgrade data-wise/tap/craft` and restart Claude Code (auto-syncs!)

---

## Quick Install

```bash
# Add the tap
brew tap data-wise/tap

# Install Craft
brew install data-wise/tap/craft
```

!!! warning "Use the full name"
    `brew install craft` installs a different app, the Craft document editor. Homebrew has a cask with the same name and picks it first.

That's it! The post-install script automatically:

1. Creates symlinks to `~/.claude/plugins/craft`
2. Registers with the `local-plugins` marketplace
3. Enables the plugin in Claude Code settings
4. Syncs the plugin registry with `claude plugin update`

!!! note "Installing while Claude Code is running"
    If Claude Code is running during installation, auto-enable is skipped to avoid file conflicts. You'll see: "Claude Code is running - skipped auto-enable". Just run `claude plugin install craft@local-plugins` after installation.

---

## Verify Installation

```bash
# Check Homebrew installation
brew info data-wise/tap/craft

# Verify in Claude Code
/craft:hub
```

You should see all 48 commands listed.

---

## How It Works

### Plugin Chain

Homebrew uses a symlink chain to integrate with Claude Code:

```
~/.claude/local-marketplace/craft
    ↓ (symlink)
~/.claude/plugins/craft
    ↓ (symlink)
/opt/homebrew/opt/craft/libexec
    ↓ (actual files)
/opt/homebrew/Cellar/craft/<version>/libexec
```

### Claude Code Plugin System

Claude Code discovers plugins through:

| Component | Purpose |
|-----------|---------|
| **Marketplace** | `local-plugins` registered at `~/.claude/local-marketplace` |
| **Registry** | `~/.claude/plugins/installed_plugins.json` tracks versions |
| **Cache** | `~/.claude/plugins/cache/local-plugins/craft/<version>/` stores loaded files |

---

## Updating After Homebrew Upgrade

### TL;DR - No Manual Steps Needed! ✅

```bash
brew upgrade data-wise/tap/craft
# Restart Claude Code
```

That's it! The post-install hook automatically syncs the plugin registry. **No manual `claude plugin update` needed.**

---

### What Happens Automatically

When you run `brew upgrade data-wise/tap/craft`, the Homebrew formula's `post_install` hook automatically:

1. ✅ Strips unrecognized plugin.json keys (schema cleanup)
2. ✅ Runs install script with 30s timeout (symlinks, marketplace, auto-enable)
3. ✅ Syncs Claude Code plugin registry via `claude plugin update`

Each step is independently error-isolated — if one fails, the others still run.

**Result:** Next time you restart Claude Code, it loads the new version.

---

### When Manual Sync IS Needed (Rare)

Manual sync is **only needed** if you see this warning during upgrade:

```
⚠️  Could not auto-sync plugin registry (Claude CLI not in PATH)
    Run manually: claude plugin update craft@local-plugins
```

**Why this happens:**

- Claude CLI not installed or not in PATH during upgrade
- The `claude` command failed for some reason

**Fix:**

```bash
claude plugin update craft@local-plugins
```

**99% of users won't see this** - automatic sync works if Claude Code is installed normally.

---

### How to Verify Update Worked

After `brew upgrade data-wise/tap/craft` and restarting Claude Code:

```bash
# Check what Claude Code loaded
claude plugin list | grep -A1 'craft@'

# Should show: craft@local-plugins
#   Version: 4.X.X
```

Or check the registry directly:

```bash
cat ~/.claude/plugins/installed_plugins.json | jq '.plugins["craft@local-plugins"][0].version'
# Should match: brew info data-wise/tap/craft | grep "craft:"
```

If versions don't match, run manual sync once:

```bash
claude plugin update craft@local-plugins
```

---

## Troubleshooting

### Auto-Enable Skipped

**Symptom:** Message says "Claude Code is running - skipped auto-enable"

**Cause:** The installer detected Claude Code has `settings.json` open and skipped modification to avoid conflicts.

**Fix:**

```bash
claude plugin install craft@local-plugins
```

This is expected behavior when installing while Claude Code is running.

---

### Installation Hangs (Pre-v1.18.0 only)

**Symptom:** `brew install` or `brew upgrade` hangs during post-install

**Cause:** Older formula versions attempted to modify `settings.json` without checking for Claude.

**Fix (if stuck now):**

```bash
# Find and kill the stuck process
ps aux | grep craft-install
kill <PID>

# Then manually enable
claude plugin install craft@local-plugins
```

**Prevention:** Upgrade to latest formula: `brew update && brew reinstall data-wise/tap/craft`

---

### Plugin Not Loading

**Symptom:** `/craft:hub` not recognized after install

**Fix:**

```bash
# Re-run install script
craft-install

# Or manually create symlink
ln -sf /opt/homebrew/opt/craft/libexec ~/.claude/plugins/craft

# Update registry
claude plugin update craft@local-plugins

# Restart Claude Code
```

### Version Mismatch

**Symptom:** Registry shows old version after `brew upgrade`

**Fix:**

```bash
claude plugin update craft@local-plugins
```

### Symlink Permission Denied

**Symptom:** `ln: failed to create symbolic link`

**Fix:**

```bash
# Remove existing directory/symlink
rm -rf ~/.claude/plugins/craft

# Create fresh symlink
ln -s /opt/homebrew/opt/craft/libexec ~/.claude/plugins/craft
```

### Cache Cleanup

**Symptom:** Multiple old versions accumulating

**Fix:**

```bash
# List cached versions
ls ~/.claude/plugins/cache/local-plugins/craft/

# Remove old versions (keep current)
rm -rf ~/.claude/plugins/cache/local-plugins/craft/1.16.0
rm -rf ~/.claude/plugins/cache/local-plugins/craft/1.6.0-dev
```

---

## Available Commands

After installation, these Homebrew-provided commands are available:

| Command | Description |
|---------|-------------|
| `craft-install` | Create symlinks and register with Claude Code |
| `craft-uninstall` | Remove symlinks |

---

## Uninstallation

```bash
# Remove via Homebrew
brew uninstall data-wise/tap/craft

# The post-uninstall script automatically removes symlinks
```

To manually clean up:

```bash
# Remove symlinks
rm -f ~/.claude/plugins/craft
rm -f ~/.claude/local-marketplace/craft

# Clear cache
rm -rf ~/.claude/plugins/cache/local-plugins/craft
```

---

## For Plugin Authors: `.craft/homebrew.json`

If you distribute your own plugin via Homebrew, add a `.craft/homebrew.json` to your project root:

```json
{
  "formula_name": "my-plugin",
  "tap": "my-org/tap",
  "source_type": "github"
}
```

This config is used by `/craft:dist:homebrew` and the `/release` skill (Step 10) to reliably identify the formula name and tap location. Without it, the system falls back to git remote URL parsing or directory basename.

See the [Homebrew Automation Guide](homebrew-automation.md) for full details on formula management, auditing, and workflow hardening.

---

## Other Homebrew Plugins

The same pattern applies to other Data-Wise plugins. All use Claude detection to avoid conflicts during installation.

| Plugin | Install Command | Commands |
|--------|-----------------|----------|
| **craft** | `brew install data-wise/tap/craft` | 48 commands |
| **rforge** | `brew install data-wise/tap/rforge` | 15 commands |
| **scholar** | `brew install data-wise/tap/scholar` | 48 commands |
| **himalaya-mcp** | `brew install data-wise/tap/himalaya-mcp` | 7 email skills, 19 MCP tools |
| **workflow** | `brew install data-wise/tap/workflow` | ADHD workflow automation |

All plugins will show "Claude Code is running - skipped auto-enable" if installed while Claude is running. Just run the enable command shown.

### Updating Multiple Plugins

**Automatic (recommended):**

```bash
brew upgrade data-wise/tap/craft data-wise/tap/rforge data-wise/tap/scholar
# Restart Claude Code - all plugins auto-sync!
```

**Manual sync (only if automatic fails):**

```bash
claude plugin update craft@local-plugins
claude plugin update rforge@local-plugins
claude plugin update scholar@local-plugins
```

---

## Desktop Apps via Homebrew Cask

Some Data-Wise projects distribute as **Homebrew Casks** (pre-built desktop apps) rather than formulas:

```bash
# Install a desktop app via cask
brew install --cask data-wise/tap/scribe
```

Cask installs go to `/Applications/` instead of `/opt/homebrew/bin/`. Updates work the same:

```bash
brew upgrade --cask data-wise/tap/scribe
```

For details on building and releasing desktop apps, see the [Desktop Release Guide](desktop-release.md).

---

## Alternative: GitHub Marketplace (Recommended for New Users)

The **recommended** installation method for new users and cross-platform setups is the Claude Code marketplace:

```bash
claude plugin marketplace add Data-Wise/claude-plugins
claude plugin install craft@data-wise
```

**Advantages over Homebrew:**

- Works on **all platforms** (macOS, Linux, Windows)
- No Homebrew dependency
- Updates managed through Claude Code's plugin system
- Simpler setup — one command

**When to use Homebrew instead:**

- You already use Homebrew for package management
- You want `brew upgrade` to handle updates
- You prefer Homebrew's dependency management

---

## See Also

- **Quick Start:** [Getting Started](getting-started.md)
- **Configuration:** [Configuration](../reference/configuration.md)
- **Commands:** [Commands Overview](../commands/overview.md)
