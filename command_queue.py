"""
NULLSAINT // COMMAND PROTOCOL
Persistent hardware command queue
"""

import sqlite3
import time
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).resolve().parent
DB = ROOT / "runtime/commands.sqlite3"
DB.parent.mkdir(exist_ok=True)


def connect():
    db = sqlite3.connect(DB, timeout=5)
    db.row_factory = sqlite3.Row
    return db


def initialize():
    with closing(connect()) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                value INTEGER NOT NULL,
                status TEXT DEFAULT 'PENDING',
                created REAL NOT NULL,
                result TEXT
            )
        """)


def submit(action, value):
    limits = {
        "brightness": (0, 100),
        "animation": (0, 1),
        "restore": (1, 1)
    }

    if not isinstance(action, str) or action not in limits:
        raise ValueError("Unsupported command")

    low, high = limits[action]

    if type(value) is not int or not low <= value <= high:
        raise ValueError("Invalid command value")

    with closing(connect()) as db, db:
        db.execute("""
            UPDATE commands SET status='EXPIRED'
            WHERE status='PENDING' AND created < ?
        """, (time.time() - 120,))

        count = db.execute("""
            SELECT COUNT(*) FROM commands
            WHERE status='PENDING'
        """).fetchone()[0]

        if count >= 10:
            raise ValueError("Command queue full")

        cursor = db.execute("""
            INSERT INTO commands (action, value, created)
            VALUES (?, ?, ?)
        """, (action, value, time.time()))

        return cursor.lastrowid


def claim():
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")

        db.execute("""
            UPDATE commands SET status='EXPIRED'
            WHERE status='PENDING' AND created < ?
        """, (time.time() - 120,))

        row = db.execute("""
            SELECT * FROM commands
            WHERE status='PENDING'
            ORDER BY id LIMIT 1
        """).fetchone()

        if row is None:
            return None

        db.execute("""
            UPDATE commands SET status='EXECUTING'
            WHERE id=?
        """, (row["id"],))

        return dict(row)


def finish(command_id, status, result):
    with closing(connect()) as db, db:
        db.execute("""
            UPDATE commands SET status=?, result=?
            WHERE id=?
        """, (status, result, command_id))


def recent():
    with closing(connect()) as db:
        return [
            dict(row) for row in db.execute("""
                SELECT * FROM commands
                ORDER BY id DESC LIMIT 20
            """)
        ]


def recover():
    with closing(connect()) as db, db:
        db.execute("""
            UPDATE commands SET status='INTERRUPTED'
            WHERE status='EXECUTING'
        """)


initialize()
