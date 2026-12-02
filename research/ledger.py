"""Persist checkpoints and conservative, atomic API request reservations."""
from contextlib import closing
import json
import sqlite3


class BudgetExceeded(RuntimeError):
    pass


class UncertainCharge(RuntimeError):
    pass


class Ledger:
    def __init__(self, path, limit, reserve):
        # Monetary quantities use integer millionths of a dollar.
        if not 0 <= reserve <= limit:
            raise ValueError("Invalid budget reserve")
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS budget (id INTEGER PRIMARY KEY CHECK(id=1),
                    cap INTEGER NOT NULL, reserve INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY,
                    held INTEGER NOT NULL, actual INTEGER, response TEXT);
                CREATE TABLE IF NOT EXISTS trials (id TEXT PRIMARY KEY, result TEXT NOT NULL);
            """)
            db.execute("INSERT OR IGNORE INTO budget VALUES (1, ?, ?)", (limit, reserve))
            if db.execute("SELECT cap, reserve FROM budget").fetchone() != (limit, reserve):
                raise ValueError("Budget differs from the existing run ledger")

    def reserve(self, key, maximum):
        if maximum <= 0:
            raise ValueError("Positive request bound required")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT response FROM requests WHERE id=?", (key,)).fetchone()
            if prior is not None:
                if prior[0] is None:
                    raise UncertainCharge("Prior request has an uncertain charge. Reconciliation required.")
                return json.loads(prior[0])
            cap, reserve = db.execute("SELECT cap, reserve FROM budget").fetchone()
            spent = db.execute("SELECT COALESCE(SUM(COALESCE(actual, held)), 0) FROM requests").fetchone()[0]
            if spent + maximum > cap - reserve:
                raise BudgetExceeded("Request would exceed the reserved spending cap")
            db.execute("INSERT INTO requests VALUES (?, ?, NULL, NULL)", (key, maximum))
        return None

    def settle(self, key, actual, response):
        if actual < 0 or response is None:
            raise ValueError("Invalid settlement")
        with closing(sqlite3.connect(self.path)) as db, db:
            update = db.execute("UPDATE requests SET actual=?, response=? WHERE id=? AND actual IS NULL",
                                (actual, json.dumps(response), key))
            if update.rowcount != 1:
                raise ValueError("Request reservation is absent or settled")
            held = db.execute("SELECT held FROM requests WHERE id=?", (key,)).fetchone()[0]
        if actual > held:
            raise BudgetExceeded("Provider usage exceeded reservation. Halt and reconcile.")

    def checkpoint(self, trial_id, result):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO trials VALUES (?, ?)", (trial_id, json.dumps(result)))

    def load(self, trial_id):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT result FROM trials WHERE id=?", (trial_id,)).fetchone()
            return json.loads(row[0]) if row else None
