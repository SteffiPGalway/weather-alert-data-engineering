# Daily Workflow

Run all commands from the repository root.

## Set up Python

First time only:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

In every new terminal:

```bash
source .venv/bin/activate
```

## Run the tests

| What | Command |
|---|---|
| All tests | `python -m pytest` |
| One file | `python -m pytest tests/test_simulator.py` |
| One test | `python -m pytest tests/test_simulator.py::test_station_id` |
| Full comparison for a failure | add `-vv` |

Save your files first (`Cmd+S`): pytest only sees what is saved.

## Work on a task

1. Start from an up-to-date `main`:

   ```bash
   git switch main
   git pull
   git switch -c feature/short-name
   ```

   Use `docs/short-name` for documentation and `test/short-name` for tests.

2. Write the test, then the code, then run all tests.
3. Check and commit:

   ```bash
   git status
   git diff
   git add path/to/file
   git commit -m "Describe the change"
   ```

4. Publish the branch:

   ```bash
   git push -u origin feature/short-name
   ```

5. On GitHub: open a pull request, check "Files changed", then "Squash and merge".
6. Tidy up:

   ```bash
   git switch main
   git pull
   git branch -d feature/short-name
   ```

## Code style

Docstrings follow the Google style:

```python
def example(distance: float) -> float:
    """Say in one sentence what the function does.

    Args:
        distance: What it means, including the unit.

    Returns:
        What comes out, including special cases.
    """
```

The Ruff extension in VS Code formats Python files and sorts imports on save.
Its messages are switched off. User settings (`settings.json`):

```json
"ruff.lint.enable": false,
"[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
        "source.organizeImports.ruff": "explicit"
    }
}
```
