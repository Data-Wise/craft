#!/usr/bin/env python3
"""
Tests for .github/workflows/dependabot-auto-merge.yml
======================================================
Runs the workflow's own "wait for CI, then merge" step with a stub `gh`, and
checks that it merges only after CI passed on the PR's commit.

Run with: python3 -m pytest tests/test_dependabot_auto_merge.py -v
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(shutil.which("jq") is None, reason="jq not installed"),
]

ROOT = Path(__file__).parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "dependabot-auto-merge.yml"
SHA = "a" * 40
CI = ".github/workflows/ci.yml"
MCP = ".github/workflows/mcp-ci.yml"
SELF = ".github/workflows/dependabot-auto-merge.yml"

# Answers the n-th `gh api` call with $STUB/api-n (the last one repeats) and logs every
# call. A missing answer file or one that says "error" makes the call fail.
STUB_GH = """#!/bin/bash
echo "$*" >> "$STUB/calls"
if [ "$1" = api ]; then
  n=$(grep -c '^api' "$STUB/calls")
  while [ "$n" -gt 1 ] && [ ! -f "$STUB/api-$n" ]; do n=$((n - 1)); done
  grep -qx error "$STUB/api-$n" && { echo "HTTP 502" >&2; exit 1; }
  cat "$STUB/api-$n"
else
  n=$(grep -c '^pr merge' "$STUB/calls")
  [ "$n" -gt "${MERGE_FAILS:-0}" ]
fi
"""


def _step() -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["dependabot"]["steps"]
    return next(s for s in steps if "gh pr merge" in s.get("run", ""))


def _run(path, status="completed", conclusion="success", number=1) -> dict:
    return {
        "path": path,
        "status": status,
        "conclusion": conclusion if status == "completed" else None,
        "run_number": number,
    }


# The auto-merge run itself is always unfinished while it waits.
OWN_RUN = _run(SELF, status="in_progress")


@pytest.fixture
def merge_step(tmp_path):
    """Run the step against a list of API answers; return (result, gh calls)."""

    def run(*answers, wait=0, merge_fails=0):
        gh = tmp_path / "gh"
        gh.write_text(STUB_GH)
        gh.chmod(0o755)
        for i, answer in enumerate(answers, 1):
            text = answer if isinstance(answer, str) else json.dumps({"workflow_runs": answer})
            (tmp_path / f"api-{i}").write_text(text)
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", _step()["run"]],
            capture_output=True,
            text=True,
            timeout=60,
            env={
                "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
                "STUB": str(tmp_path),
                "MERGE_FAILS": str(merge_fails),
                "PR_URL": "https://github.com/o/r/pull/1",
                "HEAD_SHA": SHA,
                "REPO": "o/r",
                "WAIT_SECONDS": str(wait),
                "POLL_SECONDS": "0.1",
            },
        )
        return result, (tmp_path / "calls").read_text().splitlines()

    return run


def _merges(calls):
    return [c for c in calls if c.startswith("pr merge")]


@pytest.mark.parametrize(
    "runs",
    [
        pytest.param([_run(CI)], id="ci-passed"),
        pytest.param([_run(CI), _run(MCP)], id="ci-and-mcp-passed"),
        pytest.param([_run(CI), _run(MCP, conclusion="skipped")], id="other-workflow-skipped"),
        pytest.param(
            [_run(CI, conclusion="cancelled", number=1), _run(CI, number=2)],
            id="newer-run-replaced-a-canceled-one",
        ),
    ],
)
def test_merges_when_ci_passed(merge_step, runs):
    result, calls = merge_step([OWN_RUN, *runs])
    assert result.returncode == 0, result.stdout + result.stderr
    assert _merges(calls) == [
        f"pr merge --squash --match-head-commit {SHA} https://github.com/o/r/pull/1"
    ]
    assert f"head_sha={SHA}" in calls[0]


@pytest.mark.parametrize(
    "answer",
    [
        pytest.param([_run(CI, conclusion="failure")], id="ci-failed"),
        pytest.param([_run(CI, conclusion="cancelled")], id="ci-canceled"),
        pytest.param([_run(CI, conclusion="timed_out")], id="ci-timed-out"),
        pytest.param([_run(CI, conclusion="skipped")], id="ci-skipped"),
        pytest.param([_run(CI, status="in_progress")], id="ci-still-running"),
        pytest.param([], id="ci-never-started"),
        pytest.param([_run(MCP)], id="only-mcp-ran"),
        pytest.param([_run(CI), _run(MCP, conclusion="failure")], id="mcp-failed"),
        pytest.param([_run(CI), _run(MCP, status="queued")], id="mcp-still-queued"),
        pytest.param(
            [_run(CI, number=1), _run(CI, conclusion="failure", number=2)],
            id="newer-run-failed",
        ),
        pytest.param("error", id="api-error"),
        pytest.param("not json", id="api-garbage"),
        pytest.param("", id="api-empty"),
    ],
)
def test_never_merges_otherwise(merge_step, answer):
    answer = [OWN_RUN, *answer] if isinstance(answer, list) else answer
    result, calls = merge_step(answer)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "not merging" in result.stdout
    assert _merges(calls) == []


def test_waits_through_errors_and_unfinished_runs(merge_step):
    result, calls = merge_step(
        [OWN_RUN], "error", [OWN_RUN, _run(CI, status="queued")], [OWN_RUN, _run(CI)], wait=30
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(calls) == 5, calls  # four questions, then one merge
    assert len(_merges(calls)) == 1


@pytest.mark.parametrize("fails, code, tries", [(1, 0, 2), (9, 1, 3)])
def test_merge_is_retried_then_reported(merge_step, fails, code, tries):
    result, calls = merge_step([OWN_RUN, _run(CI)], merge_fails=fails)
    assert result.returncode == code, result.stdout + result.stderr
    assert len(_merges(calls)) == tries


def test_step_is_wired_to_the_pull_request_commit():
    """The stub cannot see these: the real values come from the workflow file."""
    env = _step()["env"]
    assert env["HEAD_SHA"] == "${{ github.event.pull_request.head.sha }}"
    workflow = yaml.safe_load(WORKFLOW.read_text())
    assert workflow["permissions"]["actions"] == "read"
    assert workflow["jobs"]["dependabot"]["timeout-minutes"] * 60 > env["WAIT_SECONDS"]
    assert (ROOT / CI).is_file(), "the step requires a run of this workflow file"
