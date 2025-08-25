from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional


ISO = "%Y-%m-%dT%H:%M:%S.%fZ"


@dataclass
class TodoItem:
    id: int
    title: str
    done: bool = False
    created_at: str = datetime.utcnow().strftime(ISO)
    updated_at: str = datetime.utcnow().strftime(ISO)
    due: Optional[str] = None
    notes: Optional[str] = None


class JsonStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"last_id": 0, "items": []})

    def _read(self) -> dict:
        with self.path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data: dict) -> None:
        tmp = self.path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp.replace(self.path)

    def list_items(self, include_done: bool = True) -> List[TodoItem]:
        data = self._read()
        items = [TodoItem(**it) for it in data.get("items", [])]
        if not include_done:
            items = [it for it in items if not it.done]
        return items

    def add_item(self, title: str, due: Optional[str] = None, notes: Optional[str] = None) -> TodoItem:
        now = datetime.utcnow().strftime(ISO)
        data = self._read()
        new_id = data.get("last_id", 0) + 1
        item = TodoItem(
            id=new_id,
            title=title,
            done=False,
            created_at=now,
            updated_at=now,
            due=due,
            notes=notes,
        )
        data["last_id"] = new_id
        items = data.get("items", [])
        items.append(asdict(item))
        data["items"] = items
        self._write(data)
        return item

    def _update(self, item_id: int, update: dict) -> Optional[TodoItem]:
        data = self._read()
        items = data.get("items", [])
        for i, raw in enumerate(items):
            if raw.get("id") == item_id:
                raw.update(update)
                raw["updated_at"] = datetime.utcnow().strftime(ISO)
                items[i] = raw
                data["items"] = items
                self._write(data)
                return TodoItem(**raw)
        return None

    def set_done(self, item_id: int, done: bool) -> Optional[TodoItem]:
        return self._update(item_id, {"done": done})

    def edit(
        self,
        item_id: int,
        title: Optional[str] = None,
        due: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Optional[TodoItem]:
        update: dict = {}
        if title is not None:
            update["title"] = title
        if due is not None:
            update["due"] = due
        if notes is not None:
            update["notes"] = notes
        if not update:
            return self.get(item_id)
        return self._update(item_id, update)

    def delete(self, item_id: int) -> bool:
        data = self._read()
        items = data.get("items", [])
        new_items = [it for it in items if it.get("id") != item_id]
        deleted = len(new_items) != len(items)
        if deleted:
            data["items"] = new_items
            self._write(data)
        return deleted

    def clear(self, done_only: bool = False) -> int:
        data = self._read()
        items = data.get("items", [])
        if done_only:
            remaining = [it for it in items if not it.get("done", False)]
        else:
            remaining = []
        count_deleted = len(items) - len(remaining)
        data["items"] = remaining
        if not remaining:
            data["last_id"] = 0
        self._write(data)
        return count_deleted

    def get(self, item_id: int) -> Optional[TodoItem]:
        data = self._read()
        for raw in data.get("items", []):
            if raw.get("id") == item_id:
                return TodoItem(**raw)
        return None

    def stats(self) -> dict:
        items = self.list_items(include_done=True)
        total = len(items)
        done = len([it for it in items if it.done])
        pending = total - done
        return {"total": total, "done": done, "pending": pending}

