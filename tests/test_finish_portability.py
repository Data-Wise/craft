"""/craft:finish must run in repos that are not the craft repo.

done.md calls craft-only tooling (utils/claude_md_sync.py, a detector library) and
encodes the project's memory folder name. Each of these used to fail silently
outside craft. These tests run the documented snippets in an empty directory.
"""
import os
import pathlib
import re
import shutil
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


def test_claude_md_sync_skips_protected_branches(tmp_path):
    sync = _bash_blocks(_section("Step 1.10:"))[0]
    cases = (("main", True), ("master", True), ("Main", True), ("MASTER", True), ("dev", False), ("domain", False))
    for i, (branch, protected) in enumerate(cases):
        repo = tmp_path / f"repo{i}"
        (repo / "utils").mkdir(parents=True)
        (repo / "utils" / "claude_md_sync.py").write_text("print('SYNCED')\n")
        assert _run(f"git init -q . && git symbolic-ref HEAD refs/heads/{branch}", repo, tmp_path).returncode == 0
        assert ("SYNCED" in _run(sync, repo, tmp_path).stdout) is not protected, branch


# --- Step 3.5 (auto-git), run whole against a real remote ------------------------------------

class _AutoGit:
    """A clone with one session change (session.txt), its remote, and a second clone."""

    def __init__(self, tmp, shell, branch, pushed=True):
        self.tmp, self.shell, self.branch = tmp, shell, branch
        self.repo, self.other, self.remote = tmp / "repo", tmp / "other", tmp / "remote.git"
        ident = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(tmp / "gitconfig")}
        self.env = {"PATH": os.environ["PATH"], "HOME": str(tmp), **ident}
        (tmp / "gitconfig").write_text("[user]\n name = t\n email = t@example.com\n[init]\n defaultBranch = trunk\n")
        self.git(tmp, "init", "-q", "--bare", "remote.git")
        self.git(tmp, "clone", "-q", "remote.git", "repo")
        (self.repo / "shared.txt").write_text("one\n")
        (self.repo / "notes.txt").write_text("one\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-q", "-m", "start")
        self.git(self.repo, "push", "-q", "origin", "HEAD:refs/heads/trunk")
        self.git(self.repo, "checkout", "-q", "-B", branch)
        if pushed:
            self.git(self.repo, "push", "-q", "origin", f"refs/heads/{branch}:refs/heads/{branch}")
        (self.repo / "session.txt").write_text("session\n")

    def git(self, cwd, *args):
        r = subprocess.run(["git", *args], cwd=cwd, env=self.env, capture_output=True, text=True)
        assert r.returncode == 0, (args, r.stderr)
        return r.stdout.strip()

    def someone_else_pushes(self, name, text):
        self.git(self.tmp, "clone", "-q", "-b", self.branch, "remote.git", "other")
        (self.other / name).write_text(text)
        self.git(self.other, "add", ".")
        self.git(self.other, "commit", "-q", "-m", "theirs")
        self.git(self.other, "push", "-q", "origin", f"HEAD:refs/heads/{self.branch}")

    def start_over_in_a_fresh_clone(self, *options):
        """Continue in a new clone, which has no record of what origin's branch used to be."""
        self.git(self.tmp, "clone", "-q", *options, self.remote.as_uri(), "fresh")
        self.repo = self.tmp / "fresh"
        (self.repo / "session.txt").write_text("session\n")

    def someone_else_resets_the_branch(self, to):
        self.git(self.tmp, "clone", "-q", "-b", self.branch, "remote.git", "other")
        self.git(self.other, "push", "-q", "origin", f"+{to}:refs/heads/{self.branch}")

    def finish(self, files="session.txt", message="session work", cwd=".", **env):
        block = next(b for b in _bash_blocks(_body()) if "Skipping auto-git (on" in b)
        block = block.replace("<list-of-changed-files>", files).replace("<generated-session-summary>", message)
        assert not re.search(r"<[a-z]", block), block
        r = subprocess.run([self.shell, "-c", block], cwd=self.repo / cwd, env={**self.env, **env},
                           capture_output=True, text=True)
        return r.stdout + r.stderr

    def remote_log(self):
        refs = self.git(self.remote, "for-each-ref", "--format=%(refname)", f"refs/heads/{self.branch}")
        return self.git(self.remote, "log", "--topo-order", "--format=%s", refs).split("\n") if refs else []

    def local_log(self):
        return self.git(self.repo, "log", "--topo-order", "--format=%s").split("\n")

    def rebase_in_progress(self):
        return any((self.repo / ".git" / d).exists() for d in ("rebase-merge", "rebase-apply"))


