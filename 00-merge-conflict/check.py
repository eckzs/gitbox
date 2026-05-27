#!/usr/bin/env python3
"""check.py — Goals for the merge-conflict challenge."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))
from gitbox import Goal, run_checks

GOALS = [
    Goal(
        "No pending merge (MERGE_HEAD absent)",
        lambda c: c.no_merge_in_progress(),
    ),
    Goal(
        "Last commit is a merge commit (2 parents)",
        lambda c: c.parent_count() == 2,
    ),
    Goal(
        "app.py has no conflict markers",
        lambda c: not c.has_conflict_markers("app.py"),
    ),
    Goal(
        "app.py is valid Python",
        lambda c: c.is_valid_python("app.py"),
    ),
    Goal(
        "greet() accepts a 'name' parameter  (combined both branches)",
        lambda c: c.file_contains("app.py", "def greet(name"),
        bonus=True,
    ),
    Goal(
        "logging import preserved from main",
        lambda c: c.file_contains("app.py", "import logging"),
        bonus=True,
    ),
]

run_checks(GOALS, __file__)
