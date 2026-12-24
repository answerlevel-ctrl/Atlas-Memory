"""Transactional SQLite persistence for long-running social simulations.

The database is the durable history. In SQLite-backed mode the simulation keeps
only the current day's events/ledger and the latest diary entry per citizen in RAM.
"""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
import sqlite3
from typing import Iterable


class SQLiteHistoryStore:
    SCHEMA_VERSION = 1

    def __init__(self, path: str | Path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA synchronous=NORMAL")
        self.connection.execute("PRAGMA foreign_keys=ON")
        self._create_schema()

    def _create_schema(self) -> None:
        self.connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS citizens (
                citizen_id TEXT PRIMARY KEY,
                state_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS households (
                household_id TEXT PRIMARY KEY,
                state_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                day TEXT NOT NULL,
                actor_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                target_id TEXT,
                amount INTEGER NOT NULL,
                description TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_events_day_actor
                ON events(day, actor_id, sequence);
            CREATE INDEX IF NOT EXISTS idx_events_actor_day
                ON events(actor_id, day, sequence);
            CREATE TABLE IF NOT EXISTS ledger (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                day TEXT NOT NULL,
                account TEXT NOT NULL,
                amount INTEGER NOT NULL,
                memo TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_ledger_event ON ledger(event_id);
            CREATE INDEX IF NOT EXISTS idx_ledger_day ON ledger(day, sequence);
            CREATE TABLE IF NOT EXISTS diaries (
                citizen_id TEXT NOT NULL,
                day TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                PRIMARY KEY(citizen_id, day)
            );
            CREATE INDEX IF NOT EXISTS idx_diaries_day ON diaries(day, citizen_id);
            """
        )
        current = self.get_metadata("schema_version")
        if current is not None and int(current) != self.SCHEMA_VERSION:
            raise RuntimeError(
                f"unsupported SQLite schema version {current}; "
                f"expected {self.SCHEMA_VERSION}"
            )
        self.set_metadata("schema_version", str(self.SCHEMA_VERSION))

    def get_metadata(self, key: str) -> str | None:
        row = self.connection.execute(
            "SELECT value FROM metadata WHERE key = ?", (key,)
        ).fetchone()
        return None if row is None else str(row["value"])

    def set_metadata(self, key: str, value: str) -> None:
        self.connection.execute(
            "INSERT INTO metadata(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )
        self.connection.commit()

    @property
    def last_day(self) -> str | None:
        return self.get_metadata("last_day")

    def commit_day(self, day: str, seed: int, event_ordinal: int, citizens, households,
                   events: Iterable, ledger: Iterable, diaries: Iterable) -> None:
        if self.last_day is not None and day <= self.last_day:
            raise ValueError(
                f"day {day} is not after persisted day {self.last_day}"
            )
        # Feed SQLite one row at a time: large daily batches must not be copied
        # into a second set of Python lists before the transaction is written.
        citizen_rows = (
            (person.citizen_id, json.dumps(asdict(person), ensure_ascii=False, sort_keys=True))
            for person in citizens
        )
        household_rows = (
            (household.household_id, json.dumps(asdict(household), ensure_ascii=False, sort_keys=True))
            for household in households
        )
        event_rows = (
            (event.day, event.actor_id, event.kind, event.target_id,
             event.amount, event.description)
            for event in events
        )
        ledger_rows = (
            (line.event_id, line.day, line.account, line.amount, line.memo)
            for line in ledger
        )
        diary_rows = (
            (citizen_id, entry["date"], entry["title"], entry["body"])
            for citizen_id, entry in diaries
        )

        with self.connection:
            self.connection.executemany(
                "INSERT INTO citizens(citizen_id, state_json) VALUES(?, ?) "
                "ON CONFLICT(citizen_id) DO UPDATE SET state_json=excluded.state_json",
                citizen_rows,
            )
            self.connection.executemany(
                "INSERT INTO households(household_id, state_json) VALUES(?, ?) "
                "ON CONFLICT(household_id) DO UPDATE SET state_json=excluded.state_json",
                household_rows,
            )
            self.connection.executemany(
                "INSERT INTO events(day, actor_id, kind, target_id, amount, description) "
                "VALUES(?, ?, ?, ?, ?, ?)", event_rows,
            )
            self.connection.executemany(
                "INSERT INTO ledger(event_id, day, account, amount, memo) "
                "VALUES(?, ?, ?, ?, ?)", ledger_rows,
            )
            self.connection.executemany(
                "INSERT INTO diaries(citizen_id, day, title, body) VALUES(?, ?, ?, ?)",
                diary_rows,
            )
            self.connection.executemany(
                "INSERT INTO metadata(key, value) VALUES(?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                [("seed", str(seed)), ("event_ordinal", str(event_ordinal)), ("last_day", day)],
            )

    def load_state(self) -> tuple[list[dict], list[dict], int, str | None, int]:
        citizens = [
            json.loads(row["state_json"])
            for row in self.connection.execute(
                "SELECT state_json FROM citizens ORDER BY citizen_id"
            )
        ]
        households = [
            json.loads(row["state_json"])
            for row in self.connection.execute(
                "SELECT state_json FROM households ORDER BY household_id"
            )
        ]
        seed = int(self.get_metadata("seed") or 19)
        event_ordinal = int(self.get_metadata("event_ordinal") or 0)
        return citizens, households, seed, self.last_day, event_ordinal

    def iter_events(self, day: str | None = None, citizen_id: str | None = None):
        clauses, params = [], []
        if day is not None:
            clauses.append("day = ?")
            params.append(day)
        if citizen_id is not None:
            clauses.append("actor_id = ?")
            params.append(citizen_id)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        rows = self.connection.execute(
            "SELECT day, actor_id, kind, target_id, amount, description "
            "FROM events" + where + " ORDER BY sequence", params
        )
        for row in rows:
            yield dict(row)

    def history_events(self, day: str | None = None, citizen_id: str | None = None) -> list[dict]:
        return list(self.iter_events(day, citizen_id))

    def iter_ledger(self, day: str | None = None, event_id: str | None = None):
        clauses, params = [], []
        if day is not None:
            clauses.append("day = ?")
            params.append(day)
        if event_id is not None:
            clauses.append("event_id = ?")
            params.append(event_id)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        rows = self.connection.execute(
            "SELECT event_id, day, account, amount, memo FROM ledger" + where
            + " ORDER BY sequence", params
        )
        for row in rows:
            yield dict(row)

    def history_ledger(self, day: str | None = None, event_id: str | None = None) -> list[dict]:
        return list(self.iter_ledger(day, event_id))

    def iter_diaries(self, citizen_id: str | None = None,
                        start_day: str | None = None, end_day: str | None = None) -> Iterable[dict]:
        clauses, params = [], []
        if citizen_id is not None:
            clauses.append("citizen_id = ?")
            params.append(citizen_id)
        if start_day is not None:
            clauses.append("day >= ?")
            params.append(start_day)
        if end_day is not None:
            clauses.append("day <= ?")
            params.append(end_day)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        rows = self.connection.execute(
            "SELECT citizen_id, day, title, body FROM diaries" + where
            + " ORDER BY day, citizen_id", params
        )
        for row in rows:
            yield dict(row)

    def history_diaries(self, citizen_id: str | None = None,
                        start_day: str | None = None, end_day: str | None = None) -> list[dict]:
        return list(self.iter_diaries(citizen_id, start_day, end_day))

    def counts(self) -> dict[str, int]:
        return {
            table: int(self.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
            for table in ("citizens", "households", "events", "ledger", "diaries")
        }

    def audit_ledger(self) -> None:
        rows = self.connection.execute(
            "SELECT event_id, SUM(amount) AS balance FROM ledger "
            "GROUP BY event_id HAVING SUM(amount) != 0 ORDER BY event_id"
        ).fetchall()
        if rows:
            raise AssertionError(
                "unbalanced persisted ledger events: "
                + str({row["event_id"]: row["balance"] for row in rows})
            )

    def close(self) -> None:
        if self.connection is not None:
            self.connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            self.connection.close()
            self.connection = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
