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
    """Text from `### <heading>` up to the next `### Step` heading."""
    body = _body()
    start = body.index(f"### {heading}")
    nxt = body.find("\n### Step ", start + 1)  # not "### [Title]" inside code fences
    return body[start:] if nxt == -1 else body[start:nxt]


def _bash_blocks(text):
    return re.findall(r"```bash\n(.*?)```", text, flags=re.S)


def _run(script, cwd, home, extra_env=None):
    env = {"PATH": os.environ["PATH"], "HOME": str(home), **(extra_env or {})}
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
    assert r.stdout == "", "quiet where the sync script does not apply"


def test_step_1_10_skips_when_repo_has_no_sync_script(tmp_path):
    block = _bash_blocks(_section("Step 1.10:"))[0]
    r = _run(block, tmp_path, tmp_path)
    assert r.returncode == 0, r.stderr
    assert r.stdout == ""


def test_step_1_7_still_runs_the_script_inside_craft():
    """Positive control: where the script exists, the guard must not hide it."""
    block = _bash_blocks(_section("Step 1.7"))[0]
    assert "[ -f utils/claude_md_sync.py ]" in block
    assert "--dry-run" in block
    assert "--fix" in _bash_blocks(_section("Step 1.10:"))[0]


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


# ── review findings on PR 388 ────────────────────────────────────────────────

def _fake_repo_with_mutating_sync(tmp_path):
    """A repo whose utils/claude_md_sync.py rewrites CLAUDE.md when called with --fix."""
    repo = tmp_path / "repo"
    (repo / "utils").mkdir(parents=True)
    (repo / "CLAUDE.md").write_text("original\n")
    (repo / "utils" / "claude_md_sync.py").write_text(
        "import sys, pathlib\n"
        "if '--fix' in sys.argv:\n"
        "    pathlib.Path('CLAUDE.md').write_text('MUTATED\\n')\n"
    )
    return repo


def test_step_1_7_writes_nothing(tmp_path):
    """Steps collect and Step 3 changes, so "Cancel" and main leave CLAUDE.md alone."""
    repo = _fake_repo_with_mutating_sync(tmp_path)
    block = _bash_blocks(_section("Step 1.7"))[0]
    r = _run(block, repo, tmp_path)
    assert r.returncode == 0, r.stderr
    assert (repo / "CLAUDE.md").read_text() == "original\n"


def test_step_1_10_fixes_on_a_branch_but_not_on_main(tmp_path):
    repo = _fake_repo_with_mutating_sync(tmp_path)
    block = _bash_blocks(_section("Step 1.10:"))[0]
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo, check=True)
    _run(block, repo, tmp_path)
    assert (repo / "CLAUDE.md").read_text() == "original\n"
    subprocess.run(["git", "checkout", "-q", "-b", "dev"], cwd=repo, check=True)
    r = _run(block, repo, tmp_path)
    assert r.returncode == 0, r.stderr
    assert (repo / "CLAUDE.md").read_text() == "MUTATED\n"


def test_step_1_10_honors_skip_claude_md_sync(tmp_path):
    repo = _fake_repo_with_mutating_sync(tmp_path)
    block = _bash_blocks(_section("Step 1.10:"))[0]
    _run(block, repo, tmp_path, {"SKIP_CLAUDE_MD_SYNC": "1"})
    assert (repo / "CLAUDE.md").read_text() == "original\n"


def _overlapping_memory_home(tmp_path):
    """HOME holds a memory folder only for a *similarly named* project (proj-wt);
    the working directory is proj, whose encoded name is a substring of it."""
    work = os.path.join(os.path.realpath(tmp_path), "x", "proj")
    other = work + "-wt"
    os.makedirs(work)
    mem = tmp_path / "home" / ".claude" / "projects" / re.sub(r"[^a-zA-Z0-9]", "-", other) / "memory"
    mem.mkdir(parents=True)
    (mem / "MEMORY.md").write_text("- [a](a.md) - hook\n")
    return work, tmp_path / "home"


def _run_step_1_12(work, home):
    block = next(b for b in _bash_blocks(_section("Step 1.12")) if "project_files_check.py" in b)
    r = _run(block, work, home, {"FINISH_DIR": os.path.dirname(os.path.dirname(DONE))})
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_step_1_12_does_not_pick_a_similarly_named_project(tmp_path):
    work, home = _overlapping_memory_home(tmp_path)
    assert _run_step_1_12(work, home) == "", "picked another project"


def test_step_1_12_selects_the_exact_project_folder(tmp_path):
    """Positive control: the exact folder must still be found (its index has a ghost)."""
    work = os.path.join(os.path.realpath(tmp_path), "x", "proj")
    os.makedirs(work)
    mem = tmp_path / "home" / ".claude" / "projects" / re.sub(r"[^a-zA-Z0-9]", "-", work) / "memory"
    mem.mkdir(parents=True)
    (mem / "MEMORY.md").write_text("- [a](a.md) - hook\n")
    assert f"memory folder: {mem}" in _run_step_1_12(work, tmp_path / "home")


def test_memory_steps_follow_the_active_profile(tmp_path):
    line = next(l for l in _section("Step 1.11").splitlines() if l.startswith("memory_file="))
    r = _run(f'{line}\necho "$memory_file"', tmp_path, tmp_path, {"CLAUDE_CONFIG_DIR": "/p"})
    assert r.stdout.startswith("/p/projects/")


def test_step_1_reports_stashes_only_when_there_are_some(tmp_path):
    block = next(b for b in _bash_blocks(_section("Step 1:")) if "stash_count" in b)
    assert _run(block, tmp_path, tmp_path).stdout == "", "quiet outside a git repo"

    setup = ("git init -q . && git config user.email t@example.com && git config user.name t"
             " && echo a > f && git add f && git commit -qm init")
    assert _run(setup, tmp_path, tmp_path).returncode == 0
    r = _run(block, tmp_path, tmp_path)
    assert (r.returncode, r.stdout) == (0, ""), "quiet without stashes"

    assert _run("echo b > f && git stash push -q", tmp_path, tmp_path).returncode == 0
    assert _run(block, tmp_path, tmp_path).stdout.startswith("1 stash")