@pytest.fixture(params=["bash", "zsh"])
def auto_git(request, tmp_path):
    if not shutil.which(request.param):
        pytest.skip(f"{request.param} not installed")
    return lambda branch, **kw: _AutoGit(tmp_path, request.param, branch, **kw)


@pytest.mark.parametrize("branch", ["main", "master", "Main", "MASTER"])
def test_auto_git_leaves_a_protected_branch_alone(auto_git, branch):
    g = auto_git(branch)
    out = g.finish()
    assert f"Skipping auto-git (on {branch}, protected)" in out
    assert g.local_log() == ["start"] and g.remote_log() == ["start"]
    assert g.git(g.repo, "status", "--porcelain") == "?? session.txt", "nothing may be staged"


def test_auto_git_opt_out_changes_nothing(auto_git):
    g = auto_git("topic")
    assert "Skipping auto-git (SKIP_GIT_SYNC set)" in g.finish(SKIP_GIT_SYNC="1")
    assert g.local_log() == ["start"] and g.remote_log() == ["start"]
    assert g.git(g.repo, "status", "--porcelain") == "?? session.txt"


def test_auto_git_skips_a_detached_head(auto_git):
    g = auto_git("topic")
    g.git(g.repo, "checkout", "-q", "--detach")
    assert "Skipping auto-git (no branch checked out)" in g.finish()
    assert g.local_log() == ["start"] and g.remote_log() == ["start"]


@pytest.mark.parametrize("pushed", [True, False])
def test_auto_git_commits_and_pushes(auto_git, pushed):
    g = auto_git("topic", pushed=pushed)
    g.finish()
    assert g.remote_log() == ["session work", "start"]
    assert g.git(g.repo, "rev-parse", "--abbrev-ref", "topic@{upstream}") == "origin/topic"


def _not_pushed(out, branch="topic"):
    """The message says so and gives a read-only command, not advice to rebase or pull."""
    return "not pushed" in out and f"HEAD...origin/{branch}" in out and not re.search(r"rebase|pull", out)


def test_auto_git_leaves_new_commits_from_the_remote_to_the_user(auto_git):
    g = auto_git("topic")
    g.someone_else_pushes("shared.txt", "theirs\n")
    (g.repo / "notes.txt").write_text("my unfinished edit\n")
    assert _not_pushed(g.finish())
    assert g.local_log() == ["session work", "start"] and g.remote_log() == ["theirs", "start"]
    assert (g.repo / "notes.txt").read_text() == "my unfinished edit\n"
    assert not g.rebase_in_progress()


def _commit(g, message, name=None):
    (g.repo / (name or f"{message.replace(' ', '-')}.txt")).write_text(f"{message}\n")
    g.git(g.repo, "add", "--", name or f"{message.replace(' ', '-')}.txt")
    g.git(g.repo, "commit", "-q", "-m", message)


def test_auto_git_keeps_a_branch_the_user_rebased(auto_git):
    """The user rebased onto a newer trunk and has not pushed yet: origin still has the old copies."""
    g = auto_git("topic")
    _commit(g, "mine")
    g.git(g.repo, "push", "-q", "origin", "topic")
    g.git(g.repo, "checkout", "-q", "trunk")
    _commit(g, "newer trunk")
    g.git(g.repo, "checkout", "-q", "topic")
    g.git(g.repo, "rebase", "-q", "trunk")
    assert _not_pushed(g.finish())
    assert g.local_log() == ["session work", "mine", "newer trunk", "start"]
    assert g.remote_log() == ["mine", "start"]


@pytest.mark.parametrize("fetched", [False, True])
@pytest.mark.parametrize("then", ["", "replacement"])
def test_auto_git_does_not_bring_back_a_dropped_commit(auto_git, then, fetched):
    """Someone removed a commit from origin's branch, and this clone still has it."""
    g = auto_git("topic")
    _commit(g, "leaked key")
    g.git(g.repo, "push", "-q", "origin", "topic")
    g.git(g.tmp, "clone", "-q", "-b", "topic", "remote.git", "other")
    g.git(g.other, "checkout", "-q", "-B", "topic", "HEAD~1")
    if then:
        g.git(g.other, "commit", "-q", "--allow-empty", "-m", then)
    g.git(g.other, "push", "-q", "origin", "+topic")
    if fetched:
        g.git(g.repo, "fetch", "-q")
    assert _not_pushed(g.finish())
    assert g.remote_log() == ([then] if then else []) + ["start"]
    assert g.local_log() == ["session work", "leaked key", "start"]


