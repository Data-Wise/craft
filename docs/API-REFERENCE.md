# Demo Dependency Scripts: API

Reference for the scripts, functions, and data formats that check, install, and repair demo recording tools.

The scripts read tool requirements from the `dependencies` block in the frontmatter of a
demo command file. Set `CRAFT_DEMO_SPEC` to a trusted file that has that block (for example,
`tests/fixtures/dependency-spec.md`) before you run them. See
[Dependency Management](DEPENDENCY-MANAGEMENT.md).

---

## Table of Contents

- [Core Scripts](#core-scripts)
  - [dependency-manager.sh](#dependency-managersh)
  - [tool-detector.sh](#tool-detectorsh)
  - [session-cache.sh](#session-cachesh)
- [Installation Scripts](#installation-scripts)
  - [dependency-installer.sh](#dependency-installersh)
  - [consent-prompt.sh](#consent-promptsh)
- [Conversion Scripts](#conversion-scripts)
  - [convert-cast.sh](#convert-castsh)
  - [batch-convert.sh](#batch-convertsh)
- [Advanced Features](#advanced-features)
  - [health-check.sh](#health-checksh)
  - [version-check.sh](#version-checksh)
  - [repair-tools.sh](#repair-toolssh)
- [Data Formats](#data-formats)
- [Exit Codes](#exit-codes)

---

## Core Scripts

### dependency-manager.sh

**Purpose**: Main orchestrator for dependency checking and management

**Usage**:

```bash
# Source for function access
source scripts/dependency-manager.sh

# Direct execution
./scripts/dependency-manager.sh <command> [method]
```

**Commands**:

#### `parse_frontmatter`

Extracts dependency metadata from YAML frontmatter.

**Signature**:

```bash
parse_frontmatter() -> JSON
```

**Returns**:

```json
{
  "asciinema": {
    "required": true,
    "purpose": "Record real terminal sessions",
    "install": {...},
    "version": {...},
    "health": {...}
  }
}
```

**Example**:

```bash
source scripts/dependency-manager.sh
metadata=$(parse_frontmatter)
echo "$metadata" | jq '.asciinema.required'
# Output: true
```

---

#### `check_dependencies`

Checks installation status, health, and versions for a method.

**Signature**:

```bash
check_dependencies <method> -> JSON
```

**Parameters**:

- `method` (string): Method name (`asciinema`, `vhs`, or `all`)

**Returns**:

```json
[
  {
    "name": "asciinema",
    "installed": true,
    "version": "2.3.0",
    "version_ok": true,
    "health": "ok",
    "required": true,
    "install_cmd": "brew install asciinema"
  }
]
```

**Example**:

```bash
./scripts/dependency-manager.sh check_dependencies asciinema
```

---

#### `display_status_table`

Displays dependencies as formatted table.

**Signature**:

```bash
display_status_table <method> <status_json>
```

**Parameters**:

- `method` (string): Method name
- `status_json` (string): JSON from `check_dependencies`

**Output**:

A boxed table titled `DEPENDENCY STATUS: asciinema method`, then a summary line. The columns are:

- **Tool**: Tool name
- **Status**: `✅ OK`, `❌ MISSING` (required), or `⚠️ OPTIONAL` (not installed, not required)
- **Version**: Detected version
- **Health**: `✅ OK` or `❌ FAIL` for installed tools
- **Install**: Install command

---

#### `display_status_json`

Outputs dependency status as JSON for CI/CD.

**Signature**:

```bash
display_status_json <method> <status_json> -> JSON
```

**Parameters**:

- `method` (string): Method name
- `status_json` (string): JSON from `check_dependencies` (computed for you when you run the script directly)

**Returns**:

```json
{
  "status": "ok",
  "method": "asciinema",
  "tools": [...]
}
```

**Status Values**:

- `ok`: All required tools installed and healthy
- `issues`: Missing or broken required tools

**Example**:

```bash
./scripts/dependency-manager.sh display_status_json asciinema > status.json
```

---

### tool-detector.sh

**Purpose**: Detect installed tools, their versions, and their paths

**Usage**:

```bash
source scripts/tool-detector.sh
```

**Functions**:

#### `detect_tool`

Detects if a tool is on `PATH` and returns its version, health, and path.

**Signature**:

```bash
detect_tool <tool_name> <tool_spec> -> JSON
```

**Parameters**:

- `tool_name` (string): Name of the tool
- `tool_spec` (JSON): Tool entry from the frontmatter, with version and health checks (`{}` for none)

**Returns**:

```json
{"installed": true, "version": "2.3.0", "version_ok": true, "health": "ok", "path": "/usr/local/bin/asciinema"}
```

If the tool is not found, `installed` is `false` and `path` is `null`.

**Example**:

```bash
source scripts/tool-detector.sh
path=$(detect_tool "asciinema" '{}' | jq -r '.path // empty')
if [ -n "$path" ]; then
    echo "Found at: $path"
fi
```

---

### session-cache.sh

**Purpose**: Performance caching for dependency checks

**Usage**:

```bash
source scripts/session-cache.sh
```

**Configuration**:

- Cache TTL: 60 seconds
- Cache location: `/tmp/craft-deps-$SESSION_ID/`

**Functions**:

#### `init_cache`

Initializes cache for current session.

**Signature**:

```bash
init_cache()
```

**Example**:

```bash
source scripts/session-cache.sh
init_cache
```

---

#### `get_cached_status`

Retrieves the cached status of one tool if it is still valid.

**Signature**:

```bash
get_cached_status <tool_name> -> JSON | empty
```

**Parameters**:

- `tool_name` (string): Tool name, such as `asciinema`

**Returns**:

- Cached JSON if valid and not expired
- Empty string if cache miss or expired

**Example**:

```bash
source scripts/session-cache.sh
cached=$(get_cached_status "asciinema")
if [ -n "$cached" ]; then
    echo "Cache hit!"
fi
```

---

#### `store_cache`

Stores the status of one tool in the cache.

**Signature**:

```bash
store_cache <tool_name> <status_json>
```

**Parameters**:

- `tool_name` (string): Tool name
- `status_json` (string): Status to cache

**Example**:

```bash
source scripts/session-cache.sh
store_cache "asciinema" "$status_json"
```

---

## Installation Scripts

### dependency-installer.sh

**Purpose**: Multi-strategy installation framework

**Usage**:

```bash
source scripts/dependency-installer.sh
```

**Functions**:

#### `install_tool`

Attempts to install a tool using available strategies.

**Signature**:

```bash
install_tool <tool_name> <install_spec> -> exit_code
```

**Parameters**:

- `tool_name` (string): Name of tool to install
- `install_spec` (JSON): Installation specification from frontmatter

**Installation Strategies** (tried in order):

1. **`brew`**: Homebrew
2. **`cargo_git`**: Cargo from a Git repository
3. **`cargo`**: Cargo crate
4. **`binary`**: binary download

Only strategies listed under `install` in the tool's specification are tried.

**Exit Codes**:

- `0`: Installation successful
- `1`: Declined, or no strategy worked

**Example**:

```bash
source scripts/dependency-installer.sh
install_spec='{"purpose":"Record terminal sessions","install":{"brew":"asciinema"}}'
install_tool "asciinema" "$install_spec"
```

---

### consent-prompt.sh

**Purpose**: Interactive consent for installations

**Usage**:

```bash
source scripts/consent-prompt.sh
```

**Functions**:

#### `prompt_user_consent`

Prompts user for installation consent.

**Signature**:

```bash
prompt_user_consent <tool_name> <purpose> <strategies> -> exit_code
```

**Parameters**:

- `tool_name` (string): Name of tool
- `purpose` (string): Why the tool is needed
- `strategies` (string): Strategies to try, in order

**Returns**:

- `0`: User consented (yes)
- `1`: User declined (no), or skip-all is active
- `2`: User chose to skip all missing tools

**Example**:

```bash
source scripts/consent-prompt.sh
if prompt_user_consent "agg" "Convert .cast to GIF" "cargo_git binary"; then
    echo "Installing agg..."
fi
```

---

## Conversion Scripts

### convert-cast.sh

**Purpose**: Convert single .cast file to .gif

**Usage**:

```bash
./scripts/convert-cast.sh <input.cast> [output.gif] [--force]
```

**Parameters**:

- `input.cast` (required): Path to .cast file
- `output.gif` (optional): Output path (default: same name as input)
- `--force` (optional): Overwrite an existing output file

**Process**:

1. Validate .cast file exists and is readable
2. Convert using `agg` with optimized settings
3. Optimize with `gifsicle -O3 --colors 256`
4. Report file size and conversion time

**agg Settings**:

```bash
agg --font-size 16 \
    --line-height 1.4 \
    --theme monokai \
    input.cast output.gif
```

**Example**:

```bash
# Basic usage
./scripts/convert-cast.sh demo.cast

# Custom output
./scripts/convert-cast.sh demo.cast docs/demo.gif

# Check exit code
if ./scripts/convert-cast.sh demo.cast; then
    echo "Conversion successful"
fi
```

**Exit Codes**:

- `0`: Conversion successful
- `1`: File not found or conversion failed
- `2`: Output file exists (use `--force` to overwrite)

---

### batch-convert.sh

**Purpose**: Bulk conversion of .cast files

**Usage**:

```bash
./scripts/batch-convert.sh [options]
```

**Options**:

- `--search-path <path>`: Directory to search (default: `docs/`)
- `--dry-run`: Preview without converting
- `--force`: Overwrite existing GIFs
- `--verbose`, `-v`: Detailed output
- `--help`, `-h`: Show usage

**Process**:

1. Find all .cast files in search path(s)
2. Filter out files with existing .gif (unless `--force`)
3. Convert each file with progress tracking
4. Display summary statistics

**Output**:

Progress for each file, then a `CONVERSION SUMMARY` with the files processed, failed, and skipped, the total size before and after, the compression ratio, and the total and average time.

**Example**:

```bash
# Dry run
./scripts/batch-convert.sh --dry-run

# Convert all in docs/
./scripts/batch-convert.sh

# Convert specific directory
./scripts/batch-convert.sh --search-path examples/

# Force overwrite
./scripts/batch-convert.sh --force
```

**Exit Codes**:

- `0`: All conversions successful
- `1`: Some conversions failed
- `2`: All conversions failed
- `3`: `convert-cast.sh` not found

---

## Advanced Features

### health-check.sh

**Purpose**: Validate tool health and functionality

**Usage**:

```bash
source scripts/health-check.sh
```

**Functions**:

#### `run_health_check`

Executes health check command and validates exit code.

**Signature**:

```bash
run_health_check <tool_name> <check_cmd> <expected_exit> -> JSON
```

**Parameters**:

- `tool_name` (string): Name of tool
- `check_cmd` (string): Command to execute
- `expected_exit` (integer): Expected exit code (usually 0)

**Returns**:

```json
{
  "status": "ok",
  "message": "Health check passed",
  "exit_code": 0
}
```

**Health States**:

- `ok`: Tool responds correctly
- `broken`: Command did not return the expected exit code (also the result when the tool is not installed)

**Example**:

```bash
source scripts/health-check.sh
result=$(run_health_check "asciinema" "asciinema --help" 0)
echo "$result" | jq '.status'
```

---

#### `validate_all_health`

Validates health for all tools in a method.

**Signature**:

```bash
validate_all_health <method> -> JSON
```

**Parameters**:

- `method` (string): `asciinema`, `vhs`, or `all`

**Returns**:

```json
{
  "asciinema": {"status": "ok"},
  "agg": {"status": "ok"},
  "gifsicle": {"status": "ok"}
}
```

---

### version-check.sh

**Purpose**: Semantic version comparison and validation

**Usage**:

```bash
source scripts/version-check.sh
```

**Functions**:

#### `extract_version`

Extracts version number from tool output.

**Signature**:

```bash
extract_version <tool_name> <version_cmd> -> string
```

**Parameters**:

- `tool_name` (string): Name of tool
- `version_cmd` (string): Command to get version

**Returns**:

- Version string (e.g., `2.3.0`)
- `unknown` if it cannot be parsed

**Example**:

```bash
source scripts/version-check.sh
version=$(extract_version "asciinema" "asciinema --version")
echo "$version"  # Output: 2.3.0
```

---

#### `parse_version`

Parses version string into major.minor.patch components.

**Signature**:

```bash
parse_version <version_string> -> JSON
```

**Parameters**:

- `version_string` (string): Version like `1.2.3`

**Returns**:

- JSON object with `major`, `minor`, `patch`, and `prerelease`

**Example**:

```bash
source scripts/version-check.sh
parse_version "2.3.0" | jq '.major'  # Output: 2
```

---

#### `compare_versions`

Compares two semantic versions.

**Signature**:

```bash
compare_versions <version1> <version2> -> integer
```

**Parameters**:

- `version1` (string): First version
- `version2` (string): Second version

**Returns**:

- `-1`: version1 < version2
- `0`: version1 = version2
- `1`: version1 > version2

**Example**:

```bash
source scripts/version-check.sh
result=$(compare_versions "1.2.3" "1.2.5")
if [ "$result" = "-1" ]; then
    echo "Upgrade needed"
fi
```

---

#### `check_version_requirement`

Validates version meets minimum requirement.

**Signature**:

```bash
check_version_requirement <tool> <current> <min> -> JSON
```

**Parameters**:

- `tool` (string): Tool name
- `current` (string): Current version
- `min` (string): Minimum required version

**Returns**:

```json
{
  "status": "ok",
  "message": "Version meets requirement",
  "current": "2.3.0",
  "required": "2.0.0"
}
```

`status` is `ok`, `outdated`, or `unknown` (the current version could not be determined).

---

### repair-tools.sh

**Purpose**: Automated tool repair and reinstallation

**Usage**:

```bash
source scripts/repair-tools.sh
```

**Functions**:

#### `detect_repair_candidates`

Identifies tools that need repair.

**Signature**:

```bash
detect_repair_candidates <method> [json_mode] -> JSON lines
```

**Parameters**:

- `method` (string): Method name
- `json_mode` (optional): `1` prints only JSON; the default `0` can add a plain-text message

**Returns** (one JSON object per line):

```json
{"tool": "agg", "status": "not_installed", "reason": "Tool not found in PATH"}
{"tool": "gifsicle", "status": "broken", "reason": "Health check failed"}
```

**Status Values**:

- `not_installed`: Tool missing
- `broken`: Health check fails
- `outdated`: Version below minimum

---

#### `repair_tool`

Attempts to repair a single tool.

**Signature**:

```bash
repair_tool <tool_name> <method> -> exit_code
```

**Parameters**:

- `tool_name` (string): Tool to repair
- `method` (string): Method name

**Process**:

1. Look up the tool specification
2. Check whether the tool is installed
3. Reinstall using dependency-installer
4. Validate the result

**Exit Codes**:

- `0`: Repair successful
- `1`: Repair failed

---

## Data Formats

### Dependency Metadata (YAML)

```yaml
tool_name:
  required: boolean          # Is this tool required?
  purpose: string            # Human-readable description
  methods: [string]          # Applicable methods
  install:
    brew: string             # Homebrew formula
    cargo: string            # Cargo crate
    cargo_git: string        # Git repository for cargo install
    binary:
      url: string            # Binary download URL
      target: string         # Install location
  version:
    min: string              # Minimum version (semver)
    check_cmd: string        # Command to get version
  health:
    check_cmd: string        # Command for health check
    expect_exit: integer     # Expected exit code
```

### Tool Status (JSON)

```json
{
  "name": "string",           // Tool name
  "installed": boolean,       // Is installed?
  "version": "string|null",   // Current version
  "version_ok": boolean,      // Meets minimum?
  "health": "ok|broken|n/a",  // Health status
  "required": boolean,        // Is required?
  "install_cmd": "string"     // Installation command
}
```

### Dependency Check Response (JSON)

```json
{
  "status": "ok|issues",
  "method": "string",
  "tools": [
    // Tool Status objects with name, installed, version, and health only
  ]
}
```

---

## Exit Codes

Common exit codes (see each script for details):

| Code | Meaning | Usage |
|------|---------|-------|
| `0` | Success | All operations completed successfully |
| `1` | Dependency Issues | Missing required dependencies or health check failed |
| `2` | File Exists / All Failed | `convert-cast.sh`: output exists (use `--force`); `batch-convert.sh`: all conversions failed |
| `3` | Missing Script | `batch-convert.sh`: `convert-cast.sh` not found |
| `127` | Command Not Found | Tool not installed or not in PATH |

---

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `CRAFT_DEMO_SPEC` | Path to the demo command file with the tool requirements | `commands/docs/demo.md` (no longer in craft) |
| `DEBUG` | Set to `1` for debug output | `0` |

---

## Error Handling

Shell options differ by script: `dependency-manager.sh` uses `set -e`; `health-check.sh`, `repair-tools.sh`, and `batch-convert.sh` use `set -euo pipefail`. Sourcing a script applies its options to your shell.

`check_dependencies` and `run_health_check` return non-zero when they find a problem, so guard those calls (for example with `|| true`) if you want to read the JSON.

---

## Integration Examples

### CI/CD Integration

```bash
#!/bin/bash
# .github/workflows/validate-deps.sh

set -euo pipefail

export CRAFT_DEMO_SPEC=tests/fixtures/dependency-spec.md

# Check dependencies (exits 1 when there are issues, so keep going to read the JSON)
status_json=$(./scripts/dependency-manager.sh display_status_json asciinema || true)

# Parse status
status=$(echo "$status_json" | jq -r '.status')

if [ "$status" = "issues" ]; then
    echo "::error::Missing dependencies detected"
    echo "$status_json" | jq '.tools[] | select(.installed == false)'
    exit 1
fi

echo "::notice::All dependencies satisfied"
exit 0
```

### Custom Workflow Integration

```bash
#!/bin/bash
# my-workflow.sh

export CRAFT_DEMO_SPEC=tests/fixtures/dependency-spec.md
source scripts/repair-tools.sh

# Repair each candidate
for tool in $(detect_repair_candidates "asciinema" 1 | jq -r '.tool'); do
    echo "Repairing $tool..."
    repair_tool "$tool" "asciinema"
done

# Proceed with main workflow
echo "Repair finished"
```

---

**Last Updated**: 2026-01-17
**Version**: 1.26.0
**Status**: Production Ready
