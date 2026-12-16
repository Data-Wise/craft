"""/craft:finish must run in repos that are not the craft repo.

done.md calls craft-only tooling (utils/claude_md_sync.py, a detector library) and
encodes the project's memory folder name. Each of these used to fail silently
outside craft. These tests run the documented snippets in an empty directory.
"""
import os
import re
import subprocess

CRAFT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DONE = os.path.join(CRAFT, "skills", "workflow", "adhd-workflow", "references", "done.md")


def _body():
    return open(DONE, encoding="utf-8").read()


def _section(heading):
    """Text from `### <heading>` up to the next `### ` heading."""
    body = _body()
    start = body.index(f"### {heading}")
    nxt = body.find("\n### ", start + 1)
    return body[start:] if nxt == -1 else body[start:nxt]


def _bash_blocks(text):
    return re.findall(r"```bash\n(.*?)```", text, flags=re.S)


def _run(script, cwd, home):
    env = {"PATH": os.environ["PATH"], "HOME": str(home)}
    return subprocess.run(["bash", "-c", script], cwd=cwd, env=env,
                          capture_output=True, text=True)


def test_step_1_6_degrades_without_detector_library(tmp_path):
    block = _bash_blocks(_section("Step 1.6"))[0]
    r = _run(block, tmp_path, tmp_path)
    assert r.returncode == 0, r.stderr
    assert "not installed" in r.stdout, "must say the detector library is absent"
    assert "No such file" not in r.stderr and "command not found" not in r.stderr


def test_step_1_7_skips_when_repo_has_no_sync_script(tmp_path):
    block = _bash_blocks(_section("Step 1.7"))[0]
    r = _run(block, tmp_path, tmp_path)
    assert r.returncode == 0, r.stderr
    assert "not applicable" in r.stdout, "must say the sync script does not apply here"


def test_step_1_10_skips_when_repo_has_no_sync_script(tmp_path):
    block = _bash_blocks(_section("Step 1.10:"))[0]
    r = _run(block, tmp_path, tmp_path)
    assert r.returncode == 0, r.stderr
    assert "not applicable" in r.stdout


def test_step_1_7_still_runs_the_script_inside_craft():
    """Positive control: where the script exists, the guard must not hide it."""
    block = _bash_blocks(_section("Step 1.7"))[0]
    assert "[ -f utils/claude_md_sync.py ]" in block
    assert "--dry-run" in block and "--fix" in block


def test_memory_folder_encoding_matches_claude_code(tmp_path):
    """Claude Code names the folder by replacing every non-alphanumeric character
    of the working directory with '-' (Step 1.10.5 already does this)."""
    proj = os.path.realpath(tmp_path)
    proj_dir = os.path.join(proj, "my.proj_x")
    os.makedirs(proj_dir)
    expected_name = re.sub(r"[^a-zA-Z0-9]", "-", proj_dir)

    line = next(l for l in _section("Step 1.11").splitlines() if l.startswith("memory_file="))
    r = _run(f'{line}\necho "$memory_file"', proj_dir, tmp_path)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == f"{tmp_path}/.claude/projects/{expected_name}/memory/MEMORY.md"


def test_no_underscore_encoding_of_cwd_remains():
    body = _body()
    assert "sed 's|/|_|g'" not in body
    assert ".replace('/', '_')" not in body
