"""Claude Code fills in the exact text ${CLAUDE_PLUGIN_ROOT} in commands, skills and agents.

A shell-style default (`${CLAUDE_PLUGIN_ROOT:-.}`) is left as it is, and the variable is not
set in the Bash tool, so such a path points into the user's own repo. See ADR-005.
"""
import json
import os
import re
import shutil
import subprocess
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


def test_git_skill_finds_its_scripts_from_any_folder(tmp_path):
    """The user's repo has no lib/ or scripts/ of craft: every such path must start at the plugin."""
    text = (ROOT / "skills/dev/git/SKILL.md").read_text(encoding="utf-8")
    assert re.findall(r"\b(?:bash|sh|source|python3) (?:lib|scripts|tests)/\S+", text) == []

    block = next(b for b in re.findall(r"```bash\n(.*?)```", text, flags=re.S) if 'guards-lock.sh" acquire' in b)
    block = block.replace("<transform>", '.guards["x"].enabled = false')
    if not shutil.which("jq"):
        pytest.skip("jq not installed")
    plugin, repo, home = tmp_path / "Application Support" / "craft", tmp_path / "repo", tmp_path / "home"
    plugin.parent.mkdir()
    plugin.symlink_to(ROOT)
    repo.mkdir()
    (home / ".claude").mkdir(parents=True)
    registry = home / ".claude" / "guards.json"
    registry.write_text('{"guards": {"x": {"enabled": true}}}')
    r = subprocess.run(["bash", "-c", block.replace("${CLAUDE_PLUGIN_ROOT}", str(plugin))], cwd=repo,
                       env={"PATH": os.environ["PATH"], "HOME": str(home)}, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert json.loads(registry.read_text())["guards"]["x"]["enabled"] is False
    assert not (home / ".claude" / "guards.json.lock").exists(), "the lock must be released"
