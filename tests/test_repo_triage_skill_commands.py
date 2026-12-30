"""The commands in repo-triage's SKILL.md must work as written: from any repo, with the plugin
in a folder whose name has a space, in bash and in zsh."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

CRAFT = Path(__file__).resolve().parent.parent
SKILL = CRAFT / "skills" / "orchestration" / "repo-triage" / "SKILL.md"
ISSUES = [{"number": 1, "title": "one", "state": "OPEN", "updatedAt": "x", "body": "- [ ] ship `/craft:foo:bar`"}]
GH = """#!/bin/bash
case "$1 $2" in
  "issue list") [ "$4" = me/proj ] && cat "$GH_DATA/issues.json" ;;
  "api --method") echo '{"truncated": false, "tree": [{"type": "blob", "path": "commands/foo/bar.md"}]}' ;;
  "pr list") echo '[]' ;;
  *) exit 1 ;;
esac
"""


def _blocks():
    return re.findall(r"```bash\n(.*?)```", SKILL.read_text(encoding="utf-8"), flags=re.S)


@pytest.mark.parametrize("shell", ["bash", "zsh"])
def test_documented_commands_run_in_another_repo(tmp_path, shell):
    if not shutil.which(shell) or not shutil.which("jq"):
        pytest.skip(f"{shell} or jq not installed")
    plugin, repo, bin_dir = tmp_path / "Application Support" / "craft", tmp_path / "my proj", tmp_path / "bin"
    first, rescan = tmp_path / "out 1", tmp_path / "out 2"
    plugin.parent.mkdir()
    plugin.symlink_to(CRAFT)
    for d in (repo, bin_dir, first, rescan):
        d.mkdir()
    (bin_dir / "gh").write_text(GH)
    (bin_dir / "gh").chmod(0o755)
    (tmp_path / "issues.json").write_text(json.dumps(ISSUES))
    env = {"PATH": f"{bin_dir}:{os.environ['PATH']}", "HOME": str(tmp_path), "GH_DATA": str(tmp_path),
           "GIT_CONFIG_NOSYSTEM": "1"}

    def run(script):
        r = subprocess.run([shell, "-c", script], cwd=repo, env=env, capture_output=True, text=True)
        assert r.returncode == 0, (script, r.stderr)
        return r.stdout

    run("git init -q -b trunk . && git -c user.email=t@example.com -c user.name=t commit -q --allow-empty -m x"
        " && git branch feature/landed")

    def documented(block, out):
        for name, value in (("${CLAUDE_PLUGIN_ROOT}", plugin), ("<base>", "trunk"), ("<owner/name>", "me/proj"),
                            ("<rescan dir>", rescan), ("<dir>", out)):
            block = block.replace(name, str(value))
        assert not re.search(r"<[a-z]", block), block
        return run(block)

    blocks = _blocks()
    assert len(blocks) == 6
    issues, collect, verdict, compare, report, bucket = blocks
    documented(issues, first)
    for out in (first, rescan):
        documented(collect, out)
        documented(verdict, out)
    documented(compare, first)

    assert json.loads((first / "issues.json").read_text())["results"][0]["status"] == "unclear"
    final = [json.loads(line) for line in (first / "verdicts-final.jsonl").read_text().splitlines()]
    assert [(v["branch"], v["verdict"]) for v in final if v["type"] == "branch"] == [("feature/landed", "DELETE-SAFE")]
    assert "refs/heads/feature/landed" in documented(report, first)
    assert "grill-ready" in documented(bucket, first)


def test_no_repo_or_shared_path_is_built_in():
    text = "\n".join(_blocks())
    assert "Data-Wise/" not in text and "/tmp/" not in text


# --- The base is what is on the remote, not a local copy that may be out of date -------------

def _triage_env(tmp_path, prs="[]"):
    """A repo on `dev` with a remote; `gh pr list` answers with <prs>."""
    bin_dir, repo = tmp_path / "bin", tmp_path / "repo"
    bin_dir.mkdir()
    (bin_dir / "gh").write_text('#!/bin/bash\n[ "$1 $2" = "pr list" ] && cat "$GH_DATA/prs.json"\n')
    (bin_dir / "gh").chmod(0o755)
    (tmp_path / "prs.json").write_text(prs)
    (tmp_path / "gitconfig").write_text("[user]\n name = t\n email = t@example.com\n")
    env = {"PATH": f"{bin_dir}:{os.environ['PATH']}", "HOME": str(tmp_path), "GH_DATA": str(tmp_path),
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(tmp_path / "gitconfig")}

    def git(*args, cwd=repo):
        r = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
        assert r.returncode == 0, (args, r.stderr)
        return r.stdout.strip()

    git("init", "-q", "--bare", "-b", "dev", "remote.git", cwd=tmp_path)
    git("clone", "-q", "remote.git", "repo", cwd=tmp_path)
    git("checkout", "-q", "-B", "dev")
    git("commit", "-q", "--allow-empty", "-m", "start")
    git("push", "-q", "-u", "origin", "dev")
    return repo, env, git


def _collect(repo, env, out, base="dev"):
    """Runs the documented Step 2 and verdict commands. Returns (result of Step 2, {branch: verdict})."""
    if not shutil.which("jq"):
        pytest.skip("jq not installed")
    out.mkdir()
    collect, verdict = _blocks()[1:3]
    results = []
    for block in (collect, verdict):
        for name, value in (("${CLAUDE_PLUGIN_ROOT}", CRAFT), ("<base>", base), ("<dir>", out)):
            block = block.replace(name, str(value))
        results.append(subprocess.run(["bash", "-c", block], cwd=repo, env=env, capture_output=True, text=True))
        if results[0].returncode:
            return results[0], {}
    lines = (out / "verdicts.jsonl").read_text().splitlines()
    return results[0], {v["branch"]: v["verdict"] for v in map(json.loads, lines)}


@pytest.mark.parametrize("narrow", [False, True], ids=["all branches", "one branch fetched"])
@pytest.mark.parametrize("base", ["dev", "origin/dev"])
def test_work_reverted_on_the_remote_is_not_offered_for_deletion(tmp_path, base, narrow):
    """The squash merge is in the local dev, but a colleague has reverted it on origin/dev."""
    repo, env, git = _triage_env(tmp_path)
    git("checkout", "-q", "-b", "feature/x")
    (repo / "x.txt").write_text("work\n")
    git("add", ".")
    git("commit", "-q", "-m", "x")
    tip = git("rev-parse", "HEAD")
    git("checkout", "-q", "dev")
    git("merge", "-q", "--squash", "feature/x")
    git("commit", "-q", "-m", "x (squashed)")
    git("push", "-q", "origin", "dev")
    (tmp_path / "prs.json").write_text(json.dumps([{
        "number": 7, "state": "MERGED", "headRefOid": tip, "isCrossRepository": False,
        "mergeCommit": {"oid": git("rev-parse", "HEAD")}}]))
    assert _collect(repo, env, tmp_path / "before", base)[1] == {"feature/x": "DELETE-SAFE"}, "control"

    if narrow:  # as `git clone --single-branch` sets it up: a plain fetch leaves origin/dev as it was
        git("push", "-q", "origin", "dev:main")
        git("config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")
    git("clone", "-q", "remote.git", "other", cwd=tmp_path)
    git("revert", "--no-edit", "HEAD", cwd=tmp_path / "other")
    git("push", "-q", "origin", "HEAD:dev", cwd=tmp_path / "other")
    assert _collect(repo, env, tmp_path / "after", base)[1]["feature/x"] != "DELETE-SAFE"


def test_a_merge_that_was_never_pushed_is_not_landed(tmp_path):
    repo, env, git = _triage_env(tmp_path)
    git("checkout", "-q", "-b", "feature/y")
    git("commit", "-q", "--allow-empty", "-m", "y")
    git("checkout", "-q", "dev")
    git("merge", "-q", "--no-ff", "--no-edit", "feature/y")
    assert _collect(repo, env, tmp_path / "out")[1] == {"feature/y": "BACKUP-THEN-DECIDE"}


@pytest.mark.parametrize("problem", ["remote unreachable", "no such branch on the remote"])
def test_nothing_is_checked_without_a_current_base(tmp_path, problem):
    repo, env, git = _triage_env(tmp_path)
    git("branch", "feature/z")
    base = "dev"
    if problem == "remote unreachable":
        git("remote", "set-url", "origin", str(tmp_path / "gone.git"))
    else:
        git("branch", "trunk")
        base = "trunk"
    result, _ = _collect(repo, env, tmp_path / "out", base)
    assert result.returncode != 0
    assert "not checked" in result.stderr


def test_the_confirmed_delete_is_the_printed_command_after_a_new_scan():
    text = SKILL.read_text(encoding="utf-8")
    confirm = text[text.index("**Confirm UX**"):text.index("### Step 4")]
    assert "execute the approved deletion/closure directly" not in confirm
    for needed in ("third new folder", "exactly the line", "never `git branch -D`", "still there"):
        assert needed in confirm, needed
