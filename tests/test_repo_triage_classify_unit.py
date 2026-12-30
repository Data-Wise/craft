#!/usr/bin/env python3
"""Unit tests for utils/repo_triage_classify.py — the repo-triage skill's
issue-triage step (Phase 1 of ORCHESTRATE-repo-triage.md).

The core assertion (GRILL Decision 9 / Acceptance Criterion 2: "Issue
triage reuses classify_issue() directly -- no parallel classifier") is
mechanical, not aspirational: this loads the classify_issue() source both
the way tests/test_issue_check_unit.py does AND the way
utils/repo_triage_classify.py does, and asserts source identity. If
repo-triage ever grows its own copy of the classifier, this test fails.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.unit, pytest.mark.commands]

REPO_ROOT = Path(__file__).parent.parent
ISSUE_CHECK_MD = REPO_ROOT / "commands" / "git" / "issue-check.md"

sys.path.insert(0, str(REPO_ROOT))

import utils.repo_triage_classify as classify_mod  # noqa: E402
from utils.repo_triage_classify import (  # noqa: E402
    fetch_repo_files,
    load_classifier,
    load_classifier_source,
    triage_issues,
)


def _reference_extract():
    """Mirror tests/test_issue_check_unit.py's own extraction, independently."""
    text = ISSUE_CHECK_MD.read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    return next((b for b in blocks if "def classify_issue" in b), None)


class TestSourceIdentity:
    def test_repo_triage_loader_matches_issue_check_reference(self):
        """repo-triage's loader and issue-check's own test extraction must
        pull byte-identical source -- proves no parallel classifier exists."""
        reference = _reference_extract()
        assert reference is not None
        assert load_classifier_source() == reference

    def test_loaded_classifier_is_callable(self):
        classify_issue = load_classifier()
        assert callable(classify_issue)

    def test_loaded_classifier_matches_documented_verdict_schema(self):
        classify_issue = load_classifier()
        result = classify_issue(
            {
                "number": 1,
                "title": "test",
                "body": "- [ ] do the `/craft:foo:bar` thing",
                "state": "OPEN",
                "updatedAt": "2026-07-14T00:00:00Z",
            },
            set(),
        )
        assert set(result.keys()) == {"status", "evidence", "reasoning"}
        assert result["status"] in ("valid", "moot", "unclear")


class TestTriageIssues:
    def test_skip_and_continue_on_per_issue_failure(self):
        """A classifier exception on one issue must not abort the loop
        (GRILL Decision 14) -- it's recorded in errors and the loop
        continues to the next issue."""

        def flaky_classify(issue, repo_files):
            if issue["number"] == 2:
                raise ValueError("boom")
            return {"status": "valid", "evidence": [{"file": None, "lines": None, "note": "x"}], "reasoning": "ok"}

        issues = [
            {"number": 1, "title": "a", "body": "", "state": "OPEN"},
            {"number": 2, "title": "b", "body": "", "state": "OPEN"},
            {"number": 3, "title": "c", "body": "", "state": "OPEN"},
        ]
        results, errors = triage_issues(issues, set(), flaky_classify)

        assert [r["number"] for r in results] == [1, 3]
        assert len(errors) == 1
        assert errors[0]["number"] == 2
        assert "boom" in errors[0]["error"]

    def test_no_prefilter_all_open_issues_attempted(self):
        """No pre-filter, no concurrency cap (GRILL Decision 10) -- every
        issue passed in gets a classify_issue() call."""
        seen = []

        def counting_classify(issue, repo_files):
            seen.append(issue["number"])
            return {"status": "valid", "evidence": [{"file": None, "lines": None, "note": "x"}], "reasoning": "ok"}

        issues = [{"number": n, "title": str(n), "body": "", "state": "OPEN"} for n in range(1, 11)]
        results, errors = triage_issues(issues, set(), counting_classify)

        assert seen == list(range(1, 11))
        assert len(results) == 10
        assert errors == []


CITED = {"number": 7, "title": "t", "body": "- [ ] ship `/craft:foo:bar`", "state": "OPEN"}
UNCITED = {"number": 8, "title": "t", "body": "- [ ] write it down", "state": "OPEN"}


class TestFetchRepoFiles:
    """The file list decides whether a cited command 'already ships', so a
    failed or partial lookup must never read as an empty repo."""

    @staticmethod
    def _fake_run(monkeypatch, stdout="", fail=False):
        calls = []

        def run(cmd, **kwargs):
            calls.append(cmd)
            if fail:
                raise subprocess.CalledProcessError(1, cmd, stderr="HTTP 404")
            return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

        monkeypatch.setattr(classify_mod, "local_repo_slug", lambda: "me/here")
        monkeypatch.setattr(classify_mod.subprocess, "run", run)
        return calls

    def test_tree_is_requested_with_get(self, monkeypatch):
        """`gh api -f` switches to POST unless the method is given."""
        tree = {"truncated": False, "tree": [
            {"type": "blob", "path": "commands/foo/bar.md"}, {"type": "tree", "path": "commands"}]}
        calls = self._fake_run(monkeypatch, json.dumps(tree))
        assert fetch_repo_files("you/there") == {"commands/foo/bar.md"}
        assert calls[0][calls[0].index("--method") + 1] == "GET"

    @pytest.mark.parametrize("repo", ["you/there", "me/here"])
    def test_failed_lookup_is_none_not_empty(self, monkeypatch, repo):
        self._fake_run(monkeypatch, fail=True)
        assert fetch_repo_files(repo) is None

    @pytest.mark.parametrize("out", ['{"truncated": true, "tree": [{"type": "blob", "path": "a"}]}', "not json", "{}"])
    def test_partial_or_unreadable_tree_is_none(self, monkeypatch, out):
        self._fake_run(monkeypatch, out)
        assert fetch_repo_files("you/there") is None

    def test_unknown_file_list_makes_cited_commands_unclear(self):
        results, errors = triage_issues([CITED, UNCITED], None, load_classifier())
        assert [r["status"] for r in results] == ["unclear", "valid"]
        assert "file list" in results[0]["reasoning"]
        assert errors == []

    def test_known_empty_repo_still_reads_valid(self):
        results, _ = triage_issues([CITED], set(), load_classifier())
        assert results[0]["status"] == "valid"

    def test_main_reports_the_failed_lookup(self, monkeypatch, capsys):
        monkeypatch.setattr(classify_mod, "fetch_repo_files", lambda repo: None)
        monkeypatch.setattr(classify_mod, "fetch_open_issues", lambda repo: [CITED])
        assert classify_mod.main(["x", "you/there"]) == 0
        out = json.loads(capsys.readouterr().out)
        assert out["results"][0]["status"] == "unclear"
        assert "you/there" in out["errors"][0]["error"]

    @pytest.mark.parametrize("exc", [FileNotFoundError(), subprocess.CalledProcessError(1, "gh", stderr="issues are disabled")])
    def test_main_says_on_stderr_why_it_stopped(self, monkeypatch, capsys, exc):
        """The skill sends stdout to a file, so the reason must also reach the terminal."""
        def fail(repo):
            raise exc
        monkeypatch.setattr(classify_mod, "fetch_repo_files", lambda repo: set())
        monkeypatch.setattr(classify_mod, "fetch_open_issues", fail)
        assert classify_mod.main(["x", "you/there"]) == 1
        captured = capsys.readouterr()
        fatal = json.loads(captured.out)["fatal"]
        assert fatal and fatal in captured.err
