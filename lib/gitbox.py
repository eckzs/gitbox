"""
lib/gitbox.py — shared library for all gitbox challenges.

Two public classes:
  Arena    — used in setup.py to build a practice git repo
  Checker  — used in check.py via a declarative Goal list

Typical usage
─────────────
# setup.py
from gitbox import Arena
a = Arena(__file__)
a.init()
a.write("app.py", "...")
a.commit("initial commit")
a.finish()

# check.py
from gitbox import Goal, run_checks
run_checks([
    Goal("No pending merge", lambda c: c.no_merge_in_progress()),
    Goal("Last commit is a merge", lambda c: c.parent_count() == 2),
    Goal("No conflict markers", lambda c: not c.has_conflict_markers("app.py")),
    Goal("Valid Python", lambda c: c.is_valid_python("app.py"), bonus=True),
])
"""

from __future__ import annotations

import ast
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


# ── color support (Windows 10+ ANSI, graceful fallback) ───────────────────────

def _enable_color() -> bool:
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
            # Enable ENABLE_VIRTUAL_TERMINAL_PROCESSING (0x0004)
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
            return True
        except Exception:
            return False
    return True


_COLOR = _enable_color()


class _C:
    RED    = "\033[31m" if _COLOR else ""
    GREEN  = "\033[32m" if _COLOR else ""
    YELLOW = "\033[33m" if _COLOR else ""
    CYAN   = "\033[36m" if _COLOR else ""
    BOLD   = "\033[1m"  if _COLOR else ""
    DIM    = "\033[2m"  if _COLOR else ""
    RESET  = "\033[0m"  if _COLOR else ""


# ── Arena ──────────────────────────────────────────────────────────────────────

class Arena:
    """
    Build a reproducible practice git repository for a challenge.

    Call init() first, then use the helper methods to construct commits
    and branches. End with finish() to print the completion banner.
    """

    def __init__(self, setup_file: str | Path):
        self.challenge_dir = Path(setup_file).resolve().parent
        self.arena = self.challenge_dir / "arena"

    # ── lifecycle ──────────────────────────────────────────────────────────────

    def init(self) -> None:
        """Wipe any previous arena and create a fresh git repo."""
        if self.arena.exists():
            print("→ Removing previous arena...")
            shutil.rmtree(self.arena)

        print(f"→ Setting up arena at: {_C.BOLD}{self.arena}{_C.RESET}")
        self.arena.mkdir(parents=True)

        self._git("init", "-b", "main", "-q")
        self._git("config", "user.email", "learner@gitbox.local")
        self._git("config", "user.name",  "Learner")

    def finish(self) -> None:
        """Print the completion banner."""
        print(f"\n{_C.CYAN}{_C.BOLD}{'━' * 48}{_C.RESET}")
        print(f"  ✓  Arena ready!\n")
        print(f"  {_C.BOLD}cd {self.arena.name}{_C.RESET}")
        print(f"  {_C.DIM}(read the challenge README and start hacking){_C.RESET}")
        print(f"{_C.CYAN}{_C.BOLD}{'━' * 48}{_C.RESET}\n")

    # ── file helpers ───────────────────────────────────────────────────────────

    def write(self, filename: str, content: str) -> None:
        """Write (or overwrite) a file inside the arena."""
        path = self.arena / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    # ── git helpers ────────────────────────────────────────────────────────────

    def add(self, *files: str) -> None:
        self._git("add", *files)

    def commit(self, message: str) -> None:
        self._git("commit", "-m", message, "-q")

    def branch(self, name: str) -> None:
        """Create and switch to a new branch."""
        self._git("checkout", "-b", name, "-q")

    def checkout(self, ref: str) -> None:
        self._git("checkout", ref, "-q")

    def merge(self, branch: str, *, expect_conflict: bool = False) -> None:
        """
        Run git merge.  Set expect_conflict=True when a CONFLICT is the
        intended end state (i.e. that's the puzzle for the learner to fix).
        """
        print(f"\n→ Running: {_C.BOLD}git merge {branch}{_C.RESET}\n")
        result = subprocess.run(["git", "merge", branch], cwd=self.arena)
        if result.returncode != 0 and not expect_conflict:
            sys.exit(result.returncode)

    def _git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=self.arena,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"{_C.RED}git {' '.join(args)} failed:{_C.RESET}", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            sys.exit(result.returncode)
        return result.stdout.strip()


