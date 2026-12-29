"""Regression tests for small script and workflow bugs found by the website audit."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
SPEC = ROOT / "tests" / "fixtures" / "dependency-spec.md"


def run(cmd, cwd, home, **env):
    clean = {k: v for k, v in os.environ.items() if not k.startswith(("SURFACES_", "CRAFT_"))}
    return subprocess.run(
        [str(c) for c in cmd], cwd=cwd, text=True, capture_output=True, timeout=60,
        stdin=subprocess.DEVNULL,
        # HOME moves the per-user site-packages, so point at PyYAML directly.
        env={**clean, "HOME": str(home), "PYTHONPATH": str(Path(yaml.__file__).parent.parent), **env},
    )


# --- release-watch.py: the auto-fix patch must apply -------------------------

def test_autofix_patch_applies_with_git(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("rw_patch", SCRIPTS / "release-watch.py")
    rw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rw)
    monkeypatch.setattr(rw, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(rw, "PATCH_FILE", tmp_path / "cache" / "fix.patch")
    assert rw.generate_patch(
        [{"keywords": ["model", "added"], "raw_line": "Added claude-opus-9-1 and claude-haiku-9.2"}], {}
    )

    copy = tmp_path / "repo" / "scripts" / "release-watch.py"
    copy.parent.mkdir(parents=True)
    shutil.copy(SCRIPTS / "release-watch.py", copy)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path / "repo", check=True)
    result = run(["git", "apply", rw.PATCH_FILE], tmp_path / "repo", tmp_path)
    assert result.returncode == 0, result.stderr

    spec = importlib.util.spec_from_file_location("rw_patched", copy)
    patched = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(patched)
    assert set(patched.MODEL_PATTERNS) - set(rw.MODEL_PATTERNS) == {r"claude-opus-9-1", r"claude-haiku-9\.2"}
    assert patched.MODEL_PATTERNS[-1] == rw.MODEL_PATTERNS[-1]


# --- repair-tools.sh ---------------------------------------------------------

@pytest.fixture
def repair(tmp_path):
    scripts = tmp_path / "scripts"
    shutil.copytree(SCRIPTS, scripts)

    def _run(*args, spec=SPEC, **env):
        return run(["bash", scripts / "repair-tools.sh", *args], tmp_path, tmp_path,
                   CRAFT_DEMO_SPEC=str(spec), **env)
    return _run


def test_repair_detect_lists_candidate_without_all_clear(repair):
    result = repair("detect", "vhs")
    assert result.returncode == 0, result.stderr
    assert "not_installed" in result.stdout
    assert "No repair candidates" not in result.stdout


def test_repair_detect_still_reports_all_clear(repair):
    result = repair("detect", "asciinema")
    assert result.returncode == 0, result.stderr
    assert "No repair candidates found" in result.stdout


@pytest.mark.parametrize("command", ["detect", "repair-all"])
def test_repair_missing_spec_is_an_error(repair, tmp_path, command):
    result = repair(command, "vhs", spec=tmp_path / "missing.md")
    assert result.returncode == 3
    assert "dependency spec not found" in result.stderr
    assert "No repair candidates" not in result.stdout


@pytest.mark.parametrize("flags", [["--auto-confirm"], ["--auto-confirm", "--json"]])
def test_repair_all_reports_failure(repair, flags):
    # The fixture tool has no install method, so its repair always fails.
    result = repair("repair-all", "vhs", *flags)
    assert result.returncode == 2, result.stdout + result.stderr
    if "--json" not in flags:
        assert "Failed: 1" in result.stdout


def test_repair_all_counts_every_success(repair, tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "brew").write_text("#!/bin/sh\nexit 0\n")
    (bin_dir / "brew").chmod(0o755)
    spec = tmp_path / "two.md"
    spec.write_text(
        "---\ndependencies:\n"
        "  craft-missing-one: {methods: [vhs], install: {brew: one}}\n"
        "  craft-missing-two: {methods: [vhs], install: {brew: two}}\n---\n"
    )
    result = repair("repair-all", "vhs", "--auto-confirm", spec=spec,
                    PATH=f"{bin_dir}:{os.environ['PATH']}")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Successful: 2" in result.stdout


# --- verify-surfaces.sh ------------------------------------------------------

@pytest.fixture
def surfaces(tmp_path):
    repo = tmp_path / "repo"
    (repo / ".claude-plugin").mkdir(parents=True)
    (repo / ".claude-plugin" / "plugin.json").write_text('{"name": "craft", "version": "2.0.0"}')
    (repo / ".claude-plugin" / "marketplace.json").write_text(
        '{"plugins": [{"name": "craft", "version": "2.0.0"}]}')
    formula = tmp_path / "craft.rb"
    formula.write_text('url "https://example.test/archive/refs/tags/v2.0.0.tar.gz"\n')
    plugins = tmp_path / ".claude" / "plugins"
    plugins.mkdir(parents=True)
    store = plugins / "installed_plugins.json"
    store.write_text('{"plugins": {"craft@local-plugins": [{"version": "2.0.0"}]}}')

    def _run(*args, **env):
        base = {
            "SURFACES_GIT_TAG": "v2.0.0", "SURFACES_TAP_FORMULA": str(formula),
            "SURFACES_BREW_VERSION": "2.0.0", "SURFACES_GH_RELEASE_VERSION": "2.0.0",
            "SURFACES_DOCS_SITE_VERSION": "2.0.0", "SURFACES_COWORK_STORE": "/nonexistent",
        }
        return run(["bash", SCRIPTS / "verify-surfaces.sh", *args], repo, tmp_path, **{**base, **env})
    _run.store = store
    _run.formula = formula
    _run.repo = repo
    _run.settings = tmp_path / ".claude" / "settings.json"
    return _run


def states(result):
    data = json.loads(result.stdout)
    return {leg["surface"]: (leg["version"], leg["state"]) for leg in data["legs"]}


def test_installed_copies_warn_but_do_not_block(surfaces):
    surfaces.store.write_text('{"plugins": {"craft@data-wise": [{"version": "1.9.0"}]}}')
    result = surfaces("--json", SURFACES_BREW_VERSION="1.9.0")  # version-sync: ignore
    assert result.returncode == 0, result.stdout
    assert states(result)["brew-installed"] == ("1.9.0", "warn")
    assert states(result)["Code-registered"] == ("1.9.0", "warn")

    text = surfaces("--write-status", SURFACES_BREW_VERSION="1.9.0")  # version-sync: ignore
    assert text.returncode == 0
    assert text.stdout.count("MISMATCH (warn only)") == 2
    # The .STATUS matrix still shows that the installed copy is behind.
    assert "| 1.9.0 | manual | 2.0.0 | yes |" in (surfaces.repo / ".STATUS").read_text()


@pytest.mark.parametrize("leg", ["git tag", "marketplace", "tap formula", "aggregator"])
def test_release_surfaces_still_block(surfaces, tmp_path, leg):
    env = {}
    stale = '{"plugins": [{"name": "craft", "version": "1.9.0"}]}'
    if leg == "git tag":
        env["SURFACES_GIT_TAG"] = "v1.9.0"
    elif leg == "marketplace":
        (surfaces.repo / ".claude-plugin" / "marketplace.json").write_text(stale)
    elif leg == "tap formula":
        surfaces.formula.write_text('url "https://example.test/archive/refs/tags/v1.9.0.tar.gz"\n')
    else:
        (tmp_path / "agg.json").write_text(stale)
        env["SURFACES_AGGREGATOR_FILE"] = str(tmp_path / "agg.json")
    result = surfaces("--json", **env)
    assert result.returncode == 1
    assert states(result)[leg] == ("1.9.0", "mismatch")


@pytest.mark.parametrize("enabled, expected", [
    ({"craft@data-wise": True, "craft@local-plugins": False}, "2.0.0"),
    ({"craft@local-plugins": True}, "1.0.0"),
    ({}, "2.0.0"),
])
def test_code_registered_prefers_the_enabled_entry(surfaces, enabled, expected):
    surfaces.store.write_text(json.dumps({"plugins": {
        "craft@local-plugins": [{"version": "1.0.0"}],
        "craft@data-wise": [{"version": "2.0.0"}],
    }}))
    surfaces.settings.write_text(json.dumps({"enabledPlugins": enabled}))
    assert states(surfaces("--json"))["Code-registered"][0] == expected


def test_desktop_is_info_like_the_registry(surfaces):
    registry = json.loads((SCRIPTS / "surfaces" / "registry.json").read_text())
    gate = next(s["gate"] for s in registry["surfaces"] if s["name"] == "desktop-ext")
    assert json.loads(surfaces("--json").stdout)["desktop"] == gate.lower()


# --- homebrew-release.yml: never hash an error page --------------------------

def hash_step(tmp_path, payload, curl_exit=0):
    workflow = yaml.safe_load((ROOT / ".github/workflows/homebrew-release.yml").read_text())
    step = next(s for s in workflow["jobs"]["prepare"]["steps"] if s.get("id") == "release")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "curl").write_text(
        '#!/bin/bash\nout=""\n'
        'while [ $# -gt 0 ]; do [ "$1" = "-o" ] && out="$2"; shift; done\n'
        f'if [ -n "$out" ]; then cat "{payload}" > "$out"; else cat "{payload}"; fi\n'
        f"exit {curl_exit}\n")
    (bin_dir / "curl").chmod(0o755)
    if not shutil.which("sha256sum"):
        (bin_dir / "sha256sum").write_text('#!/bin/sh\nexec shasum -a 256 "$@"\n')
        (bin_dir / "sha256sum").chmod(0o755)
    output = tmp_path / "output"
    output.touch()
    result = run(["bash", "-e", "-c", step["run"]], tmp_path, tmp_path,
                 PATH=f"{bin_dir}:{os.environ['PATH']}", EVENT_NAME="workflow_dispatch",
                 INPUT_VERSION="2.0.0", GITHUB_OUTPUT=str(output), RUNNER_TEMP=str(tmp_path))  # version-sync: ignore
    return result, output.read_text()


@pytest.mark.parametrize("curl_exit", [0, 22])
def test_homebrew_workflow_rejects_error_page(tmp_path, curl_exit):
    page = tmp_path / "page.html"
    page.write_text("<html>404</html>")
    result, output = hash_step(tmp_path, page, curl_exit)
    assert result.returncode != 0
    assert "sha256=" not in output


def test_homebrew_workflow_hashes_the_tarball(tmp_path):
    import hashlib
    archive = tmp_path / "served.tar.gz"  # not the workflow's own download path
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(SPEC, arcname="craft-2.0.0/spec.md")
    expected = hashlib.sha256(archive.read_bytes()).hexdigest()
    result, output = hash_step(tmp_path, archive)
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"sha256={expected}\n" in output


@pytest.mark.parametrize("old_version, keeps_revision", [("1.9.0", False), ("2.0.0", True)])
def test_homebrew_workflow_drops_revision_on_a_new_version(tmp_path, old_version, keeps_revision):
    workflow = yaml.safe_load((ROOT / ".github/workflows/homebrew-release.yml").read_text())
    steps = workflow["jobs"]["update-homebrew"]["steps"]
    script = next(s["run"] for s in steps if "generator/manifest.json" in s.get("run", "") and "<<'PY'" in s["run"])
    code = script.split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
    manifest = tmp_path / "generator" / "manifest.json"
    manifest.parent.mkdir()
    manifest.write_text(json.dumps({"formulas": {"craft": {"version": old_version, "revision": 3}}}))
    result = run([sys.executable, "-c", code], tmp_path, tmp_path,
                 VERSION="2.0.0", SHA256="0" * 64, CMD_COUNT="48")  # version-sync: ignore
    assert result.returncode == 0, result.stderr
    craft = json.loads(manifest.read_text())["formulas"]["craft"]
    assert craft["version"] == "2.0.0"
    assert ("revision" in craft) is keeps_revision
