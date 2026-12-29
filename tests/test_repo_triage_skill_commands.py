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