# ── Checker ────────────────────────────────────────────────────────────────────

class Checker:
    """
    Run assertions against a solved arena.

    Not instantiated directly — created by run_checks().
    """

    def __init__(self, challenge_dir: Path):
        self.challenge_dir = challenge_dir.resolve()
        self.arena = self.challenge_dir / "arena"
        self._pass = 0
        self._fail = 0

        if not self.arena.exists():
            print(f"{_C.RED}✗ Arena not found.{_C.RESET}")
            print(f"  Run {_C.BOLD}python setup.py{_C.RESET} first.\n")
            sys.exit(1)

    # ── assertion primitives ───────────────────────────────────────────────────

    def _record(self, description: str, passed: bool, bonus: bool = False) -> None:
        prefix = "[bonus] " if bonus else ""
        if passed:
            print(f"  {_C.GREEN}✓{_C.RESET} {prefix}{description}")
            self._pass += 1
        else:
            print(f"  {_C.RED}✗{_C.RESET} {prefix}{description}")
            self._fail += 1

    def summary(self) -> None:
        total = self._pass + self._fail
        print(f"  {_C.DIM}{'─' * 49}{_C.RESET}")
        if self._fail == 0:
            print(f"  {_C.GREEN}{_C.BOLD}✓ All {total} checks passed — challenge complete!{_C.RESET}\n")
            sys.exit(0)
        else:
            print(
                f"  Passed: {_C.GREEN}{self._pass}{_C.RESET} / {total}  "
                f"Failed: {_C.RED}{self._fail}{_C.RESET}"
            )
            print(f"  Keep going — check {_C.BOLD}README.md{_C.RESET} for hints.\n")
            sys.exit(1)

    # ── git state helpers ──────────────────────────────────────────────────────

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=self.arena,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def no_merge_in_progress(self) -> bool:
        return not (self.arena / ".git" / "MERGE_HEAD").exists()

    def parent_count(self) -> int:
        parents = self.git("log", "-1", "--pretty=%P")
        return len(parents.split()) if parents.strip() else 0

    # ── file helpers ───────────────────────────────────────────────────────────

    def read(self, filename: str) -> str:
        path = self.arena / filename
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def file_contains(self, filename: str, text: str) -> bool:
        return text in self.read(filename)

    def has_conflict_markers(self, filename: str) -> bool:
        content = self.read(filename)
        return any(m in content for m in ("<<<<<<<", "=======", ">>>>>>>"))

    def is_valid_python(self, filename: str) -> bool:
        try:
            ast.parse(self.read(filename))
            return True
        except SyntaxError:
            return False


# ── Goal + run_checks ──────────────────────────────────────────────────────────

@dataclass
class Goal:
    """
    A single assertion about the solved arena state.

    description : human-readable label shown in check output
    predicate   : callable that receives a Checker and returns bool
    bonus       : if True, shown as [bonus] and doesn't count toward failure
    """

    description: str
    predicate: Callable[[Checker], bool]
    bonus: bool = False


def run_checks(goals: list[Goal], check_file: str | Path = __file__) -> None:
    """
    Instantiate a Checker, evaluate all Goals, print results, exit.

    Call this at the end of every check.py:
        run_checks(GOALS, __file__)
    """
    challenge_dir = Path(check_file).resolve().parent
    challenge_name = challenge_dir.name

    checker = Checker(challenge_dir)

    print(f"\n── Checking: {_C.BOLD}{challenge_name}{_C.RESET} {'─' * (40 - len(challenge_name))}")

    for goal in goals:
        try:
            passed = goal.predicate(checker)
        except Exception as exc:
            passed = False
            print(f"  {_C.YELLOW}!{_C.RESET} predicate raised: {exc}")
        checker._record(goal.description, passed, bonus=goal.bonus)

    checker.summary()
