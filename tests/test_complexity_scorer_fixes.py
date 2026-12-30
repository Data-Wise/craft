#!/usr/bin/env python3
"""Regression tests for utils/complexity_scorer.py.

- A missing task (None) scores 0 instead of raising AttributeError.
- explain_score() lists every factor that counted toward the score.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

pytestmark = [pytest.mark.unit, pytest.mark.commands]

from utils.complexity_scorer import calculate_complexity_score, explain_score


@pytest.mark.parametrize("task", [None, ""])
def test_missing_task_scores_zero(task):
    assert calculate_complexity_score(task) == 0
    result = explain_score(task)
    assert result["score"] == 0
    assert result["routing"] == "commands"
    assert result["factors"] == []


def test_explain_lists_high_complexity_keyword_factor():
    factors = explain_score("add user authentication")["factors"]
    assert any("high-complexity keyword" in f.lower() for f in factors), factors


def test_explain_lists_architectural_change_factor():
    factors = explain_score("redesign the system")["factors"]
    assert any("architectural change" in f.lower() for f in factors), factors


@pytest.mark.parametrize(
    "task, score",
    [
        ("lint code", 0),
        ("refactor DB layer", 2),
        ("add user authentication", 2),
        ("investigate performance issue", 6),
        ("lint code, run tests, and build project", 4),
        ("redesign database layer with migrations and tests", 8),
        ("redesign the system architecture", 8),
    ],
)
def test_factors_add_up_to_score(task, score):
    result = explain_score(task)
    assert result["score"] == score
    assert min(2 * len(result["factors"]), 10) == score, result["factors"]