def test_auto_git_pushes_after_the_user_force_pushed_their_own_rewrite(auto_git):
    g = auto_git("topic")
    _commit(g, "typo")
    g.git(g.repo, "push", "-q", "origin", "topic")
    g.git(g.repo, "commit", "-q", "--amend", "-m", "fixed")
    g.git(g.repo, "push", "-q", "origin", "+topic")
    g.finish()
    assert g.remote_log() == ["session work", "fixed", "start"]


@pytest.mark.parametrize("theirs", [False, True])
def test_auto_git_keeps_an_unpushed_merge(auto_git, theirs):
    g = auto_git("topic")
    g.git(g.repo, "checkout", "-q", "trunk")
    _commit(g, "newer trunk")
    g.git(g.repo, "checkout", "-q", "topic")
    g.git(g.repo, "merge", "-q", "--no-ff", "-m", "merge trunk", "trunk")
    if theirs:
        g.someone_else_pushes("theirs.txt", "x\n")
    out = g.finish()
    assert g.local_log() == ["session work", "merge trunk", "newer trunk", "start"]
    assert g.git(g.repo, "rev-list", "--merges", "--count", "HEAD") == "1"
    if theirs:
        assert _not_pushed(out) and g.remote_log() == ["theirs", "start"]
    else:
        assert _not_pushed(out) and g.remote_log() == ["start"], "only this session's commit may go out"


def test_auto_git_lists_earlier_unpushed_commits_instead_of_pushing_them(auto_git):
    g = auto_git("topic")
    _commit(g, "earlier")
    out = g.finish()
    assert _not_pushed(out) and re.search(r"^< \w+ earlier$", out, re.M), out
    assert g.local_log() == ["session work", "earlier", "start"] and g.remote_log() == ["start"]


def _leak(g):
    _commit(g, "leaked key")
    g.git(g.repo, "push", "-q", "origin", "topic")


@pytest.mark.parametrize("fetched", [False, True])
@pytest.mark.parametrize("options", [("-b", "topic"), ("-b", "topic", "--single-branch"), ("-c", "core.logAllRefUpdates=false", "-b", "topic")],
                         ids=["fresh", "single-branch", "no-reflog"])
def test_auto_git_keeps_a_dropped_commit_away_in_any_clone(auto_git, options, fetched):
    """Also on a second run, when the clone has already seen the rewritten branch."""
    g = auto_git("topic")
    _leak(g)
    g.start_over_in_a_fresh_clone(*options)
    g.someone_else_resets_the_branch("HEAD~1")
    if fetched:
        g.git(g.repo, "fetch", "-q")
    for text in ("first\n", "second\n"):
        (g.repo / "session.txt").write_text(text)
        assert _not_pushed(g.finish())
        assert g.remote_log() == ["start"]


def test_auto_git_keeps_a_dropped_commit_away_when_only_trunk_is_tracked(auto_git):
    """A clone of trunk only: a plain fetch never updates origin/topic there."""
    g = auto_git("topic")
    _leak(g)
    g.start_over_in_a_fresh_clone("-b", "trunk", "--single-branch")
    g.git(g.repo, "fetch", "-q", "origin", "topic")
    g.git(g.repo, "checkout", "-q", "-b", "topic", "FETCH_HEAD")
    g.someone_else_resets_the_branch("HEAD~1")
    assert _not_pushed(g.finish())
    assert g.remote_log() == ["start"]


def test_auto_git_keeps_a_dropped_commit_away_when_it_was_below_the_tip(auto_git):
    g = auto_git("topic")
    _commit(g, "leaked key")
    _commit(g, "typo")
    g.git(g.repo, "push", "-q", "origin", "topic")
    g.git(g.repo, "commit", "-q", "--amend", "-m", "fixed")
    g.someone_else_resets_the_branch("HEAD~2")
    assert _not_pushed(g.finish())
    assert g.remote_log() == ["start"]


