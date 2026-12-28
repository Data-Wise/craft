"""Pytest configuration and shared fixtures for the Craft plugin test suite.

Adds project root AND tests/ directory to sys.path so test files can:
  - Import project modules: ``from utils.complexity_scorer import ...``
  - Import test helpers:    ``from helpers import CheckResult, read_file``
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

# Add project root to sys.path (existing behavior)
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _project_root)

# Add tests/ directory so ``from helpers import ...`` works in all test files
_tests_dir = os.path.dirname(os.path.abspath(__file__))
if _tests_dir not in sys.path:
    sys.path.insert(0, _tests_dir)


# ---------------------------------------------------------------------------
# Path fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def craft_root() -> Path:
    """Path to the craft plugin root directory."""
    return Path(_project_root)


@pytest.fixture
def commands_dir(craft_root: Path) -> Path:
    """Path to the commands/ directory."""
    return craft_root / "commands"


@pytest.fixture
def scripts_dir(craft_root: Path) -> Path:
    """Path to the scripts/ directory."""
    return craft_root / "scripts"


# ---------------------------------------------------------------------------
# Shared runs of slow read-only scripts on the real tree (several seconds each)
#
# Each runs once per session and returns the raw CompletedProcess, so every test
# keeps its own assertions. Never add a flag here that changes files.
# ---------------------------------------------------------------------------

def _run_repo_script(name: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", os.path.join(_project_root, "scripts", name), *args],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=_project_root,
    )


@pytest.fixture(scope="session")
def command_audit_run() -> subprocess.CompletedProcess:
    """command-audit.sh with no arguments."""
    return _run_repo_script("command-audit.sh")


@pytest.fixture(scope="session")
def command_audit_json_run() -> subprocess.CompletedProcess:
    """command-audit.sh --format json."""
    return _run_repo_script("command-audit.sh", "--format", "json")


@pytest.fixture(scope="session")
def docs_staleness_run() -> subprocess.CompletedProcess:
    """docs-staleness-check.sh with no arguments (dry run)."""
    return _run_repo_script("docs-staleness-check.sh")


@pytest.fixture(scope="session")
def docs_staleness_json_run() -> subprocess.CompletedProcess:
    """docs-staleness-check.sh --json."""
    return _run_repo_script("docs-staleness-check.sh", "--json")


# ---------------------------------------------------------------------------
# Temp directory fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    """Provide a clean temporary directory (pytest-managed, auto-cleaned)."""
    return tmp_path


@pytest.fixture
def temp_plugin_dir(tmp_path: Path) -> Path:
    """Temporary directory pre-populated with minimal plugin structure.

    Creates:
      - .claude-plugin/plugin.json (minimal valid manifest)
      - commands/ (empty)
      - CLAUDE.md (minimal)
    """
    plugin_dir = tmp_path / "test-plugin"
    plugin_dir.mkdir()
    (plugin_dir / ".claude-plugin").mkdir()
    (plugin_dir / ".claude-plugin" / "plugin.json").write_text(
        '{"name": "test-plugin", "description": "Test plugin", "version": "1.0.0"}'
    )
    (plugin_dir / "commands").mkdir()
    (plugin_dir / "CLAUDE.md").write_text("# Test Plugin\n")
    return plugin_dir


@pytest.fixture
def temp_git_repo(tmp_path: Path) -> Path:
    """Temporary git repository with initial commit on ``main`` branch.

    Ready for branch creation, commits, and hook testing.
    """
    repo_dir = tmp_path / "test-repo"
    repo_dir.mkdir()
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    subprocess.run(
        ["git", "init", "-b", "main", str(repo_dir)],
        capture_output=True, check=True,
    )
    (repo_dir / "README.md").write_text("# Test repo\n")
    subprocess.run(
        ["git", "-C", str(repo_dir), "add", "."],
        capture_output=True, check=True,
    )
    subprocess.run(
        ["git", "-C", str(repo_dir), "commit", "-m", "Initial commit"],
        capture_output=True, check=True, env=env,
    )
    return repo_dir


# ---------------------------------------------------------------------------
# Project-type fixtures for test_generator tests
# ---------------------------------------------------------------------------

@pytest.fixture
def temp_zsh_plugin(tmp_path: Path) -> Path:
    """Temporary ZSH plugin with functions, aliases, and completions."""
    d = tmp_path / "my-zsh-plugin"
    d.mkdir()
    (d / "my-zsh-plugin.plugin.zsh").write_text(
        "#!/usr/bin/env zsh\n"
        "my_func() {\n  echo hello\n}\n"
        "another_func() {\n  echo world\n}\n"
        "alias mf=my_func\n"
        "alias af=another_func\n"
        "compdef _my_comp my_func\n"
    )
    return d


@pytest.fixture
def temp_cli_project(tmp_path: Path) -> Path:
    """Temporary CLI project with pyproject.toml entry points."""
    d = tmp_path / "my-cli"
    d.mkdir()
    (d / "pyproject.toml").write_text(
        '[project]\nname = "my-cli"\nversion = "0.1.0"\n\n'
        '[project.scripts]\nmy-cli = "my_cli.main:app"\n'
        'my-cli-helper = "my_cli.helper:run"\n'
    )
    (d / "my_cli").mkdir()
    (d / "my_cli" / "__init__.py").write_text("")
    return d


@pytest.fixture
def temp_mcp_project(tmp_path: Path) -> Path:
    """Temporary MCP server project with tool registrations."""
    d = tmp_path / "my-mcp-server"
    d.mkdir()
    (d / "mcp-server").mkdir()
    (d / "mcp-server" / "server.py").write_text(
        'from mcp import Server\n'
        'server = Server()\n\n'
        '@server.tool("fetch_data")\n'
        'async def fetch_data(): pass\n\n'
        '@server.tool("run_query")\n'
        'async def run_query(): pass\n'
    )
    (d / "package.json").write_text(
        '{"name": "my-mcp-server", "version": "1.0.0"}'
    )
    return d
