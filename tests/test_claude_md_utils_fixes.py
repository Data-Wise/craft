"""Regression tests for the CLAUDE.md template populator and fixer."""

import json
import sys
from pathlib import Path

import pytest

PLUGIN_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(PLUGIN_DIR))

from utils.claude_md_detector import CLAUDEMDDetector  # noqa: E402
from utils.claude_md_fixer import CLAUDEMDFixer  # noqa: E402
from utils.claude_md_sync import CLAUDEMDSync, Issue, Severity  # noqa: E402
from utils.claude_md_template_populator import (  # noqa: E402
    TemplatePopulator,
    get_unpopulated_variables,
    populate_template,
)

pytestmark = pytest.mark.unit

TEMPLATES = PLUGIN_DIR / "templates" / "claude-md"


def _make_plugin(path, **manifest):
    (path / ".claude-plugin").mkdir()
    data = {"name": "demo", "version": "1.0.0", "description": "Demo", **manifest}
    (path / ".claude-plugin" / "plugin.json").write_text(json.dumps(data))
    (path / "commands").mkdir()
    (path / "commands" / "check.md").write_text("# check\n")
    (path / "tests").mkdir()
    (path / "tests" / "test_one.py").write_text("def test_a():\n    pass\n")
    (path / "tests" / "test_two.py").write_text("def test_b():\n    pass\n")


def _make_course(path):
    (path / "_quarto.yml").write_text('title: "Regression"\n')
    (path / "course.yml").write_text("course_code: STAT 440\n")


def test_detected_teaching_type_gets_teaching_variables(tmp_path):
    _make_course(tmp_path)
    detected = CLAUDEMDDetector(tmp_path).detect().type
    assert detected == "teaching-site"

    variables = TemplatePopulator(tmp_path, detected).populate_all()

    assert variables["course_name"] == "Regression"


def test_string_repository_is_accepted(tmp_path):
    _make_plugin(tmp_path, repository="https://github.com/acme/demo")

    variables = TemplatePopulator(tmp_path, "plugin").populate_all()

    assert variables["repo_url"] == "https://github.com/acme/demo"


def test_test_count_is_the_number_of_test_files(tmp_path):
    _make_plugin(tmp_path)

    variables = TemplatePopulator(tmp_path, "plugin").populate_all()

    assert variables["test_count"] == 2
    assert variables["test_count"] == CLAUDEMDDetector(tmp_path).detect().test_count


@pytest.mark.parametrize("key", ["docs_percent", "coverage", "release_date"])
def test_unmeasured_plugin_values_are_left_for_the_user(tmp_path, key):
    _make_plugin(tmp_path)

    assert key not in TemplatePopulator(tmp_path, "plugin").populate_all()


@pytest.mark.parametrize("key", ["current_week", "progress", "next_task"])
def test_unmeasured_course_values_are_left_for_the_user(tmp_path, key):
    _make_course(tmp_path)
    variables = TemplatePopulator(tmp_path, "teaching").populate_all()
    content = populate_template((TEMPLATES / "teaching-template.md").read_text(), variables)

    assert key not in variables
    assert key in get_unpopulated_variables(content)


def test_plugin_template_uses_the_generated_tables(tmp_path):
    _make_plugin(tmp_path)
    variables = TemplatePopulator(tmp_path, "plugin").populate_all()
    content = populate_template((TEMPLATES / "plugin-template.md").read_text(), variables)

    assert "_placeholder" not in content
    assert "| Check | `/demo:check` |" in content
    assert "| `commands/` | Command definitions |" in content


def test_command_table_names_the_nested_command(tmp_path):
    _make_plugin(tmp_path)
    (tmp_path / "commands" / "docs").mkdir()
    (tmp_path / "commands" / "docs" / "check.md").write_text("# docs check\n")
    (tmp_path / "commands" / "site").mkdir()
    (tmp_path / "commands" / "site" / "build.md").write_text("# site build\n")

    table = TemplatePopulator(tmp_path, "plugin").populate_all()["command_table"]

    assert "`/demo:check`" in table
    assert "`/demo:site:build`" in table


def test_empty_command_table_adds_no_second_header(tmp_path):
    _make_plugin(tmp_path)
    (tmp_path / "commands" / "check.md").unlink()
    variables = TemplatePopulator(tmp_path, "plugin").populate_all()
    content = populate_template((TEMPLATES / "plugin-template.md").read_text(), variables)

    assert content.count("| Task | Command |") == 1


def test_two_stale_commands_on_one_line_are_both_fixed(tmp_path):
    _make_plugin(tmp_path)
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text("# demo\n\n- `/craft:gone-a` then `/craft:gone-b`\n- keep me\n")

    results = CLAUDEMDFixer(claude_md).fix_all(scope="errors")

    stale = [r for r in results if r.issue.category == "stale_command"]
    assert len(stale) == 2
    assert all(r.success for r in stale)
    assert sum(r.lines_changed for r in stale) == 1
    assert "gone" not in claude_md.read_text()
    assert "keep me" in claude_md.read_text()


def test_sync_reports_both_stale_commands_on_one_line_as_fixed(tmp_path):
    _make_plugin(tmp_path)
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text("# demo\n\n- `/craft:gone-a` then `/craft:gone-b`\n- keep me\n")
    sync = CLAUDEMDSync(claude_md)

    results = [
        sync._fix_stale_command(Issue(Severity.ERROR, "stale_command", f"Stale: {name}"), False)
        for name in ("/craft:gone-a", "/craft:gone-b")
    ]

    assert [r.success for r in results] == [True, True]
    assert sum(r.lines_changed for r in results) == 1
    assert "keep me" in sync.content
