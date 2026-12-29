# API Reference: Claude-MD Utilities

**Version:** v2.10.0-dev
**Module:** `utils/claude_md_*.py`
**Status:** Stable

---

## Table of Contents

1. [Project Detector](#project-detector)
2. [Auditor](#auditor)
3. [Fixer](#fixer)
4. [Template Populator](#template-populator)
5. [Section Editor](#section-editor)
6. [Updaters](#updaters)
7. [Optimizer and Sync](#optimizer-and-sync)

---

## Project Detector

**Module:** `utils/claude_md_detector.py`
**Purpose:** Detect project type and extract metadata
**Lines:** 484

### Class: CLAUDEMDDetector

#### Constructor

```python
CLAUDEMDDetector(path: Path = None)
```

**Parameters:**

- `path` (Path, optional): Project directory path. Defaults to current directory.

**Example:**

```python
from utils.claude_md_detector import CLAUDEMDDetector
from pathlib import Path

detector = CLAUDEMDDetector(Path.cwd())
```

#### Methods

##### detect()

```python
def detect(self) -> Optional[ProjectInfo]:
    """Detect project type and gather information.

    Returns:
        ProjectInfo if project type detected, None otherwise
    """
```

**Returns:** `ProjectInfo` dataclass or `None`

**Example:**

```python
detector = CLAUDEMDDetector()
info = detector.detect()

if info:
    print(f"Project: {info.name}")
    print(f"Type: {info.type}")
    print(f"Version: {info.version}")
    print(f"Commands: {len(info.commands)}")
```

**Performance:** < 0.003s for typical projects

##### get_version_from_source()

```python
def get_version_from_source(self, source: str) -> str:
    """Extract version from source file.

    Args:
        source: Source type (plugin.json, package.json, etc.)

    Returns:
        Version string, or "0.0.0" if not found
    """
```

**Supported Sources:**

- `plugin.json` - Craft plugins
- `package.json` - Node.js projects
- `pyproject.toml` - Python projects
- `DESCRIPTION` - R packages

**Example:**

```python
version = detector.get_version_from_source("plugin.json")
# Returns a version string such as "2.10.0"
```

---

### Data Classes

#### ProjectInfo

```python
@dataclass
class ProjectInfo:
    """Detected project information for CLAUDE.md generation."""
    type: str              # craft-plugin, teaching-site, r-package, etc.
    version: str           # Extracted from version source
    version_source: str    # plugin.json, package.json, etc.
    name: str              # Project name
    commands: List[str]    # Discovered commands (for plugins)
    skills: List[str]      # Discovered skills (for plugins)
    agents: List[str]      # Discovered agents (for plugins)
    test_count: int        # Number of tests
    structure: Dict[str, Any]  # Project-specific structure info
```

**Example:**

```python
ProjectInfo(
    type="craft-plugin",
    version="2.10.0-dev",
    version_source="plugin.json",
    name="craft",
    commands=["do.md", "check.md", "hub.md"],
    skills=["backend.md", "frontend.md"],
    agents=["orchestrator.md"],
    test_count=847,
    structure={
        "has_commands": True,
        "has_skills": True,
        "has_agents": True
    }
)
```

---

## Auditor

**Module:** `utils/claude_md_auditor.py`
**Purpose:** Validate CLAUDE.md files
**Lines:** 599

### Class: CLAUDEMDAuditor

#### Constructor

```python
CLAUDEMDAuditor(claude_md_path: Path)
```

**Parameters:**

- `claude_md_path` (Path): Path to CLAUDE.md file

**Example:**

```python
from utils.claude_md_auditor import CLAUDEMDAuditor
from pathlib import Path

auditor = CLAUDEMDAuditor(Path("CLAUDE.md"))
```

#### Methods

##### audit()

```python
def audit(self) -> List[Issue]:
    """Run all validation checks.

    Returns:
        List of issues found
    """
```

**Returns:** `List[Issue]` - All validation issues

**Example:**

```python
auditor = CLAUDEMDAuditor(Path("CLAUDE.md"))
issues = auditor.audit()

for issue in issues:
    print(f"{issue.severity.value}: {issue.message}")
    if issue.fixable:
        print(f"  Fix: {issue.fix_method}")
```

##### check_version_sync()

```python
def check_version_sync(self) -> List[Issue]:
    """Verify version matches source file."""
```

**Returns:** List of version-related issues

**Example:**

```python
version_issues = auditor.check_version_sync()
# Returns: [Issue(severity=WARNING, category="version_mismatch", ...)]
```

##### check_command_coverage()

```python
def check_command_coverage(self) -> List[Issue]:
    """Verify all commands are documented."""
```

**Returns:** List of command coverage issues

**Categories:**

- `missing_command` - Command exists but not documented (INFO)
- `stale_command` - Command documented but file deleted (ERROR)

##### check_broken_links()

```python
def check_broken_links(self) -> List[Issue]:
    """Find broken internal links."""
```

**Returns:** List of broken link issues

**Example:**

```python
link_issues = auditor.check_broken_links()
for issue in link_issues:
    print(f"Line {issue.line_number}: {issue.message}")
```

##### check_required_sections()

```python
def check_required_sections(self) -> List[Issue]:
    """Verify expected sections are present."""
```

**Required Sections by Project Type:**

| Project type | Sections |
|--------------|----------|
| `craft-plugin` | Quick Commands, Project Structure, Testing |
| `teaching-site` | Overview, Workflow |
| `r-package` | Quick Reference, Development, Testing |
| `mcp-server` | Tools, Resources |
| Generic and others | Quick Reference |

##### check_status_sync()

```python
def check_status_sync(self) -> List[Issue]:
```

Compares the progress figure in CLAUDE.md with the project's `.STATUS` file. **Returns:** a list of
`status_sync` issues.

##### generate_report()

```python
def generate_report(self, issues: List[Issue]) -> str:
```

Formats issues as a readable report.

---

### Data Classes

#### Issue

```python
@dataclass
class Issue:
    """Validation issue found in CLAUDE.md."""
    severity: Severity          # ERROR, WARNING, or INFO
    category: str               # Issue category
    message: str                # Description
    line_number: Optional[int] = None  # Line number (if applicable)
    fixable: bool = False       # Can be auto-fixed
    fix_method: Optional[str] = None  # Fix method name
```

**Example:**

```python
Issue(
    severity=Severity.ERROR,
    category="broken_link",
    message="Link points to non-existent file: docs/missing.md",
    line_number=45,
    fixable=True,
    fix_method="remove_link"
)
```

#### Severity Enum

```python
class Severity(Enum):
    """Issue severity levels."""
    ERROR = "error"      # 🔴 Critical - must fix
    WARNING = "warning"  # ⚠️ Should fix
    INFO = "info"        # 📝 Optional
```

---

## Fixer

**Module:** `utils/claude_md_fixer.py`
**Purpose:** Auto-fix CLAUDE.md issues
**Lines:** 442

### Class: CLAUDEMDFixer

#### Constructor

```python
CLAUDEMDFixer(claude_md_path: Path)
```

The fixer runs its own audit, so you do not pass issues to it.

#### Methods

##### fix_all()

```python
def fix_all(
    self,
    scope: str = "errors",
    dry_run: bool = False,
    interactive: bool = False
) -> List[FixResult]:
```

**Parameters:**

- `scope` (str): `"errors"`, `"warnings"` (errors and warnings), or `"all"`
- `dry_run` (bool): Preview without writing the file
- `interactive` (bool): Prompt before each fix

**Returns:** `List[FixResult]`, empty when nothing is fixable

**Example:**

```python
from pathlib import Path
from utils.claude_md_fixer import CLAUDEMDFixer

fixer = CLAUDEMDFixer(Path("CLAUDE.md"))

# Dry run - preview
results = fixer.fix_all(scope="all", dry_run=True)
print(fixer.generate_report(results))

# Apply fixes
results = fixer.fix_all(scope="all")
```

##### Individual fixes

Each method takes `(issue, dry_run=False)` and returns a `FixResult`. They change the content in
memory only; `fix_all()` writes the file.

| Method | Fixes |
|--------|-------|
| `fix_version_mismatch()` | Syncs the version with the source file |
| `fix_stale_command()` | Removes lines that mention the deleted command |
| `fix_broken_link()` | Comments out the line with the broken link |
| `fix_status_sync()` | Updates the progress figure from `.STATUS` |

##### generate_report()

```python
def generate_report(self, results: List[FixResult]) -> str:
```

#### FixResult

```python
@dataclass
class FixResult:
    success: bool
    issue: Issue
    description: str
    lines_changed: int = 0
```

---

## Template Populator

**Module:** `utils/claude_md_template_populator.py`
**Purpose:** Fill CLAUDE.md templates with project data
**Lines:** 486

### Class: TemplatePopulator

#### Constructor

```python
TemplatePopulator(project_path: Path, project_type: str)
```

**Parameters:**

- `project_path` (Path): Project directory
- `project_type` (str): `"craft-plugin"` (or `"plugin"`), `"teaching"`, or `"r-package"`. Any other
  value uses the generic variables.

The detector reports teaching sites as `teaching-site`; pass `"teaching"` here.

#### Methods

##### populate_all()

```python
def populate_all(self) -> Dict[str, Any]:
```

**Returns:** the template variables for the project type. For a plugin these include `plugin_name`,
`version`, `tagline`, `command_count`, `skill_count`, `agent_count`, and `test_count`.

### Module Functions

```python
populate_template(template_content: str, variables: Dict[str, Any]) -> str
get_unpopulated_variables(content: str) -> List[str]
```

- `populate_template()` fills the variables into the template text
- `get_unpopulated_variables()` lists the variables still left in the text

**Example:**

```python
from pathlib import Path
from utils.claude_md_template_populator import (
    TemplatePopulator, populate_template, get_unpopulated_variables
)

variables = TemplatePopulator(Path.cwd(), "craft-plugin").populate_all()
template = Path("templates/claude-md/plugin-template.md").read_text()
content = populate_template(template, variables)

print(get_unpopulated_variables(content))
```

---

## Section Editor

**Module:** `utils/claude_md_section_editor.py`
**Purpose:** Read and edit individual CLAUDE.md sections
**Lines:** 298

### Class: SectionParser

```python
SectionParser(claude_md_path: Path)
```

**Methods:**

- `parse_sections() -> List[Section]` - All sections in the file
- `get_section(name) -> Optional[Section]` - Exact name, ignoring case
- `find_section_fuzzy(name)` - Exact name first, then partial match

`Section` has the fields `name`, `start_line`, `end_line`, `content`, and `level`.

### Class: SectionEditor

```python
SectionEditor(claude_md_path: Path)
```

**Methods:**

- `preview_change(section_name, new_content) -> Tuple[str, str]` - Before and after text
- `replace_section(section_name, new_content) -> bool` - Replace a section
- `delete_section(section_name) -> bool` - Delete a section
- `backup() -> Path` - Save a copy as `.CLAUDE.md.bak`
- `restore_backup() -> bool` - Restore that copy

### Module Functions

- `format_section_list(sections)` - Format sections for display
- `get_section_diff(before, after)` - Diff two versions of a section
- `calculate_change_stats(before, after) -> dict` - Count the changes

---

## Updaters

### Simple Updater

**Module:** `utils/claude_md_updater_simple.py`
**Purpose:** Simple metric-based updates
**Lines:** 371

#### Class: SimpleCLAUDEMDUpdater

```python
SimpleCLAUDEMDUpdater(
    claude_md_path: Path,
    project_info: ProjectInfo
)
```

**Methods:**

- `detect_changes() -> List[MetricChange]` - Find metric changes
- `apply_changes(changes, dry_run=False) -> str` - Apply updates
- `generate_preview(changes)` - Show a preview
- `generate_summary(changes)` - Summarize the changes

The module function `update_claude_md(dry_run=False)` runs all steps.

### Full Updater

**Module:** `utils/claude_md_updater.py`
**Purpose:** Comprehensive updates
**Lines:** 534

#### Class: CLAUDEMDUpdater

```python
CLAUDEMDUpdater(
    claude_md_path: Path,
    project_info: ProjectInfo
)
```

**Methods:**

- `detect_changes() -> UpdatePlan` - Build a plan of changes
- `apply_changes(plan, dry_run=False) -> str` - Apply the plan
- `generate_preview(plan) -> str` - Show a preview
- `generate_summary(plan, applied=True) -> str` - Summarize the plan

**Module function:**

```python
update_claude_md(
    project_path=None, dry_run=False, interactive=False, section="all"
) -> Tuple[UpdatePlan, str]
```

---

## Optimizer and Sync

### Optimizer

**Module:** `utils/claude_md_optimizer.py`
**Purpose:** Keep CLAUDE.md within a line budget (default 150)
**Lines:** 1014

`CLAUDEMDOptimizer(claude_md_path, budget=None)` provides `analyze()`, `detect_bloat()`,
`optimize(dry_run=False)`, `get_section_breakdown()`, and `generate_report(result)`.

### Sync

**Module:** `utils/claude_md_sync.py`
**Purpose:** Run detect, update, audit, and fix as one pipeline
**Lines:** 1653

```python
sync_claude_md(
    path=None, fix=False, optimize=False, dry_run=False, section="all"
) -> Tuple[SyncResult, str]
```

The class behind it is `CLAUDEMDSync(claude_md_path, budget=None)`.

---

## Usage Examples

### Example 1: Full Workflow

```python
from pathlib import Path
from utils.claude_md_detector import CLAUDEMDDetector
from utils.claude_md_auditor import CLAUDEMDAuditor
from utils.claude_md_fixer import CLAUDEMDFixer

# 1. Detect project
info = CLAUDEMDDetector(Path.cwd()).detect()

if not info:
    print("Could not detect project type")
    raise SystemExit(1)

print(f"Detected: {info.type} project")
print(f"Version: {info.version}")

# 2. Audit CLAUDE.md
auditor = CLAUDEMDAuditor(Path("CLAUDE.md"))
issues = auditor.audit()
print(f"Found {len(issues)} issues")

# 3. Fix issues
fixer = CLAUDEMDFixer(Path("CLAUDE.md"))
results = fixer.fix_all(scope="all")
print(f"Fixed {sum(r.success for r in results)} issues")
```

### Example 2: Edit One Section

```python
from pathlib import Path
from utils.claude_md_section_editor import SectionEditor, SectionParser

path = Path("CLAUDE.md")
for section in SectionParser(path).parse_sections():
    print(section.name)

editor = SectionEditor(path)
new_content = "## Quick Commands\n\nNew text here.\n"
before, after = editor.preview_change("Quick Commands", new_content)

editor.backup()
editor.replace_section("Quick Commands", new_content)
```

---

## Error Handling

The modules define no exception classes of their own.

- `detect()` returns `None` when it finds no project type
- The auditor treats a missing CLAUDE.md as empty; the section editor raises `FileNotFoundError`
- `resolve_claude_md_path()` in `utils/claude_md_common.py` raises `FileNotFoundError` when it finds
  no CLAUDE.md
- Fix failures come back as `FixResult` objects with `success=False`

---

## Performance Considerations

### Optimization Tips

1. **Cache project detection:**

   ```python
   detector = CLAUDEMDDetector()
   info = detector.detect()
   # Reuse 'info' for multiple operations
   ```

2. **Use dry-run for preview:**

   ```python
   # Preview without writing the file
   results = fixer.fix_all(dry_run=True)
   ```

---

## References

- Skill Reference: `skills/docs/claude-md/` (init/sync/edit folded into this skill in the v4 consolidation)
- [Tutorial Guide](tutorials/claude-md-workflows.md)
- [Quick Reference](reference/REFCARD-CLAUDE-MD.md)

---

**API Version:** 1.0
**Last Updated:** 2026-01-30
**Maintained By:** Craft Development Team
