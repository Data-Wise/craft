#!/usr/bin/env python3
"""
Focused End-to-End Hub v2.0 Workflow Tests
==========================================
Validates complete user workflows through all 3 layers.

Run with: python tests/test_hub_e2e_focused.py
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from commands._discovery import (
    load_cached_commands,
    get_commands_by_category,
    get_category_info,
    get_command_detail,
    generate_command_tutorial
)

pytestmark = [pytest.mark.e2e, pytest.mark.hub]


class TestE2EWorkflows:
    """Test complete user workflows (focused set)."""

    def test_workflow_browse_by_category(self):
        """
        User Workflow: Browse commands by category.

        Steps:
        1. User invokes /craft:hub
        2. Sees the main menu with all categories
        3. Selects 'code' category
        4. Sees all code commands grouped
        """
        # Layer 1: Main menu
        commands = load_cached_commands()
        categories = set(cmd['category'] for cmd in commands)
        assert 'code' in categories
        assert sum(len(get_commands_by_category(c)) for c in categories) == len(commands), \
            "Every command must be reachable from exactly one category"

        # Layer 2: Category view
        code_commands = get_commands_by_category('code')
        assert len(code_commands) > 0, "No code commands found"

        # Verify category info complete
        category_info = get_category_info('code')
        assert category_info['count'] == len(code_commands)
        assert 'icon' in category_info

    def test_workflow_search_specific_command(self):
        """
        User Workflow: Search for specific command.

        Steps:
        1. User wants to find 'git:issue-check' command
        2. Navigates to git category
        3. Finds git:issue-check in list
        4. Views command detail
        """
        # Layer 2: Find in category
        git_commands = get_commands_by_category('git')
        assert 'git:issue-check' in [c['name'] for c in git_commands]

        # Layer 3: View detail
        detail = get_command_detail('git:issue-check')
        assert detail is not None, "Command detail not found"
        assert detail['name'] == 'git:issue-check'

    def test_workflow_learn_with_tutorial(self):
        """
        User Workflow: Learn how to use a command.

        Steps:
        1. User finds 'code:lint' command
        2. Views command detail
        3. Sees auto-generated tutorial
        4. Understands how to use command
        """
        # Get command detail
        detail = get_command_detail('code:lint')
        assert detail is not None, "code:lint not found"

        # Generate tutorial
        tutorial = generate_command_tutorial(detail)
        assert len(tutorial) > 0, "Tutorial generation failed"
        assert 'COMMAND: /craft:code:lint' in tutorial

        # Verify tutorial sections
        assert 'DESCRIPTION' in tutorial
        assert 'BASIC USAGE' in tutorial

    def test_workflow_discover_related_commands(self):
        """
        User Workflow: Discover related commands.

        Steps:
        1. User learns about a command
        2. Sees related commands section
        3. Can navigate to related commands
        """
        # Get all commands
        commands = load_cached_commands()

        # Find command with related commands
        cmd_with_related = None
        for cmd in commands:
            if 'related_commands' in cmd and len(cmd['related_commands']) > 0:
                cmd_with_related = cmd
                break

        if cmd_with_related:
            related = cmd_with_related['related_commands']
            assert len(related) > 0, "No related commands found"

            # Verify related commands exist
            for rel_cmd in related:
                rel_detail = get_command_detail(rel_cmd)
                assert rel_detail is not None, f"Related command {rel_cmd} not found"

    def test_workflow_command_exposes_recipe_metadata(self):
        """
        Discoverability: /craft:orch:workflow surfaces its cookbook recipes.

        Steps:
        1. User views the orch:workflow command detail
        2. related_commands link to the other orchestration modes
        3. tutorial_file points at the primary cookbook recipe
        """
        detail = get_command_detail('orch:workflow')
        assert detail is not None, "orch:workflow not found in discovery"

        related = detail.get('related_commands')
        assert related == ['orch', 'orch:drive'], \
            f"Unexpected related_commands: {related!r}"
        # Both related commands must resolve.
        for rel_cmd in related:
            assert get_command_detail(rel_cmd) is not None, \
                f"Related command {rel_cmd} does not resolve"

        tutorial_file = detail.get('tutorial_file', '')
        assert 'run-a-coded-workflow' in tutorial_file, \
            f"tutorial_file missing the cookbook recipe: {tutorial_file!r}"

    def test_progressive_disclosure(self):
        """
        User Workflow: Progressive disclosure prevents overwhelm.

        Steps:
        1. New user runs /craft:hub
        2. Sees organized categories (not every command)
        3. Can drill down gradually
        """
        # Main menu shows categories (not all commands)
        commands = load_cached_commands()
        categories = set(cmd['category'] for cmd in commands)
        assert len(categories) < len(commands), "The menu must be shorter than the command list"

        # Each category has manageable number of commands
        for category in categories:
            cat_commands = get_commands_by_category(category)
            assert len(cat_commands) < 30, f"Category {category} has too many commands"

    def test_navigation_breadcrumbs(self):
        """
        User Workflow: Navigate back through layers.

        Steps:
        1. User drills down to command detail (Layer 3)
        2. Sees breadcrumbs for navigation back
        3. Can navigate up hierarchy
        """
        # Get command detail
        detail = get_command_detail('code:lint')
        tutorial = generate_command_tutorial(detail)

        # Verify breadcrumbs in tutorial
        assert 'Back to' in tutorial.upper() or 'hub' in tutorial.lower(), \
            "No navigation breadcrumbs found"


if __name__ == '__main__':
    sys.exit(pytest.main([__file__, "-q"]))
