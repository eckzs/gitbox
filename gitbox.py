#!/usr/bin/env python3
"""
gitbox.py — CLI for the gitbox Git learning playground.

Usage:
  python gitbox.py list               List all challenges
  python gitbox.py run   <id|name>    Set up a challenge arena
  python gitbox.py check <id|name>    Check your solution
  python gitbox.py reset <id|name>    Tear down and rebuild the arena
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "lib"))
from gitbox import _C  # reuse color constants

ROOT = Path(__file__).resolve().parent


# ── challenge discovery ────────────────────────────────────────────────────────

def all_challenges() -> list[Path]:
    return sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name[:2].isdigit())


def find_challenge(query: str) -> Path:
    """
    Resolve a challenge by exact directory name or numeric prefix.
    e.g. "00", "00-merge-conflict" both work.
    """
    exact = ROOT / query
    if exact.is_dir():
        return exact

    matches = [p for p in all_challenges() if p.name.startswith(f"{query}-")]
    if matches:
        return matches[0]

    print(f"{_C.RED}✗ Challenge '{query}' not found.{_C.RESET}")
    print(f"  Run {_C.BOLD}python gitbox.py list{_C.RESET} to see available challenges.\n")
    sys.exit(1)


# ── commands ───────────────────────────────────────────────────────────────────

def cmd_list(_args: argparse.Namespace) -> None:
    challenges = all_challenges()
    if not challenges:
        print("\n  No challenges found.\n")
        return

    print(f"\n{_C.BOLD}Gitbox Challenges{_C.RESET}")
    print(f"{_C.DIM}{'─' * 49}{_C.RESET}")

    for path in challenges:
        arena_exists = (path / "arena").exists()
        status      = f"{_C.GREEN}[active]{_C.RESET}" if arena_exists else f"{_C.DIM}[ready] {_C.RESET}"
        name        = path.name

        # Pull difficulty line from README if present
        meta = ""
        readme = path / "README.md"
        if readme.exists():
            for line in readme.read_text(encoding="utf-8").splitlines():
                if line.startswith("**Difficulty:**"):
                    meta = line.replace("**Difficulty:**", "").strip()
                    break

        print(f"  {status}  {_C.BOLD}{name:<30}{_C.RESET}  {_C.DIM}{meta}{_C.RESET}")

    print()


def cmd_run(args: argparse.Namespace) -> None:
    challenge = find_challenge(args.id)
    setup = challenge / "setup.py"
    if not setup.exists():
        print(f"{_C.RED}✗ {challenge.name} has no setup.py{_C.RESET}\n")
        sys.exit(1)
    subprocess.run([sys.executable, str(setup)], check=True)


def cmd_check(args: argparse.Namespace) -> None:
    challenge = find_challenge(args.id)
    check = challenge / "check.py"
    if not check.exists():
        print(f"{_C.RED}✗ {challenge.name} has no check.py{_C.RESET}\n")
        sys.exit(1)
    result = subprocess.run([sys.executable, str(check)])
    sys.exit(result.returncode)


def cmd_reset(args: argparse.Namespace) -> None:
    challenge = find_challenge(args.id)
    arena = challenge / "arena"
    if arena.exists():
        print(f"→ Removing arena for {challenge.name}...")
        shutil.rmtree(arena)
    cmd_run(args)


# ── CLI ────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gitbox",
        description="A hands-on Git learning playground.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python gitbox.py list\n"
            "  python gitbox.py run 00\n"
            "  python gitbox.py check 00-merge-conflict\n"
            "  python gitbox.py reset 00\n"
        ),
    )

    sub = parser.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    sub.add_parser("list", help="List all challenges")

    for cmd in ("run", "check", "reset"):
        p = sub.add_parser(cmd, help={
            "run":   "Set up a challenge arena",
            "check": "Check your solution",
            "reset": "Tear down and rebuild the arena",
        }[cmd])
        p.add_argument("id", metavar="<id|name>", help="Challenge id or name (e.g. 00)")

    args = parser.parse_args()
    {"list": cmd_list, "run": cmd_run, "check": cmd_check, "reset": cmd_reset}[args.command](args)


if __name__ == "__main__":
    main()
