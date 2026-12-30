"""Behavior tests for bash snippets embedded in ci:watch and the version-check validator.

Regressions:
- ci:watch sent numeric run-ids and SHAs that start with two digits to `gh pr view`,
  and had no branch for an empty target.
- version-check ignored the exit code of `bump-version.sh --verify` and searched for
  words it never prints, so version drift passed the release gate.
"""
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WATCH = ROOT / "commands/ci/watch.md"
VERSION_CHECK = ROOT / ".claude-plugin/skills/validation/version-check.md"

pytestmark = [pytest.mark.unit, pytest.mark.commands]


def bash_block(path, marker):
    blocks = [b for b in re.findall(r"```bash\n(.*?)```", path.read_text(), re.S) if marker in b]
    assert len(blocks) == 1, f"expected one bash block with {marker!r} in {path.name}"
    return blocks[0]


def write_exec(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)


def resolve(tmp_path, target):
    """Run the watch resolver with stub gh/git; return (gh calls, RUN_ID)."""
    log = tmp_path / "gh.log"
    log.write_text("")
    write_exec(tmp_path / "bin/gh", f'#!/bin/bash\necho "$*" >> "{log}"\n'
               'case "$1" in pr) echo feature/from-pr ;; *) echo 999 ;; esac\n')
    write_exec(tmp_path / "bin/git", "#!/bin/bash\necho feature/current\n")
    script = bash_block(WATCH, 'case "$TARGET" in') + '\necho "RUN_ID=$RUN_ID"\n'
    r = subprocess.run(["bash", "-c", script], cwd=tmp_path, capture_output=True, text=True,
                       env={"PATH": f"{tmp_path}/bin:/usr/bin:/bin", "TARGET": target})
    assert r.returncode == 0, r.stderr
    return log.read_text(), r.stdout.strip().split("RUN_ID=")[-1]


def test_watch_pr_number_resolves_through_the_pr_branch(tmp_path):
    calls, run_id = resolve(tmp_path, "#319")
    assert "pr view 319 " in calls and "--branch feature/from-pr" in calls
    assert run_id == "999"


def test_watch_numeric_run_id_is_used_as_is(tmp_path):
    calls, run_id = resolve(tmp_path, "17654321098")
    assert calls == "" and run_id == "17654321098"


def test_watch_sha_starting_with_digits_is_a_commit(tmp_path):
    sha = "12ab34cd56ef7890a1b2c3d4e5f60718293a4b5c"
    calls, _ = resolve(tmp_path, sha)
    assert "pr view" not in calls and f"--commit {sha}" in calls


def test_watch_empty_target_uses_the_current_branch(tmp_path):
    calls, run_id = resolve(tmp_path, "")
    assert "--commit" not in calls and "--branch feature/current" in calls
    assert run_id == "999"


VERIFY_DRIFT = "#!/bin/bash\necho 'DRIFT DETECTED: 1 issue(s)'\nexit 1\n"
VERIFY_OK = "#!/bin/bash\necho 'ALL CONSISTENT'\nexit 0\n"


def version_check(tmp_path, mode, verifier):
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin/plugin.json").write_text('{"version": "1.0.0"}')
    if verifier:
        write_exec(tmp_path / "scripts/bump-version.sh", verifier)
    script = tmp_path / ".claude-plugin/skills/validation/version-check.sh"
    write_exec(script, bash_block(VERSION_CHECK, "#!/bin/bash"))
    return subprocess.run(["bash", str(script)], cwd=tmp_path, capture_output=True, text=True,
                          env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "CRAFT_MODE": mode})


def test_version_drift_blocks_the_release_gate(tmp_path):
    r = version_check(tmp_path, "release", VERIFY_DRIFT)
    assert r.returncode == 1 and "STATUS: DRIFT DETECTED" in r.stdout, r.stdout + r.stderr


def test_version_drift_warns_outside_release(tmp_path):
    r = version_check(tmp_path, "default", VERIFY_DRIFT)
    assert r.returncode == 0 and "STATUS: DRIFT DETECTED" in r.stdout, r.stdout + r.stderr


def test_consistent_versions_pass_the_release_gate(tmp_path):
    r = version_check(tmp_path, "release", VERIFY_OK)
    assert r.returncode == 0 and "STATUS: PASS" in r.stdout, r.stdout + r.stderr


def test_project_without_the_verifier_is_skipped_not_passed(tmp_path):
    r = version_check(tmp_path, "release", None)
    assert r.returncode == 0 and "SKIP" in r.stdout and "PASS" not in r.stdout, r.stdout + r.stderr


def test_version_drift_is_found_when_the_block_runs_from_a_temp_file(tmp_path):
    project = tmp_path / "project"
    (project / ".claude-plugin").mkdir(parents=True)
    (project / ".claude-plugin/plugin.json").write_text('{"version": "1.0.0"}')
    write_exec(project / "scripts/bump-version.sh", VERIFY_DRIFT)
    script = tmp_path / "elsewhere/a/b/c/block.sh"
    write_exec(script, bash_block(VERSION_CHECK, "#!/bin/bash"))
    r = subprocess.run(["bash", str(script)], cwd=project, capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "CRAFT_MODE": "release"})
    assert r.returncode == 1 and "STATUS: DRIFT DETECTED" in r.stdout, r.stdout + r.stderr