@pytest.mark.parametrize("options", [(), ("--single-branch",)], ids=["fresh", "single-branch"])
def test_auto_git_first_push_works_in_any_clone(auto_git, options):
    """The branch was cut from trunk and tracks it; origin has no topic yet."""
    g = auto_git("topic", pushed=False)
    g.start_over_in_a_fresh_clone("-b", "trunk", *options)
    g.git(g.repo, "checkout", "-q", "-b", "topic", "--track", "origin/trunk")
    _commit(g, "earlier")
    g.finish()
    assert g.remote_log() == ["session work", "earlier", "start"]


@pytest.mark.parametrize("pruned", [False, True])
def test_auto_git_does_not_recreate_a_branch_deleted_on_origin(auto_git, pruned):
    g = auto_git("topic", pushed=False)
    g.git(g.repo, "push", "-q", "-u", "origin", "topic")
    g.git(g.remote, "update-ref", "-d", "refs/heads/topic")
    if pruned:
        g.git(g.repo, "fetch", "-q", "--prune")
    out = g.finish()
    assert "is no longer on origin" in out and "not pushed" in out, out
    assert g.remote_log() == [] and g.local_log() == ["session work", "start"]


def _files_on_origin(g):
    return g.git(g.remote, "ls-tree", "--name-only", "refs/heads/topic").split("\n")


def test_auto_git_commits_both_sides_of_a_rename(auto_git):
    g = auto_git("topic")
    g.git(g.repo, "mv", "notes.txt", "renamed.txt")
    g.finish(files="session.txt notes.txt renamed.txt")
    assert _files_on_origin(g) == ["renamed.txt", "session.txt", "shared.txt"]
    assert g.git(g.repo, "status", "--porcelain") == ""


def test_auto_git_commits_a_file_removed_with_git_rm(auto_git):
    g = auto_git("topic")
    g.git(g.repo, "rm", "-q", "notes.txt")
    g.finish(files="session.txt notes.txt")
    assert _files_on_origin(g) == ["session.txt", "shared.txt"]


def test_auto_git_commits_file_names_with_spaces(auto_git):
    g = auto_git("topic")
    (g.repo / "my notes.txt").write_text("x\n")
    g.finish(files='session.txt "my notes.txt"')
    assert "my notes.txt" in _files_on_origin(g)


def test_auto_git_never_runs_the_commit_message(auto_git):
    g = auto_git("topic")
    message = "docs: `touch ran` $(touch ran) $HOME \"quoted\" it's"
    g.finish(message=message)
    assert not (g.repo / "ran").exists()
    assert g.remote_log() == [message, "start"]


def test_auto_git_takes_file_names_literally(auto_git):
    g = auto_git("topic")
    _commit(g, "pattern match", "i.txt")
    g.git(g.repo, "push", "-q", "origin", "topic")
    (g.repo / "i.txt").write_text("not listed\n")
    (g.repo / "[id].txt").write_text("x\n")
    g.finish(files="'[id].txt'")
    assert "[id].txt" in _files_on_origin(g)
    assert g.git(g.repo, "status", "--porcelain").split("\n")[0].strip() == "M i.txt"


def test_auto_git_does_not_commit_conflict_markers(auto_git):
    """A conflict from `git stash pop` leaves no MERGE_HEAD."""
    g = auto_git("topic")
    (g.repo / "notes.txt").write_text("stashed\n")
    g.git(g.repo, "stash", "push", "-q", "notes.txt")
    _commit(g, "newer", "notes.txt")
    g.git(g.repo, "push", "-q", "origin", "topic")
    subprocess.run(["git", "stash", "pop"], cwd=g.repo, env=g.env, capture_output=True)
    assert "<<<<<<<" in (g.repo / "notes.txt").read_text()
    assert "Skipping auto-git (a merge or similar step" in g.finish(files="notes.txt session.txt")
    assert g.remote_log() == ["newer", "start"]


def test_auto_git_publishes_no_tags(auto_git):
    g = auto_git("topic")
    g.git(g.repo, "config", "push.followTags", "true")
    g.git(g.repo, "tag", "-a", "draft", "-m", "draft")
    g.finish()
    assert g.remote_log() == ["session work", "start"]
    assert g.git(g.remote, "tag") == ""


