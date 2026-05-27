# gitbox

A hands-on Git learning playground — structured like CTF challenges, but for mastering Git workflows locally. Clone it, run a challenge, fix the scenario, check your solution.

No cloud. No account. Just Git.

---

## Quick start

```bash
git clone https://github.com/youruser/gitbox
cd gitbox
python gitbox.py list
python gitbox.py run 00
cd 00-merge-conflict/arena
# read the challenge README, then start hacking
python gitbox.py check 00
```

> **Requirements:** Python 3.8+, Git 2.28+. No external dependencies.

---

## Challenges

| # | Topic | Concepts |
|---|-------|----------|
| [00](./00-merge-conflict/) | Resolve a merge conflict | `git merge`, conflict markers, `git add`, `git commit` |
| 01 | *(coming soon)* Rebase a feature branch | `git rebase`, `--onto`, interactive rebase |
| 02 | *(coming soon)* Squash before merging | `git rebase -i`, `squash`, `fixup` |
| 03 | *(coming soon)* Recover lost commits | `git reflog`, `git cherry-pick`, `git reset` |

---

## How it works

Each challenge lives in its own `NN-topic/` directory:

```
NN-topic/
├── README.md   ← instructions, hints, expected outcome
├── setup.sh    ← builds a practice git repo in arena/
└── check.sh    ← verifies your solution automatically
```

Running `setup.sh` creates an `arena/` subdirectory — a fully self-contained git repo in the exact broken/messy state you need to fix. The `arena/` dirs are gitignored so you can reset as many times as you want.

---

## CLI reference

```
python gitbox.py list               # show all challenges and their status
python gitbox.py run   <id|name>    # set up a challenge (e.g. run 00)
python gitbox.py check <id|name>    # verify your solution
python gitbox.py reset <id|name>    # tear down and rebuild the arena
```

You can also run each challenge's scripts directly:

```bash
cd 00-merge-conflict
python setup.py
# ... work in arena/ ...
python check.py
```

---

## Adding a new challenge

1. Create `NN-topic/` following the same structure.
2. Write `setup.py` — instantiate `Arena(__file__)`, call `a.init()`, build the scenario, call `a.finish()`.
3. Write `check.py` — define a `GOALS` list of `Goal(description, predicate, bonus=False)` objects, end with `run_checks(GOALS, __file__)`.
4. Write `README.md` — background, mission, useful commands, hints (use `<details>` for spoilers).

See [`lib/gitbox.py`](./lib/gitbox.py) for the full `Arena`, `Checker`, and `Goal` API.
