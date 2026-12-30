"""Regression tests for the version, lint and CI-monitor scripts.

Every script runs on a copy in a temp folder with HOME pointed there, so
nothing here can write to the repo, the home folder or the network.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BUMP_INPUTS = (
    ".claude-plugin", "agents", "commands", "docs", "skills",
    "CLAUDE.md", "README.md", "mkdocs.yml", "package.json",
    "package-lock.json", ".STATUS",
)


def _run(root, script, *args, **env):
    full_env = {**os.environ, "HOME": str(root), **env}
    return subprocess.run(
        ["bash", str(root / "scripts" / script), *args],
        cwd=root, env=full_env, capture_output=True, text=True, timeout=60,
    )


def _copy_scripts(root, *names):
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    for name in names:
        shutil.copy(REPO / "scripts" / name, root / "scripts" / name)


def _executable(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)


# --- bump-version.sh -------------------------------------------------------

@pytest.fixture
def bump(tmp_path):
    root = tmp_path / "repo"
    _copy_scripts(root, "bump-version.sh", "bump-version-helper.py", "formatting.sh")
    for name in BUMP_INPUTS:
        src = REPO / name
        if src.is_dir():
            shutil.copytree(src, root / name)
        elif src.exists():
            shutil.copy(src, root / name)
    return root


def test_bump_reaches_every_mkdocs_and_lock_version(bump):
    mkdocs = bump / "mkdocs.yml"
    lock = bump / "package-lock.json"
    old_lock = json.loads(lock.read_text())
    other_lines = [l for l in mkdocs.read_text().splitlines()
                   if not l.startswith("site_description:")]

    result = _run(bump, "bump-version.sh", "99.8.7")
    assert result.returncode == 0, result.stderr

    lines = mkdocs.read_text().splitlines()
    description = next(l for l in lines if l.startswith("site_description:"))
    assert re.findall(r"v\d+\.\d+\.\d+", description) == ["v99.8.7"]
    assert [l for l in lines if not l.startswith("site_description:")] == other_lines

    new_lock = json.loads(lock.read_text())
    assert new_lock["version"] == "99.8.7"
    assert new_lock["packages"][""]["version"] == "99.8.7"
    old_lock["version"] = old_lock["packages"][""]["version"] = "99.8.7"
    assert new_lock == old_lock, "only the two project versions may change"

    verify = _run(bump, "bump-version.sh", "--verify")
    assert verify.returncode == 0, verify.stdout


@pytest.mark.parametrize("args", [("99.8.7", "--dry-run"), ("--counts-only",)])
def test_lock_file_untouched_without_a_version_bump(bump, args):
    before = (bump / "package-lock.json").read_bytes()
    assert _run(bump, "bump-version.sh", *args).returncode == 0
    assert (bump / "package-lock.json").read_bytes() == before


@pytest.mark.parametrize("entry", ["top", "root-package"])
def test_verify_catches_stale_lock_file(bump, entry):
    lock = bump / "package-lock.json"
    data = json.loads(lock.read_text())
    (data if entry == "top" else data["packages"][""])["version"] = "0.0.1"
    lock.write_text(json.dumps(data, indent=2) + "\n")
    result = _run(bump, "bump-version.sh", "--verify")
    assert result.returncode == 1
    assert "package-lock.json" in result.stdout


@pytest.mark.parametrize("name", ["package.json", "package-lock.json", ".claude-plugin/marketplace.json"])
def test_verify_reports_an_unreadable_json_file(bump, name):
    (bump / name).write_text("{ not json")
    result = _run(bump, "bump-version.sh", "--verify")
    assert result.returncode == 1
    assert re.search(rf"{re.escape(name)} version\S*: unreadable", result.stdout), result.stdout
    assert "DRIFT DETECTED" in result.stdout, "the check must run to its end"


def test_verify_stops_when_plugin_json_is_unreadable(bump):
    """It holds the expected version, so every other result would be a false mismatch."""
    (bump / ".claude-plugin/plugin.json").write_text("{ not json")
    result = _run(bump, "bump-version.sh", "--verify")
    assert result.returncode == 1
    assert ".claude-plugin/plugin.json: unreadable" in result.stdout, result.stdout
    assert "expected unknown" not in result.stdout and "Traceback" not in result.stderr


def test_counts_follow_the_current_layout(bump):
    """test.md is a root command; the check skill lives in preflight-check."""
    assert _run(bump, "bump-version.sh", "--counts-only").returncode == 0
    for hub in ("commands/hub.md", "docs/commands/hub.md"):
        text = (bump / hub).read_text()
        assert "TEST (1)" in text
        assert "TEST COMMANDS (1)" in text
    assert "### Check (1)" in (bump / "docs/skills-agents.md").read_text()


def test_managed_file_count_matches_the_handlers(bump):
    listed = _run(bump, "bump-version.sh", "99.8.7", "--dry-run").stdout.count("would update")
    source = (bump / "scripts/bump-version.sh").read_text()
    assert int(re.search(r"^FILE_COUNT=(\d+)", source, re.M).group(1)) == listed


# --- post-release-sweep.sh -------------------------------------------------

@pytest.fixture
def sweep(tmp_path):
    _copy_scripts(tmp_path, "post-release-sweep.sh", "bump-version.sh",
                  "bump-version-helper.py", "formatting.sh")
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin/plugin.json").write_text(
        '{"name": "t", "version": "4.9.0", "description": ""}')
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n\n## [4.9.0] - 2026-12-29\n\n"
        "## [4.8.2] - 2026-10-31\n\n## [4.8.0] - 2026-10-04\n")
    return tmp_path


@pytest.mark.parametrize("args, changelog, expected", [
    ((), None, "4.8.2"),
    (("--version", "4.8.2"), None, "4.8.0"),
    (("--version", "4.8.0"), None, "4.7.0"),       # nothing older listed: arithmetic
    ((), "# Changelog\n", "4.8.0"),
    (("--version", "5.0.0"), None, "4.9.0"),       # not in the changelog yet
    (("--version", "5.0.0"), "# Changelog\n", ""),
    (("--version", "5.0.0"), "## [5.0.0] - x\n## [4.9.1] - x\n", "4.9.1"),
])
def test_previous_version_comes_from_the_changelog(sweep, args, changelog, expected):
    if changelog is not None:
        (sweep / "CHANGELOG.md").write_text(changelog)
    out = json.loads(_run(sweep, "post-release-sweep.sh", "--json", *args).stdout)
    assert out["previous_version"] == expected


def test_sweep_finds_stale_ref_to_the_real_previous_release(sweep):
    doc = sweep / "docs/tutorials/testing-quickstart.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("Needs craft v4.8.2\n")
    out = json.loads(_run(sweep, "post-release-sweep.sh", "--json").stdout)
    assert [f["file"] for f in out["findings"] if f["tier"] == 2] == [
        "docs/tutorials/testing-quickstart.md"]


def test_sweep_file_lists_name_existing_docs():
    source = (REPO / "scripts/post-release-sweep.sh").read_text()
    listed = set(re.findall(r'^    "(docs/[^"]+)"$', source, re.M))
    assert listed
    assert [f for f in sorted(listed) if not (REPO / f).is_file()] == []


# --- version-sync.sh -------------------------------------------------------

@pytest.mark.parametrize("status, code", [
    ("version: 1.2.3\nv0.9.0 SHIPPED\n", 0),
    ("version: 1.2.2\nv1.2.3 SHIPPED\n", 1),
    ("v0.9.0 SHIPPED\n", 0),                       # no version field: skipped
])
def test_version_sync_checks_status_version_field(tmp_path, status, code):
    _copy_scripts(tmp_path, "version-sync.sh")
    (tmp_path / "package.json").write_text('{"version": "1.2.3"}')
    (tmp_path / ".STATUS").write_text(status)
    result = _run(tmp_path, "version-sync.sh")
    assert result.returncode == code, result.stdout


# --- docs-lint.sh ----------------------------------------------------------

@pytest.fixture
def lint(tmp_path):
    _copy_scripts(tmp_path, "docs-lint.sh")
    _executable(tmp_path / "node_modules/.bin/markdownlint-cli2",
                '#!/bin/bash\nprintf "%s\\n" "$@" > "$HOME/lint-args"\n')
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/a.md").write_text(":rocket: { .lg }\n")
    return tmp_path


@pytest.mark.parametrize("args, target, fixes", [
    (("--fix",), ".", True),
    (("--fix", "docs"), "docs", True),
    (("docs", "--fix"), "docs", True),
    (("--fix", "--dry"), ".", False),
    (("docs", "--dry", "--fix"), "docs", False),
    (("--fix", "--dry-run", "docs"), "docs", False),
    (("-n", "--fix"), ".", False),
    ((), ".", False),
])
def test_docs_lint_target_and_dry_run(lint, args, target, fixes):
    result = _run(lint, "docs-lint.sh", *args)
    passed = (lint / "lint-args").read_text().split()
    assert passed[0] == target
    assert ("--fix" in passed) is fixes
    assert "CRAFT-001" in result.stderr
    expected = ":rocket:{ .lg }\n" if fixes else ":rocket: { .lg }\n"
    assert (lint / "docs/a.md").read_text() == expected


@pytest.mark.parametrize("flag", ["--dryrun", "--help", "-x"])
def test_docs_lint_refuses_an_unknown_flag(lint, flag):
    """An ignored flag next to --fix would edit files that the user only wanted to preview."""
    result = _run(lint, "docs-lint.sh", "--fix", flag)
    assert result.returncode == 2
    assert flag in result.stderr
    assert (lint / "docs/a.md").read_text() == ":rocket: { .lg }\n"
    assert not (lint / "lint-args").exists()


# --- ci-monitor.sh ---------------------------------------------------------

@pytest.mark.parametrize("config, args, expected", [
    ('{"ci_timeout": 120}', (), (120, 30, 3)),
    ('{}', (), (600, 30, 3)),
    ('{"ci_timeout": null}', (), (600, 30, 3)),
    ('not json', (), (600, 30, 3)),
    ('{"ci_timeout": 120, "ci_poll_interval": 5, "ci_max_retries": 1}',
     (), (120, 5, 1)),
    ('{"ci_timeout": 120, "ci_poll_interval": 5, "ci_max_retries": 1}',
     ("--timeout", "600", "--max-retries", "0"), (600, 5, 0)),
])
def test_ci_monitor_settings_precedence(tmp_path, config, args, expected):
    """CLI flags win, then the config file, then the defaults."""
    _copy_scripts(tmp_path, "ci-monitor.sh")
    (tmp_path / "release-config.json").write_text(config)
    _executable(tmp_path / "bin/gh", '#!/bin/bash\necho success\n')
    result = _run(tmp_path, "ci-monitor.sh", "7", *args,
                  PATH=f"{tmp_path / 'bin'}:{os.environ['PATH']}")
    assert result.returncode == 0, result.stderr
    line = "Timeout: {}s | Interval: {}s | Max retries: {}".format(*expected)
    assert line in result.stderr


@pytest.mark.parametrize("key, flag", [
    ("ci_timeout", "--timeout"),
    ("ci_poll_interval", "--interval"),
    ("ci_max_retries", "--max-retries"),
])
@pytest.mark.parametrize("source", ["config", "flag"])
def test_ci_monitor_never_runs_a_setting_as_code(tmp_path, key, flag, source):
    """Bash evaluates text in a number comparison, so PATH[$(cmd)] would run cmd."""
    _copy_scripts(tmp_path, "ci-monitor.sh")
    marker = tmp_path / "ran"
    payload = f"PATH[$(touch {marker})0]"
    config = {key: payload} if source == "config" else {}
    args = (flag, payload) if source == "flag" else ()
    (tmp_path / "release-config.json").write_text(json.dumps(config))
    # Pending for a few calls, then success, so the interval is added up as well
    _executable(tmp_path / "bin/gh", '#!/bin/bash\n'
                f'echo x >> "{tmp_path}/calls"\n'
                f'if [ "$(grep -c x "{tmp_path}/calls")" -gt 4 ]; '
                'then echo success; else echo pending; fi\n')
    _executable(tmp_path / "bin/sleep", '#!/bin/bash\nexit 0\n')
    result = _run(tmp_path, "ci-monitor.sh", "7", *args,
                  PATH=f"{tmp_path / 'bin'}:{os.environ['PATH']}")
    assert not marker.exists()
    if source == "flag":
        assert result.returncode == 2
        assert f"{flag} must be a whole number" in result.stderr
    else:
        assert result.returncode == 0, result.stderr
        assert f"Ignoring {key}" in result.stderr
        assert "Timeout: 600s | Interval: 30s | Max retries: 3" in result.stderr


@pytest.mark.parametrize("value", ["08", "-1", "1.5", "60s", ""])
def test_ci_monitor_rejects_a_flag_that_is_not_a_whole_number(tmp_path, value):
    _copy_scripts(tmp_path, "ci-monitor.sh")
    _executable(tmp_path / "bin/gh", '#!/bin/bash\necho success\n')
    result = _run(tmp_path, "ci-monitor.sh", "7", "--timeout", value,
                  PATH=f"{tmp_path / 'bin'}:{os.environ['PATH']}")
    assert result.returncode == 2