def test_auto_git_checks_the_place_that_it_pushes_to(auto_git):
    """A separate push URL can lack commits that the fetch URL has."""
    g = auto_git("topic")
    g.git(g.tmp, "clone", "-q", "--bare", "remote.git", "fork.git")
    _commit(g, "upstream only")
    g.git(g.repo, "push", "-q", "origin", "topic")
    g.git(g.repo, "remote", "set-url", "--push", "origin", str(g.tmp / "fork.git"))
    assert _not_pushed(g.finish())
    assert g.git(g.tmp / "fork.git", "log", "--format=%s", "topic") == "start"


def test_auto_git_reads_names_from_the_top_of_the_repo(auto_git):
    g = auto_git("topic")
    (g.repo / "sub").mkdir()
    (g.repo / "sub" / "session.txt").write_text("not listed\n")
    g.finish(cwd="sub")
    assert _files_on_origin(g) == ["notes.txt", "session.txt", "shared.txt"]


def test_auto_git_does_not_add_a_file_back_after_git_rm_cached(auto_git):
    g = auto_git("topic")
    g.git(g.repo, "rm", "-q", "--cached", "notes.txt")
    staged = g.git(g.repo, "diff", "--cached")
    out = g.finish(files="session.txt notes.txt")
    assert g.git(g.repo, "diff", "--cached") == staged, "a file listed earlier was staged"
    assert "notes.txt is removed from git but still on disk" in out and "Nothing was committed" in out, out
    assert g.git(g.repo, "status", "--porcelain").split("\n")[0] == "D  notes.txt"
    assert g.local_log() == ["start"] and g.remote_log() == ["start"]


def test_auto_git_with_no_files_leaves_staged_work_alone(auto_git):
    """`git commit --` without a path would commit everything that is staged."""
    g = auto_git("topic")
    (g.repo / "private.txt").write_text("staged earlier\n")
    g.git(g.repo, "add", "private.txt")
    assert "no files" in g.finish(files="")
    assert g.local_log() == ["start"] and g.remote_log() == ["start"]


@pytest.mark.parametrize("operation", ["merge", "cherry-pick"])
def test_auto_git_waits_for_an_unfinished_merge(auto_git, operation):
    g = auto_git("topic")
    g.git(g.repo, "checkout", "-q", "trunk")
    _commit(g, "trunk", "shared.txt")
    g.git(g.repo, "checkout", "-q", "topic")
    _commit(g, "topic", "shared.txt")
    subprocess.run(["git", operation, "trunk"], cwd=g.repo, env=g.env, capture_output=True)
    (g.repo / "shared.txt").write_text("resolved\n")
    before = g.git(g.repo, "status", "--porcelain")
    out = g.finish(files="session.txt shared.txt")
    assert "Skipping auto-git (a merge or similar step is not finished" in out, out
    assert g.git(g.repo, "status", "--porcelain") == before, "nothing may be staged"
    assert g.local_log() == ["topic", "start"] and g.remote_log() == ["start"]


def test_auto_git_commits_only_the_listed_files(auto_git):
    g = auto_git("topic")
    (g.repo / "private.txt").write_text("staged earlier\n")
    g.git(g.repo, "add", "private.txt")
    g.finish()
    assert g.git(g.remote, "ls-tree", "--name-only", "refs/heads/topic").split() == ["notes.txt", "session.txt", "shared.txt"]
    assert g.git(g.repo, "status", "--porcelain") == "A  private.txt"


def test_auto_git_commits_a_deleted_file(auto_git):
    g = auto_git("topic")
    (g.repo / "notes.txt").unlink()
    g.finish(files="session.txt notes.txt")
    assert g.git(g.remote, "ls-tree", "--name-only", "refs/heads/topic").split() == ["session.txt", "shared.txt"]


def test_auto_git_does_not_push_when_the_commit_fails(auto_git):
    g = auto_git("topic")
    g.git(g.repo, "commit", "-q", "--allow-empty", "-m", "earlier, not pushed")
    hook = g.repo / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    assert "Nothing was pushed" in g.finish()
    assert g.remote_log() == ["start"]


def test_auto_git_never_forces_a_branch_whose_name_starts_with_plus(auto_git):
    """`git push origin +topic` means: force-push topic."""
    g = auto_git("+topic")
    g.git(g.repo, "push", "-q", "origin", "HEAD:refs/heads/topic")
    g.finish()
    assert g.remote_log() == ["session work", "start"]
    assert g.git(g.remote, "log", "--format=%s", "refs/heads/topic") == "start"
