"""/craft:finish must run in repos that are not the craft repo.

done.md calls craft-only tooling (utils/claude_md_sync.py, a detector library) and
encodes the project's memory folder name. Each of these used to fail silently
outside craft. These tests run the documented snippets in an empty directory.
"""
import os
import pathlib
import re
import subprocess
import sys

import pytest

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


def _memory_dirs_from_done(cwd, home):
    """The memory folder each documented snippet uses when run in cwd."""
    bash = next(b for b in _bash_blocks(_section("Step 1.11")) if "memory_file=" in b)
    r = _run(f'{bash}\necho "$memory_file"', cwd, home)
    assert r.returncode == 0, r.stderr
    python = next(b for b in re.findall(r"```python\n(.*?)```", _body(), flags=re.S) if "memory_dir =" in b)
    p = subprocess.run(["python3", "-c", f"{python}\nprint(memory_dir)"], cwd=cwd, text=True,
                       capture_output=True, env={"PATH": os.environ["PATH"], "HOME": str(home)})
    assert p.returncode == 0, p.stderr
    return os.path.dirname(r.stdout.strip()), p.stdout.strip()


def test_memory_steps_use_the_main_checkout(tmp_path):
    """Claude Code keeps one memory folder per repo, named after its main checkout."""
    root = os.path.realpath(tmp_path)
    main, tree = os.path.join(root, "my proj"), os.path.join(root, "tree")
    setup = ("git init -q . && git -c user.email=t@example.com -c user.name=t commit -q --allow-empty -m x"
             ' && git worktree add -q -b wt "$TREE" && mkdir -p sub "$TREE/sub"')
    os.makedirs(main)
    r = _run(setup, main, tmp_path, {"TREE": tree})
    assert r.returncode == 0, r.stderr
    expected = f"{tmp_path}/.claude/projects/{re.sub(r'[^a-zA-Z0-9]', '-', main)}/memory"
    for cwd in (main, f"{main}/sub", tree, f"{tree}/sub"):
        assert _memory_dirs_from_done(cwd, tmp_path) == (expected, expected), cwd


def test_memory_steps_in_a_submodule_use_its_own_folder(tmp_path):
    """There the first `git worktree list` entry is .git/modules/<name>, not a checkout."""
    root = os.path.realpath(tmp_path)
    sub = os.path.join(root, "super", "sub")
    setup = ("export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com;"
             " git init -q lib && git -C lib commit -q --allow-empty -m x && git init -q super && cd super"
             ' && git -c protocol.file.allow=always submodule --quiet add "$PWD/../lib" sub && mkdir sub/deep')
    r = _run(setup, root, tmp_path)
    assert r.returncode == 0, r.stderr
    expected = f"{tmp_path}/.claude/projects/{re.sub(r'[^a-zA-Z0-9]', '-', sub)}/memory"
    for cwd in (sub, f"{sub}/deep"):
        assert _memory_dirs_from_done(cwd, tmp_path) == (expected, expected), cwd


@pytest.mark.parametrize("layout", ["bare", "linked"])
def test_memory_steps_agree_on_a_folder_that_has_memory(tmp_path, layout):
    """Steps 1.10.5 and 1.11 use the folder that Step 1.12's script finds."""
    root = os.path.realpath(tmp_path)
    tree = os.path.join(root, "tree")
    setup = ("export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com;"
             " git init -q norm && git -C norm commit -q --allow-empty -m x && git clone -q --bare norm bare.git"
             f" && git -C {'bare.git' if layout == 'bare' else 'norm'} worktree add -q -b wt \"$PWD/tree\"")
    r = _run(setup, root, tmp_path)
    assert r.returncode == 0, r.stderr
    owner = os.path.join(root, "bare.git") if layout == "bare" else tree
    memory = f"{tmp_path}/.claude/projects/{re.sub(r'[^a-zA-Z0-9]', '-', owner)}/memory"
    os.makedirs(memory)
    pathlib.Path(memory, "MEMORY.md").write_text("# Memory\n")
    assert _memory_dirs_from_done(tree, tmp_path) == (memory, memory)
    scripts = os.path.join(CRAFT, "skills", "workflow", "adhd-workflow", "scripts")
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
    r = subprocess.run([sys.executable, "-c", "import os, sys; sys.path.insert(0, sys.argv[1]);"
                        "import project_files_check as p; print(p.memory_folder(os.getcwd()))", scripts],
                       cwd=tree, env={**env, "HOME": str(tmp_path)}, capture_output=True, text=True)
    assert r.stdout.strip() == memory, r.stderr


def test_memory_steps_agree_in_a_symlinked_folder(tmp_path):
    root = os.path.realpath(tmp_path)
    os.mkdir(f"{root}/plain")
    os.symlink(f"{root}/plain", f"{root}/link")
    bash = next(b for b in _bash_blocks(_section("Step 1.11")) if "memory_file=" in b)
    r = _run(f'cd "{root}/link"\n{bash}\necho "$memory_file"', root, tmp_path)
    assert os.path.dirname(r.stdout.strip()) == _memory_dirs_from_done(f"{root}/plain", tmp_path)[1]


def test_memory_steps_work_outside_git(tmp_path):
    plain = os.path.realpath(tmp_path)
    expected = f"{tmp_path}/.claude/projects/{re.sub(r'[^a-zA-Z0-9]', '-', plain)}/memory"
    assert _memory_dirs_from_done(plain, tmp_path) == (expected, expected)


def test_protected_branch_guards_cover_master(tmp_path):
    sync = _bash_blocks(_section("Step 1.10:"))[0]
    push = next(b for b in _bash_blocks(_body()) if "Skipping auto-git (on" in b)
    guard = push[:push.index("fi", push.index("Skipping auto-git (on")) + 2]
    for branch, protected in (("main", True), ("master", True), ("dev", False)):
        repo = tmp_path / branch
        (repo / "utils").mkdir(parents=True)
        (repo / "utils" / "claude_md_sync.py").write_text("print('SYNCED')\n")
        assert _run(f"git init -q . && git symbolic-ref HEAD refs/heads/{branch}", repo, tmp_path).returncode == 0
        assert ("SYNCED" in _run(sync, repo, tmp_path).stdout) is not protected, branch
        assert ("Skipping auto-git (on" in _run(guard, repo, tmp_path).stdout) is protected, branch
