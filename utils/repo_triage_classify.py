#!/usr/bin/env python3
"""Issue-triage runner for the repo-triage skill (Phase 1 of
ORCHESTRATE-repo-triage.md).

Loads classify_issue() by extracting the fenced ```python block from
commands/git/issue-check.md at runtime -- the exact same mechanism
tests/test_issue_check_unit.py uses to exercise it -- so repo-triage's
issue-triage step provably runs the SAME classifier, never a parallel copy
(GRILL Decision 9, Acceptance Criterion 2). tests/test_repo_triage_classify_unit.py
asserts source identity between this loader and the one in
tests/test_issue_check_unit.py.

Loops over ALL open issues with no pre-filter and no concurrency cap
(GRILL Decision 10 -- direct-import classification is cheap enough that the
cap this session considered hedges against a cost that doesn't exist).
A `gh issue view`/classification failure on one issue is skipped and
recorded, never aborts the run (GRILL Decision 14).
"""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ISSUE_CHECK_MD = REPO_ROOT / "commands" / "git" / "issue-check.md"

sys.path.insert(0, str(REPO_ROOT))
from utils.classifier_loader import extract_classifier_source  # noqa: E402


def load_classifier_source():
    """Return the exact fenced ```python block defining classify_issue()."""
    return extract_classifier_source(ISSUE_CHECK_MD)


def load_classifier():
    src = load_classifier_source()
    ns: dict = {}
    exec(compile(src, str(ISSUE_CHECK_MD), "exec"), ns)  # noqa: S102 -- same trusted in-repo file as the test suite
    return ns["classify_issue"]


def local_repo_slug():
    """Return this checkout's own "owner/name" (origin remote), or None."""
    try:
        out = subprocess.run(
            ["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
            cwd=REPO_ROOT, capture_output=True, text=True, check=True,
        )
        return out.stdout.strip() or None
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def fetch_repo_files(repo):
    """Return the set of repo-relative file paths for `repo`, or None if unknown.

    None (lookup failed, or GitHub cut the list short) is not an empty repo:
    triage_issues() must not conclude from it that a cited command is missing.

    `git ls-files` in REPO_ROOT only reflects THIS checkout (always
    Data-Wise/craft) -- using it for a different `repo` argument silently
    checks issue criteria against the wrong repo's files. Only take the
    local-checkout fast path when `repo` actually IS this checkout's own
    remote; otherwise fetch the target repo's own file list over the API.
    """
    if repo == local_repo_slug():
        try:
            out = subprocess.run(
                ["git", "ls-files"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
            )
            return set(out.stdout.splitlines())
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None

    try:
        # --method GET: `gh api` sends a POST as soon as a -f field is present.
        out = subprocess.run(
            ["gh", "api", "--method", "GET", f"repos/{repo}/git/trees/HEAD", "-f", "recursive=true"],
            capture_output=True, text=True, check=True,
        )
        tree = json.loads(out.stdout)
        if tree["truncated"]:
            return None
        return {entry["path"] for entry in tree["tree"] if entry["type"] == "blob"}
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError, KeyError):
        return None


def fetch_open_issues(repo):
    out = subprocess.run(
        [
            "gh", "issue", "list", "--repo", repo, "--state", "open",
            "--json", "number,title,body,state,updatedAt", "--limit", "1000",
        ],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def triage_issues(issues, repo_files, classify_issue):
    """Classify every issue; skip-and-record on a per-issue failure.

    With repo_files None (unknown), a verdict that rests on whether a cited
    file exists becomes "unclear"; the other verdicts do not need the list.
    """
    results = []
    errors = []
    for issue in issues:
        try:
            verdict = classify_issue(issue, repo_files or set())
        except Exception as exc:  # noqa: BLE001 -- deliberate skip-and-continue, Decision 14
            errors.append({"number": issue.get("number"), "error": str(exc)})
            continue
        if repo_files is None and any(e.get("file") for e in verdict["evidence"]):
            verdict = {
                "status": "unclear",
                "evidence": [{**e, "note": "not checked, file list unavailable"} for e in verdict["evidence"]],
                "reasoning": "The repo's file list could not be read, so whether the cited command(s) exist is unknown.",
            }
        results.append({"number": issue.get("number"), "title": issue.get("title"), **verdict})
    return results, errors


def _stop(reason):
    """Report why nothing was classified: in the JSON, and on stderr because stdout may go to a file."""
    print(json.dumps({"results": [], "errors": [], "fatal": reason}))
    print(reason, file=sys.stderr)
    return 1


def main(argv):
    repo = argv[1] if len(argv) > 1 else "Data-Wise/craft"
    classify_issue = load_classifier()
    repo_files = fetch_repo_files(repo)

    try:
        issues = fetch_open_issues(repo)
    except subprocess.CalledProcessError as exc:
        return _stop(f"gh issue list failed: {exc.stderr}")
    except FileNotFoundError:
        return _stop("gh CLI not found")

    results, errors = triage_issues(issues, repo_files, classify_issue)
    if repo_files is None:
        errors.append({"number": None, "error": f"file list of {repo} unavailable or incomplete; cited commands not checked"})
    print(json.dumps({"results": results, "errors": errors}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
