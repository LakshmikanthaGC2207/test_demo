# ToDo CLI App

A small Python CLI to manage your to-do list with a JSON-backed store.

## Install

Option A: Run without installing (dev usage):

```bash
PYTHONPATH=src python3 -m todo_cli.cli --help
```

Option B: Install (editable):

```bash
pip install -e .
python3 -m todo_cli.cli --help
```

## Usage

By default, data is stored at `~/.todo_cli/todos.json`. You can override with `--store` or the `TODO_CLI_DIR` env var.

```bash
# Add
python3 -m todo_cli.cli add "Buy milk" --notes "2% organic" --due "tomorrow"

# List pending
python3 -m todo_cli.cli list

# List all (including completed)
python3 -m todo_cli.cli list --all

# Complete and reopen
python3 -m todo_cli.cli complete 1
python3 -m todo_cli.cli reopen 1

# Edit
python3 -m todo_cli.cli edit 1 --title "Buy milk and bread" --notes "Whole wheat"

# Delete
python3 -m todo_cli.cli delete 1

# Clear completed or everything
python3 -m todo_cli.cli clear --done
python3 -m todo_cli.cli clear

# Stats
python3 -m todo_cli.cli stats
```

## Configuration

- `--store PATH`: Use a specific JSON file
- `TODO_CLI_DIR`: Directory that will hold `todos.json`