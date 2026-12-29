import sqlite3
import unicodedata

from flask import current_app, g

# AUTOINCREMENT: an id is never used again, so a page left open can't change a thing added later.
SCHEMA = """
CREATE TABLE IF NOT EXISTS item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL UNIQUE,
    packed INTEGER NOT NULL DEFAULT 0
)
"""


def _db():
    """The database connection of this request, opened when it's first needed."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute(SCHEMA)
    return g.db


def close(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _key(name):
    """Two names with the same key are the same thing: case doesn't count, accents do."""
    return unicodedata.normalize("NFC", name).casefold()


def items():
    return _db().execute("SELECT id, name, packed FROM item ORDER BY id").fetchall()


def add(name):
    """Add a thing. If it's already on the list, add nothing and return its name there."""
    key = _key(name)
    with _db() as db:
        added = db.execute(
            "INSERT INTO item (name, name_key) VALUES (?, ?) ON CONFLICT (name_key) DO NOTHING",
            (name, key),
        )
        if added.rowcount:
            return None
        return db.execute(
            "SELECT name FROM item WHERE name_key = ?", (key,)
        ).fetchone()["name"]


def set_packed(item_id, packed):
    with _db() as db:
        db.execute("UPDATE item SET packed = ? WHERE id = ?", (packed, item_id))


def remove(item_id):
    with _db() as db:
        db.execute("DELETE FROM item WHERE id = ?", (item_id,))


def untick_all():
    with _db() as db:
        db.execute("UPDATE item SET packed = 0")
