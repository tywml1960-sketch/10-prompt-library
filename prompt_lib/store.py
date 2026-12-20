"""Prompts are code: they deserve storage, tags, variables and search."""

from __future__ import annotations

import json
import re
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

VARIABLE_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_\-]+)\s*\}\}")

SCHEMA = """
CREATE TABLE IF NOT EXISTS prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    body TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '[]',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);
"""


def variables(body: str) -> list[str]:
    """Variable names used in a prompt, in order, without duplicates."""
    seen: list[str] = []
    for match in VARIABLE_RE.finditer(body):
        if match.group(1) not in seen:
            seen.append(match.group(1))
    return seen


def render(body: str, values: dict[str, str]) -> str:
    """Fill {{variables}}; raise when one is missing instead of shipping a blank."""
    missing = [name for name in variables(body) if name not in values]
    if missing:
        raise KeyError(f"متغيرات ناقصة: {', '.join(missing)}")
    return VARIABLE_RE.sub(lambda match: str(values[match.group(1)]), body)


@dataclass
class Prompt:
    id: int
    name: str
    body: str
    tags: list[str]
    created_at: float
    updated_at: float

    def as_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "body": self.body, "tags": self.tags,
            "variables": variables(self.body),
        }


class PromptStore:
    def __init__(self, path: str | Path = "prompts.db") -> None:
        self.connection = sqlite3.connect(str(path))
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    def save(self, name: str, body: str, tags: list[str] | None = None) -> Prompt:
        """Create or update a prompt by name."""
        if not name.strip() or not body.strip():
            raise ValueError("الاسم والنص مطلوبين")
        now = time.time()
        existing = self.get(name)
        tags_json = json.dumps(tags if tags is not None else (existing.tags if existing else []), ensure_ascii=False)
        if existing:
            self.connection.execute(
                "UPDATE prompts SET body = ?, tags = ?, updated_at = ? WHERE name = ?",
                (body, tags_json, now, name),
            )
        else:
            self.connection.execute(
                "INSERT INTO prompts (name, body, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (name, body, tags_json, now, now),
            )
        self.connection.commit()
        return self.get(name)  # type: ignore[return-value]

    def get(self, name: str) -> Prompt | None:
        row = self.connection.execute("SELECT * FROM prompts WHERE name = ?", (name,)).fetchone()
        return self._row(row) if row else None

    def search(self, query: str = "", tag: str = "") -> list[Prompt]:
        rows = self.connection.execute("SELECT * FROM prompts ORDER BY updated_at DESC").fetchall()
        results = []
        for row in rows:
            prompt = self._row(row)
            if query and query.lower() not in (prompt.name + " " + prompt.body).lower():
                continue
            if tag and tag not in prompt.tags:
                continue
            results.append(prompt)
        return results

    def delete(self, name: str) -> bool:
        cursor = self.connection.execute("DELETE FROM prompts WHERE name = ?", (name,))
        self.connection.commit()
        return cursor.rowcount > 0

    def export_markdown(self) -> str:
        lines = ["# مكتبة البرومبتات", ""]
        for prompt in self.search():
            lines.append(f"## {prompt.name}")
            if prompt.tags:
                lines.append(f"`{'` `'.join(prompt.tags)}`")
            lines.append("")
            lines.append("```text")
            lines.append(prompt.body)
            lines.append("```")
            lines.append("")
        return "\n".join(lines)

    def _row(self, row: sqlite3.Row) -> Prompt:
        return Prompt(row["id"], row["name"], row["body"], json.loads(row["tags"]), row["created_at"], row["updated_at"])

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "PromptStore":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
