"""Claude Code fills in the exact text ${CLAUDE_PLUGIN_ROOT} in commands, skills and agents.

A shell-style default (`${CLAUDE_PLUGIN_ROOT:-.}`) is left as it is, and the variable is not
set in the Bash tool, so such a path points into the user's own repo. See ADR-005.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FILES = sorted(p for d in ("commands", "skills", "agents") for p in (ROOT / d).rglob("*.md"))


def test_no_shell_default_on_the_plugin_root():
    assert FILES
    bad = [str(p.relative_to(ROOT)) for p in FILES if "${CLAUDE_PLUGIN_ROOT:" in p.read_text(encoding="utf-8")]
    assert bad == []


@pytest.mark.parametrize("name", [
    "refine", "finish", "grill", "brainstorm", "code/skill-standards", "code/command-audit"])
def test_shim_points_at_an_existing_file(name):
    text = (ROOT / "commands" / f"{name}.md").read_text(encoding="utf-8")
    targets = re.findall(r"`\$\{CLAUDE_PLUGIN_ROOT\}/(skills/[^`]+\.md)`", text)
    assert targets and all((ROOT / t).is_file() for t in targets), targets
