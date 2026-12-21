# Troubleshooting

Only problems we have actually run into. Add new ones as they come up.

## Tests

| Problem | Cause | Fix |
|---|---|---|
| A function returns `None` unexpectedly | It still contains `...`, or no `return` was reached | Add the `return`; check that every case is covered |
| The error does not match the code on screen | The file was not saved before the test run | `Cmd+S`, then run again |
| `ModuleNotFoundError: No module named 'tests...'` | The file is missing or its name is spelled differently | `ls tests/` |
| `AttributeError: ... has no attribute ...` | The field belongs to a different object | Check the class, for example in `stormtracker/storms.py` |
| `unexpected keyword argument` for a dataclass setting that is in the class | The line has no type, so it is not a field | Add the type: `name: float = 0.0` |
| `list.append() takes exactly one argument` | Several values were passed | Add inner brackets: `items.append((a, b, c))` |

## Git

| Problem | Cause | Fix |
|---|---|---|
| `git branch -d` says "not fully merged" | "Squash and merge" creates a new commit | If the pull request is merged and the tests pass on `main`: `git branch -D name` |
| `Your local changes to the following files would be overwritten by checkout` | A file was changed or saved after the last commit | Look first: `git diff`. To move the change to a new branch: `git stash`, `git switch main`, `git pull`, `git switch -c name`, `git stash pop` |
| You are still on `main` with uncommitted changes | No branch was created yet | `git switch -c name` takes the changes with you |

## Terminal

| Problem | Cause | Fix |
|---|---|---|
| `zsh: command not found: --faults` | A long command was split in two when pasted | End the first line with `\` (no space after it), or type the command on one line |
| `zsh: permission denied: some/folder/` | A long command was split in two when pasted, so the folder name ran as a command | Run `git status`, then repeat the command in shorter pieces, one at a time |
| `ModuleNotFoundError: No module named 'stormtracker'` with `python -m` | The terminal is in a subfolder | `cd "$(git rev-parse --show-toplevel)"`, then run again |
| `ls: ...: No such file or directory` for a file that exists | The terminal is in a subfolder | `cd "$(git rev-parse --show-toplevel)"` goes to the repository root |

## VS Code

| Problem | Cause | Fix |
|---|---|---|
| `settings.json` says "expected comma" | The setting above has no comma | Add a comma after it |
| Ruff does not format or still shows messages | Settings are not loaded yet | `Cmd+Shift+P`, then "Developer: Reload Window" |
