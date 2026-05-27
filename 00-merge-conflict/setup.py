#!/usr/bin/env python3
"""setup.py — Build the merge-conflict practice arena."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))
from gitbox import Arena

a = Arena(__file__)
a.init()

# ── commit 1: baseline on main ─────────────────────────────────────────────────
a.write("app.py", """\
def greet():
    return "Hello, World!"

def farewell():
    return "Goodbye!"

if __name__ == "__main__":
    print(greet())
    print(farewell())
""")
a.add("app.py")
a.commit("feat: add greeting app")

# ── feature/greeting: greet() accepts a name ──────────────────────────────────
a.branch("feature/greeting")

a.write("app.py", """\
def greet(name="World"):
    \"\"\"Greet someone by name.\"\"\"
    return f"Hello, {name}!"

def farewell():
    return "Goodbye!"

if __name__ == "__main__":
    print(greet())
    print(farewell())
""")
a.add("app.py")
a.commit("feat: greet() accepts a name parameter")

# ── back on main: add logging (same lines → conflict) ─────────────────────────
a.checkout("main")

a.write("app.py", """\
import logging

logging.basicConfig(level=logging.INFO)

def greet():
    logging.info("greet() called")
    return "Hello, World!"

def farewell():
    return "Goodbye!"

if __name__ == "__main__":
    print(greet())
    print(farewell())
""")
a.add("app.py")
a.commit("feat: add logging to greet()")

# ── trigger the conflict — this is the puzzle ─────────────────────────────────
a.merge("feature/greeting", expect_conflict=True)

a.finish()
