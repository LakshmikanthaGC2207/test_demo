from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Optional

from .storage import JsonStore


DEFAULT_DIR = Path(os.environ.get("TODO_CLI_DIR", str(Path.home() / ".todo_cli")))
STORE_FILE = DEFAULT_DIR / "todos.json"


def _store(path: Optional[Path]) -> JsonStore:
    if path is None:
        path = STORE_FILE
    return JsonStore(path)


def cmd_add(args: argparse.Namespace) -> None:
    store = _store(args.store)
    item = store.add_item(title=args.title, due=args.due, notes=args.notes)
    print(f"Added #{item.id}: {item.title}")


def cmd_list(args: argparse.Namespace) -> None:
    store = _store(args.store)
    items = store.list_items(include_done=args.all)
    if not items:
        print("No todos.")
        return
    for it in items:
        status = "✔" if it.done else "⏺"
        print(f"{status} #{it.id} {it.title}")


def cmd_complete(args: argparse.Namespace) -> None:
    store = _store(args.store)
    updated = store.set_done(args.item_id, True)
    if not updated:
        raise SystemExit("Item not found")
    print(f"Completed #{args.item_id}")


def cmd_reopen(args: argparse.Namespace) -> None:
    store = _store(args.store)
    updated = store.set_done(args.item_id, False)
    if not updated:
        raise SystemExit("Item not found")
    print(f"Reopened #{args.item_id}")


def cmd_edit(args: argparse.Namespace) -> None:
    store = _store(args.store)
    updated = store.edit(args.item_id, title=args.title, due=args.due, notes=args.notes)
    if not updated:
        raise SystemExit("Item not found")
    print(f"Edited #{args.item_id}")


def cmd_delete(args: argparse.Namespace) -> None:
    store = _store(args.store)
    if not store.delete(args.item_id):
        raise SystemExit("Item not found")
    print(f"Deleted #{args.item_id}")


def cmd_clear(args: argparse.Namespace) -> None:
    store = _store(args.store)
    n = store.clear(done_only=args.done)
    print(f"Cleared {n} item(s)")


def cmd_stats(args: argparse.Namespace) -> None:
    store = _store(args.store)
    s = store.stats()
    print(f"Total: {s['total']}  Pending: {s['pending']}  Done: {s['done']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo", description="Simple to-do list CLI")
    parser.add_argument(
        "--store",
        dest="store",
        type=Path,
        default=None,
        help=f"Path to JSON store file (default: {STORE_FILE})",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new todo item")
    p_add.add_argument("title")
    p_add.add_argument("--due", default=None)
    p_add.add_argument("--notes", default=None)
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List todo items")
    p_list.add_argument("--all", dest="all", action="store_true", help="Include completed items")
    p_list.set_defaults(func=cmd_list)

    p_complete = sub.add_parser("complete", help="Mark an item complete")
    p_complete.add_argument("item_id", type=int)
    p_complete.set_defaults(func=cmd_complete)

    p_reopen = sub.add_parser("reopen", help="Reopen a completed item")
    p_reopen.add_argument("item_id", type=int)
    p_reopen.set_defaults(func=cmd_reopen)

    p_edit = sub.add_parser("edit", help="Edit an item")
    p_edit.add_argument("item_id", type=int)
    p_edit.add_argument("--title", default=None)
    p_edit.add_argument("--due", default=None)
    p_edit.add_argument("--notes", default=None)
    p_edit.set_defaults(func=cmd_edit)

    p_delete = sub.add_parser("delete", help="Delete an item")
    p_delete.add_argument("item_id", type=int)
    p_delete.set_defaults(func=cmd_delete)

    p_clear = sub.add_parser("clear", help="Clear items")
    p_clear.add_argument("--done", action="store_true", help="Only clear completed items")
    p_clear.set_defaults(func=cmd_clear)

    p_stats = sub.add_parser("stats", help="Show statistics")
    p_stats.set_defaults(func=cmd_stats)

    return parser


def main(argv: Optional[list[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()

