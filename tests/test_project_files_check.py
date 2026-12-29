"""project_files_check.py: the report-only checker behind /craft:finish.

Each test plants one fault in a scratch repo and expects it to be reported; the
clean-repo tests expect no output at all.
"""
import os
import re
import subprocess
import sys
import time

import pytest

CRAFT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(CRAFT, "skills", "workflow", "adhd-workflow")
SCRIPT = os.path.join(SKILL, "scripts", "project_files_check.py")
DONE = os.path.join(SKILL, "references", "done.md")


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "proj"
    root.mkdir()
    _git(root, "init", "-q")
    return root


def _env(root, extra=None):
    return {
        "PATH": os.environ["PATH"], "HOME": str(root.parent / "home"),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
        **(extra or {}),
    }


def _git(root, *args, env=None):
    subprocess.run(["git", *args], cwd=root, env=_env(root, env), check=True,
                   capture_output=True, text=True)


def _write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _commit(root, message="work", env=None):
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "--allow-empty", "-m", message, env=env)


def _check(root, *sections, env=None, cwd=None):
    r = subprocess.run([sys.executable, SCRIPT, *sections], cwd=cwd or root,
                       env=_env(root, env), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert r.stderr == ""
    return r.stdout


def _memory(root, files, base=None):
    base = base or root.parent / "home" / ".claude"
    folder = base / "projects" / re.sub(r"[^a-zA-Z0-9]", "-", os.path.realpath(root)) / "memory"
    folder.mkdir(parents=True)
    _write(folder, files)
    return folder


def _note(name, description, kind="feedback"):
    return f"---\nname: {name}\ndescription: {description}\nmetadata:\n  type: {kind}\n---\n\nBody.\n"


# ── nothing to say ───────────────────────────────────────────────────────────

def test_silent_when_no_file_exists(repo):
    assert _check(repo) == ""


def test_silent_outside_git(tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    (plain / "CLAUDE.md").write_text("See [x](missing.md)\n")
    assert "missing.md" in _check(plain)
    (plain / "CLAUDE.md").write_text("Fine.\n")
    assert _check(plain) == ""


def test_clean_repo_is_silent_and_unchanged(repo):
    files = {
        "package.json": '{"version": "1.2.3", "scripts": {"build": "x"}}',
        "Makefile": "test:\n\ttrue\n",
        "scripts/run.sh": "true\n",
        "docs/guide.md": "# Guide\n",
        "CLAUDE.md": (
            "**Current Version:** v1.2.3\n\n[guide](docs/guide.md#top) "
            "[web](https://example.com/x.md) [top](#x)\n\n"
            "Run `scripts/run.sh`, `make test`, `npm run build`.\n"
        ),
        "AGENTS.md": "**Current Version:** v1.2.3\n",
        ".STATUS": "version: 1.2.3\n",
        "ROADMAP.md": "| v1.2.3 | shipped |\n\n- [x] Done thing\n- [ ] Something else entirely\n",
    }
    _write(repo, files)
    _commit(repo)
    _git(repo, "tag", "v1.2.3")
    _memory(repo, {"MEMORY.md": "- [A](a.md) - hook\n", "a.md": _note("a", "one fact")})
    assert _check(repo) == ""
    assert {n: (repo / n).read_text() for n in files} == files


# ── CLAUDE.md and AGENTS.md ──────────────────────────────────────────────────

@pytest.mark.parametrize("name", ["CLAUDE.md", "AGENTS.md", ".claude/CLAUDE.md"])
def test_dead_link(repo, name):
    _write(repo, {name: "one\n\nSee [guide](docs/gone.md).\n"})
    out = _check(repo, "instructions")
    assert f"{name}:3: link target missing: docs/gone.md" in out


def test_link_resolves_from_the_folder_of_the_file(repo):
    _write(repo, {".claude/CLAUDE.md": "[a](../a.md) [b](a%20b.md) [c](<c d.md>)\n",
                  "a.md": "", ".claude/a b.md": "", ".claude/c d.md": ""})
    assert _check(repo, "instructions") == ""


def test_links_in_code_and_comments_are_examples(repo):
    _write(repo, {"CLAUDE.md": "```\n[a](gone.md)\n```\n`[b](gone.md)`\n<!-- [c](gone.md)\n -->\n"})
    assert _check(repo, "instructions") == ""


def test_missing_path_and_a_file_of_the_same_name(repo):
    _write(repo, {"scripts/keep.sh": "", "tools/moved.sh": "",
                  "CLAUDE.md": "Run `scripts/moved.sh` and `scripts/gone.sh:12`.\n"})
    _commit(repo)
    out = _check(repo, "instructions")
    assert "CLAUDE.md:1: path missing: scripts/moved.sh (same name: tools/moved.sh)" in out
    assert "CLAUDE.md:1: path missing: scripts/gone.sh\n" in out


def test_things_that_only_look_like_paths(repo):
    """Placeholders, globs, branch names, home paths and git-ignored output."""
    _write(repo, {"scripts/a.sh": "", ".gitignore": "scripts/out/\n",
                  "CLAUDE.md": "`scripts/<name>.sh` `scripts/*.py` `feature/x` `~/scripts/b` "
                               "`scripts/out/log.txt` `owner/repo` `scripts/$X` `scripts/a.sh --fix`\n"})
    _commit(repo)
    assert _check(repo, "instructions") == ""


@pytest.mark.parametrize("manifest,text", [
    ("package.json", '{"version": "2.0.0"}'),
    (".claude-plugin/plugin.json", '{"version": "2.0.0"}'),
    ("pyproject.toml", '[tool.x]\nversion = "9.9.9"\n[project]\nname = "p"\nversion = "2.0.0"\n'),
    ("DESCRIPTION", "Package: p\nVersion: 2.0.0\n"),
])
def test_wrong_version(repo, manifest, text):
    _write(repo, {manifest: text, "CLAUDE.md": "**Current Version:** v1.9.0\n"})
    assert f"CLAUDE.md:1: version 1.9.0, but {manifest} says 2.0.0" in _check(repo, "instructions")


def test_r_development_version(repo):
    _write(repo, {"DESCRIPTION": "Version: 2.0.0.9000\n", "CLAUDE.md": "Version: 2.0.0.9000\n"})
    assert _check(repo, "instructions") == ""


def test_other_version_mentions_are_not_claims(repo):
    _write(repo, {"package.json": '{"version": "2.0.0"}',
                  "CLAUDE.md": "Changed in v1.0.0. Needs Python version 3.9.1.\n"})
    assert _check(repo, "instructions") == ""


def test_commands_that_do_not_exist(repo):
    _write(repo, {"package.json": '{"scripts": {"build": "x"}}', "Makefile": "test lint: dep\n\ttrue\n",
                  "CLAUDE.md": "`npm run gone` `make lint`\n\n```bash\nmake nope  # x\nnpm run build\n```\n"})
    out = _check(repo, "instructions")
    assert "CLAUDE.md:1: npm script missing: gone" in out
    assert "CLAUDE.md:4: make target missing: nope" in out
    assert len(out.splitlines()) == 2


def test_make_is_not_judged_without_a_readable_makefile(repo):
    """No Makefile, or one that includes others: the targets are not known."""
    _write(repo, {"CLAUDE.md": "`make x`, and make sure it works\n"})
    assert _check(repo, "instructions") == ""
    _write(repo, {"Makefile": "include other.mk\n"})
    assert _check(repo, "instructions") == ""


def test_claude_and_agents_contradict(repo):
    _write(repo, {"CLAUDE.md": "**Current Version:** v1.0.0, **48 commands**\n",
                  "AGENTS.md": "**Current Version:** v1.1.0, 41 commands, 3 skills\n"})
    out = _check(repo, "instructions")
    assert "CLAUDE.md and AGENTS.md differ: version 1.0.0 against 1.1.0" in out
    assert "CLAUDE.md and AGENTS.md differ: 48 commands against 41 commands" in out
    assert "skills" not in out


def test_linked_agents_file_is_checked_once(repo):
    _write(repo, {"CLAUDE.md": "[x](gone.md)\n"})
    (repo / "AGENTS.md").symlink_to("CLAUDE.md")
    assert _check(repo, "instructions").count("gone.md") == 1


def test_file_linked_from_outside_the_repo_is_left_alone(repo):
    outside = repo.parent / "global.md"
    outside.write_text("[x](gone.md)\n")
    (repo / "CLAUDE.md").symlink_to(outside)
    assert _check(repo, "instructions") == ""


# ── memory ───────────────────────────────────────────────────────────────────

def test_memory_faults(repo):
    folder = _memory(repo, {
        "MEMORY.md": "- [A](a.md) - x\n- [Ghost](ghost.md) - x\n- [Old](old.md) - x\n- [Bad](bad.md) - x\n- [Older](older.md) - x\n",
        "a.md": _note("a", "always push the branch after a commit"),
        "b.md": _note("b", "always push the branch after a commit"),
        "old.md": _note("old", "a project fact", kind="project"),
        "bad.md": "no frontmatter\n",
        "older.md": _note("older", "another thing", kind="project"),
    })
    os.utime(folder / "old.md", (1, 1))
    os.utime(folder / "older.md", (1, 1))
    out = _check(repo, "memory")
    assert f"memory folder: {folder}" in out
    assert "memory: not in the index: b.md" in out
    assert "memory: index entry without a file: ghost.md" in out
    assert "memory: bad.md lacks name, description, type" in out
    assert "memory: may be stale (project, over 90 days): old.md, older.md" in out
    assert "memory: possible duplicates: a.md, b.md" in out


def test_archived_notes_count_as_indexed(repo):
    _memory(repo, {"MEMORY.md": "- [A](a.md) - x\n\n> Older: [ARCHIVE-old.md](ARCHIVE-old.md)\n",
                   "ARCHIVE-old.md": "- [B](b.md) - x\n- [G](ghost.md) - x\n",
                   "a.md": _note("a", "one"), "b.md": _note("b", "two")})
    out = _check(repo, "memory")
    assert "b.md" not in out and "ARCHIVE-old.md lacks" not in out
    assert "index entry without a file: ghost.md" in out


def test_memory_follows_the_active_profile(repo):
    profile = repo.parent / "profile"
    _memory(repo, {"MEMORY.md": "- [G](ghost.md) - x\n"}, base=profile)
    assert _check(repo, "memory") == ""
    assert "ghost.md" in _check(repo, "memory", env={"CLAUDE_CONFIG_DIR": str(profile)})


def test_memory_never_picks_a_similarly_named_project(repo):
    other = repo.parent / "proj-wt"
    other.mkdir()
    _memory(other, {"MEMORY.md": "- [G](ghost.md) - x\n"})
    assert _check(repo, "memory") == ""


# ── .STATUS and roadmap ──────────────────────────────────────────────────────

def test_status_version(repo):
    _write(repo, {"package.json": '{"version": "2.0.0"}',
                  ".STATUS": "version: 1.0.0\n\nv0.1.0 shipped\n"})
    assert ".STATUS:1: version 1.0.0, but package.json says 2.0.0" in _check(repo, "status")


@pytest.mark.parametrize("name", ["ROADMAP.md", "docs/ROADMAP.md", "docs/specs/ROADMAP.md"])
def test_roadmap_lacks_the_shipped_version(repo, name):
    _write(repo, {name: "| v1.0.0 | shipped |\n"})
    _commit(repo)
    _git(repo, "tag", "v1.0.0")
    _git(repo, "tag", "v1.10.0")
    _git(repo, "tag", "v1.9.0")
    assert f"{name}: released version 1.10.0 is not mentioned" in _check(repo, "roadmap")


def test_roadmap_without_versions_is_not_asked_for_one(repo):
    _write(repo, {"ROADMAP.md": "- [ ] Build an importer\n"})
    _commit(repo)
    _git(repo, "tag", "v1.0.0")
    assert _check(repo, "roadmap") == ""


def test_roadmap_item_finished_this_session(repo):
    _write(repo, {"ROADMAP.md": "- [ ] Add citation export to the parser\n- [ ] Deepen the graph view\n"})
    _commit(repo, "docs: roadmap")
    _commit(repo, "feat(parser): add citation export")
    out = _check(repo, "roadmap")
    assert "ROADMAP.md:1: may be finished: Add citation export to the parser" in out
    assert "feat(parser): add citation export" in out
    assert "graph" not in out


def test_old_commits_do_not_count_as_this_session(repo):
    _write(repo, {"ROADMAP.md": "- [ ] Add citation export to the parser\n"})
    old = {"GIT_AUTHOR_DATE": "2020-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2020-01-01T00:00:00Z"}
    _commit(repo, "feat(parser): add citation export", env=old)
    assert _check(repo, "roadmap") == ""


# ── review findings: false alarms and slow input ──────────────────────────────

def test_history_and_other_products_are_not_version_claims(repo):
    _write(repo, {"package.json": '{"version": "2.1.0"}',
                  "CLAUDE.md": "## Version 1.2.0 (2025-01-01)\n## Version: 1.3.0 (2025-02-01)\n"
                               "Version 3.9 or newer of Python\n"})
    assert _check(repo, "instructions") == ""


@pytest.mark.parametrize("line", ["Version: 1.0.0", "**Version**: v1.0.0", "| Version | 1.0.0 |",
                                  "- **Current Version:** v1.0.0", "Current version 1.0.0"])
def test_version_claims(repo, line):
    _write(repo, {"package.json": '{"version": "2.1.0"}', "CLAUDE.md": line + "\n"})
    assert "version 1.0.0, but" in _check(repo, "instructions")


def test_dynamic_version_is_not_guessed_from_another_manifest(repo):
    _write(repo, {"pyproject.toml": '[project]\nname = "p"\ndynamic = [\n  "version",\n]\n',
                  "package.json": '{"version": "1.0.0"}', "CLAUDE.md": "Version: 3.4.1\n"})
    assert _check(repo, "instructions") == ""


def test_short_version_equals_the_one_with_zero(repo):
    _write(repo, {"package.json": '{"version": "2.1.0"}', "CLAUDE.md": "Version: 2.1\n",
                  "ROADMAP.md": "| v2.0 | shipped |\n| v2.1 | shipped |\n"})
    _commit(repo)
    _git(repo, "tag", "v2.0.0")
    _git(repo, "tag", "v2.1.0")
    assert _check(repo) == ""
    _write(repo, {"ROADMAP.md": "| v2.0 | shipped |\n| v2.1.1 | planned |\n"})
    assert "released version 2.1.0 is not mentioned" in _check(repo, "roadmap")


def test_linked_worktree_uses_the_memory_of_the_main_checkout(repo):
    _commit(repo)
    _memory(repo, {"MEMORY.md": "- [G](ghost.md) - x\n"})
    tree = repo.parent / "tree"
    _git(repo, "worktree", "add", "-q", str(tree))
    assert "ghost.md" in _check(tree, "memory")


def test_main_checkout_memory_wins_over_a_leftover_folder(repo):
    """An old per-worktree or per-subfolder memory folder must not hide the real one."""
    _commit(repo)
    _memory(repo, {"MEMORY.md": "- [G](ghost.md) - x\n"})
    tree = repo.parent / "tree"
    _git(repo, "worktree", "add", "-q", str(tree))
    (repo / "sub").mkdir()
    for place in (tree, repo / "sub"):
        _memory(place, {"MEMORY.md": "- [L](leftover.md) - x\n"}, base=repo.parent / "home" / ".claude")
        out = _check(place, "memory", env={"HOME": str(repo.parent / "home")})
        assert "ghost.md" in out and "leftover.md" not in out, place


def test_index_links_in_other_spellings(repo):
    _memory(repo, {"MEMORY.md": "- [A](./a.md) - x\n- [B](b.md \"t\") - x\n- [C](<c.md>) - x\n",
                   **{f"{n}.md": _note(n, n) for n in "abc"}})
    assert _check(repo, "memory") == ""


def test_commands_after_cd_run_elsewhere(repo):
    _write(repo, {"package.json": '{"scripts": {"build": "x"}}',
                  "CLAUDE.md": "```bash\ncd web\nnpm run dev\n```\n\n```bash\nnpm run gone\n```\n"})
    assert _check(repo, "instructions") == "CLAUDE.md:7: npm script missing: gone\n"


def test_branches_and_placeholders_are_not_paths(repo):
    _write(repo, {"docs/a.md": "", "CLAUDE.md": "`docs/update-readme` `docs/WHATS-vX.Y.Z.md` "
                                                "`docs/SPEC-YYYY-MM-DD.md` `docs/gone/`\n"})
    assert _check(repo, "instructions") == "CLAUDE.md:1: path missing: docs/gone/\n"


def test_long_lines_are_fast(repo):
    _write(repo, {"CLAUDE.md": "](a" * 30000 + "\n" + "1" * 40000 + "\n"})
    start = time.monotonic()
    _check(repo, "instructions")
    assert time.monotonic() - start < 10


# ── switches and robustness ──────────────────────────────────────────────────

def test_skip_switches(repo):
    _write(repo, {"CLAUDE.md": "[x](gone.md)\n"})
    _memory(repo, {"MEMORY.md": "- [G](ghost.md) - x\n"})
    assert _check(repo, env={"SKIP_PROJECT_FILES_CHECK": "1"}) == ""
    out = _check(repo, env={"SKIP_CLAUDE_MD_SYNC": "1"})
    assert "gone.md" not in out and "ghost.md" in out
    out = _check(repo, env={"SKIP_MEMORY_OPTIMIZE": "1"})
    assert "gone.md" in out and "ghost.md" not in out


def test_unknown_section_is_an_error(repo):
    r = subprocess.run([sys.executable, SCRIPT, "nope"], cwd=repo, env=_env(repo),
                       capture_output=True, text=True)
    assert r.returncode == 2 and "nope" in r.stderr


def test_runs_from_a_subfolder(repo):
    _write(repo, {"CLAUDE.md": "[x](gone.md)\n", "sub/a": ""})
    assert "CLAUDE.md:1:" in _check(repo, "instructions", cwd=repo / "sub")


def test_broken_files_do_not_crash(repo):
    _write(repo, {"package.json": "{broken", "CLAUDE.md": "**Current Version:** v1.0.0 `npm run x`\n"})
    (repo / "AGENTS.md").write_bytes(b"\xff\xfe [x](gone.md)\n")
    (repo / ".STATUS").mkdir()
    out = _check(repo)
    assert "AGENTS.md:1: link target missing: gone.md" in out


# ── the procedure uses it ────────────────────────────────────────────────────

def _section(heading):
    body = open(DONE, encoding="utf-8").read()
    start = body.index(f"### {heading}")
    end = body.find("\n### Step ", start + 1)
    return body[start:] if end == -1 else body[start:end]


@pytest.mark.parametrize("step,args", [
    ("Step 1.7:", "instructions"), ("Step 1.8:", "status roadmap"), ("Step 1.12:", "memory"),
])
def test_finish_step_runs_the_checker(repo, step, args):
    block = next(b for b in re.findall(r"```bash\n(.*?)```", _section(step), flags=re.S)
                 if "project_files_check.py" in b)
    assert f"project_files_check.py\" {args}" in block
    _write(repo, {"CLAUDE.md": "[x](gone.md)\n", "package.json": '{"version": "2.0.0"}',
                  ".STATUS": "version: 1.0.0\n"})
    _memory(repo, {"MEMORY.md": "- [G](ghost.md) - x\n"})
    r = subprocess.run(["bash", "-c", block], cwd=repo,
                       env=_env(repo, {"FINISH_DIR": SKILL}), capture_output=True, text=True)
    want = {"instructions": "gone.md", "status roadmap": "1.0.0", "memory": "ghost.md"}[args]
    assert want in r.stdout, r.stdout + r.stderr


def test_finish_says_so_when_the_checker_is_missing(repo):
    block = next(b for b in re.findall(r"```bash\n(.*?)```", _section("Step 1.7:"), flags=re.S)
                 if "project_files_check.py" in b)
    r = subprocess.run(["bash", "-c", block], cwd=repo,
                       env=_env(repo, {"FINISH_DIR": "/nonexistent"}), capture_output=True, text=True)
    assert r.returncode == 0 and "by hand" in r.stdout
