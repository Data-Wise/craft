"""Homebrew commands must name craft in full.

Homebrew has a cask called "craft" (a document editor) and picks it over our
formula, so "brew install craft" installs the wrong app.
"""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

SHORT_NAME = re.compile(
    r"brew\s+(?:upgrade|install|reinstall|uninstall|info|test|audit)\b[^`\n#|;&]*(?<![\w/-])craft(?![\w/-])"
)
WARNS_ABOUT_IT = re.compile(r"`brew install craft` installs a different app")

# Records of the past keep the commands they were written with.
HISTORY = (
    "docs/archive/", "docs/specs/", "docs/brainstorm/", "docs/CHANGELOG.md",
    "docs/VERSION-HISTORY.md", "CHANGELOG.md", ".STATUS", "tests/",
)


def short_names(text):
    return [
        (number, line.strip())
        for number, line in enumerate(text.splitlines(), 1)
        if SHORT_NAME.search(line) and not WARNS_ABOUT_IT.search(line)
    ]


def test_no_current_file_uses_the_short_name():
    tracked = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split("\0")
    found = []
    for name in filter(None, tracked):
        path = ROOT / name
        if name.startswith(HISTORY) or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        found += [f"{name}:{number}: {line}" for number, line in short_names(text)]
    assert not found, "Use data-wise/tap/craft:\n" + "\n".join(found)


@pytest.mark.parametrize("line", [
    "brew install craft",
    "brew tap data-wise/tap && brew install craft  # Homebrew (macOS)",
    "Just `brew upgrade craft` and restart",
    "brew install --quiet craft",
])
def test_short_name_is_found(line):
    assert short_names(line)


@pytest.mark.parametrize("line", [
    "brew install data-wise/tap/craft",
    "brew upgrade --formula data-wise/tap/craft",
    "brew install jq  # craft needs it",
    "brew install craft-mcp",
])
def test_other_names_are_not_found(line):
    assert not short_names(line)
