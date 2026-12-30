#!/usr/bin/env python3
"""Checks for snippets in command files that Claude copies as written."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build_pytest_command(**overrides):
    """Run the "pytest Command Construction" snippet from commands/test.md."""
    text = (ROOT / "commands" / "test.md").read_text(encoding="utf-8")
    section = text.split("### pytest Command Construction", 1)[1]
    snippet = re.search(r"```python\n(.*?)```", section, re.S).group(1)
    names = {"mode": "default", "category": None, "filter": None, "coverage": False, "path": None}
    names.update(overrides)
    exec(snippet, names)
    return names["cmd"]


def test_path_replaces_only_the_default_path():
    cmd = build_pytest_command(path="tests/test_hub.py", filter="hub", coverage=True)
    assert "tests/" not in cmd
    assert cmd.count("tests/test_hub.py") == 1
    assert cmd[cmd.index("-k") + 1] == "hub"
    assert "--cov-report=term" in cmd


def test_default_path_is_kept_without_a_path():
    assert "tests/" in build_pytest_command()


def test_docs_update_code_blocks_are_closed_with_a_bare_fence():
    text = (ROOT / "commands" / "docs" / "update.md").read_text(encoding="utf-8")
    bad, is_open = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("```"):
            continue
        if is_open and line.strip() != "```":
            bad.append(number)
        else:
            is_open = not is_open
    assert not bad, f"fences with a language inside an open code block: {bad}"
    assert not is_open, "last code block is never closed"
