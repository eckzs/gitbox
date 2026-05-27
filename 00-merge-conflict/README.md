# Challenge 00 — Resolve a Merge Conflict

**Difficulty:** Beginner  
**Time:** ~15 min  
**Concepts:** `git merge`, conflict markers, `git status`, `git log`

---

## Background

You and a teammate both modified `app.py` on separate branches:

| Branch | Change |
|---|---|
| `main` | Added `import logging` and a log call inside `greet()` |
| `feature/greeting` | Made `greet()` accept a `name` parameter |

When you try to merge `feature/greeting` into `main`, Git cannot automatically reconcile the changes — both branches touched the same lines of `greet()`. That's your conflict to resolve.

---

## Setup

```bash
python setup.py
cd arena
```

The script creates a local git repo, builds the two-branch history, and leaves you right in the middle of a failed merge — ready to fix it.

---

## Your mission

Resolve the conflict so the final `app.py` combines **both** changes:

- `greet()` should accept a `name` parameter (from `feature/greeting`)
- `import logging` and the log call should still be present (from `main`)

Complete the merge with a proper merge commit.

---

## Useful commands

```bash
git status                          # see which files need resolution
git log --oneline --graph --all     # visualize both branches
cat app.py                          # inspect the conflict markers

# After editing app.py to your liking:
git add app.py
git commit                          # Git pre-fills the merge commit message
```

---

## Reading conflict markers

Open `app.py` and you'll see something like:

```
<<<<<<< HEAD
def greet():
    logging.info("greet() called")
    return "Hello, World!"
=======
def greet(name="World"):
    """Greet someone by name."""
    return f"Hello, {name}!"
>>>>>>> feature/greeting
```

- `<<<<<<< HEAD` → `=======` : what **your current branch** (`main`) has
- `=======` → `>>>>>>> feature/greeting` : what the **incoming branch** has

Edit the file to keep what you want (remove all three marker lines), then stage and commit.

---

## Verify your solution

```bash
python ../check.py
```

---

## Hints

<details>
<summary>Hint 1 — Which files have conflicts?</summary>

```bash
git status
# Look for files listed under "Unmerged paths" or marked as "both modified"
```
</details>

<details>
<summary>Hint 2 — What should the resolved function look like?</summary>

```python
import logging

logging.basicConfig(level=logging.INFO)

def greet(name="World"):
    """Greet someone by name."""
    logging.info("greet() called")
    return f"Hello, {name}!"
```

Manually merge the two versions and delete all `<<<<`, `====`, `>>>>` lines.
</details>

<details>
<summary>Hint 3 — I want to start over</summary>

```bash
git merge --abort   # cancels the in-progress merge, back to pre-merge state
```

Then you can try `git merge feature/greeting` again.
</details>

---

**Next:** [`01-rebase`](../01-rebase/) *(coming soon)*
