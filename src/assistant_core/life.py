# SPDX-License-Identifier: MIT
"""Appointments and personal routines in one local SQLite file. The caller chooses the file."""

from __future__ import annotations

import sqlite3
from calendar import monthrange
from collections.abc import Iterable, Mapping
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from uuid import uuid4

from .kalender import kalender_core as core

ROUTINE_CALENDAR = "routinen"
DAYS = {"taeglich": 1, "woechentlich": 7}
MONTHS = {"monatlich": 1, "quartal": 3, "halbjaehrlich": 6, "jaehrlich": 12}
INTERVALS = (*DAYS, *MONTHS)
FIELDS = ("name", "description", "category", "priority", "interval_type", "interval_value", "specific_day",
          "duration_minutes", "assigned_agent")
_ROUTINES = """
CREATE TABLE IF NOT EXISTS routines (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT, category TEXT, interval_type TEXT,
    interval_value INTEGER DEFAULT 1, specific_day TEXT, last_completed_at TEXT, next_due_at TEXT,
    is_active INTEGER DEFAULT 1, priority INTEGER DEFAULT 2, duration_minutes INTEGER, assigned_agent TEXT,
    exchange_id TEXT UNIQUE
)
"""


def next_due(done: date, interval: str, value: int = 1) -> date:
    """The next date after `done`. In a month that is too short it is the last day."""
    if value < 1 or interval not in INTERVALS:
        raise ValueError("unknown interval")
    if interval in DAYS:
        return done + timedelta(days=DAYS[interval] * value)
    years, month = divmod(done.month - 1 + MONTHS[interval] * value, 12)
    year = done.year + years
    return date(year, month + 1, min(done.day, monthrange(year, month + 1)[1]))


def _window(view: str, day: date) -> dict[str, str]:
    """The arguments of the calendar core for the day, week, month or year that contains `day`."""
    key, value = {
        "day": ("day_str", day.isoformat()),
        "week": ("week_from", (day - timedelta(days=day.weekday())).isoformat()),
        "month": ("month_str", f"{day:%Y-%m}"),
        "year": ("year_str", f"{day:%Y}"),
    }[view]
    return {"view": view, key: value}


class ExchangeNotPrepared(ValueError):
    """Call Life.prepare_exchange on the existing routine store before exchanging it."""


def _exchange_id(row: Mapping[str, Any]) -> str:
    value = row["exchange_id"]
    if not isinstance(value, str) or len(value) != 32 or any(c not in "0123456789abcdef" for c in value):
        raise ExchangeNotPrepared
    return value


def _occurrence_uid(event: Mapping[str, Any], *, required: bool = False) -> str | None:
    try:
        return f"{_exchange_id(event)}-{event['date']}@routine.mile201"
    except ExchangeNotPrepared:
        if required:
            raise
        return None


class Life:
    """Calendar and routines of one person. Unknown ids raise KeyError, wrong values ValueError."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)

    def _open(self) -> sqlite3.Connection:
        if not self.path.exists():
            self.path.touch(mode=0o600)
        db = core._open_store(self.path)
        db.execute(_ROUTINES)
        # A table taken over from mile200 has no column for the agent.
        if "assigned_agent" not in {row["name"] for row in db.execute("PRAGMA table_info(routines)")}:
            db.execute("ALTER TABLE routines ADD COLUMN assigned_agent TEXT")
        db.commit()
        return db

    def _change(self, sql: str, values: Mapping[str, Any] | Iterable[Any], record: object = None) -> int:
        with closing(self._open()) as db, db:
            row = db.execute(sql, values)
            if record is not None and not row.rowcount:
                raise KeyError(record)
            return int(row.lastrowid or 0)

    # Appointments -----------------------------------------------------------------------------------------------
    def calendars(self) -> list[dict[str, Any]]:
        with closing(self._open()) as db:
            due = db.execute("SELECT count(*) FROM routines WHERE is_active = 1 AND next_due_at > ''").fetchone()[0]
        rows = core.list_calendars(self.path)
        for row in rows:
            row["count"] = row["event_count"] + (due if row["id"] == ROUTINE_CALENDAR else 0)
        return rows

    def events(self, view: str, day: date, calendars: str = "all", routines: bool = True) -> list[dict[str, Any]]:
        """Appointments and due routines of the period. An entry without a time has `time` None."""
        first, last, _ = core.resolve_view_window(**_window(view, day))
        with closing(self._open()) as db:
            due = db.execute("SELECT * FROM routines WHERE is_active = 1 AND substr(next_due_at, 1, 10) BETWEEN ? AND ?",
                             (first.isoformat(), last.isoformat())).fetchall()
        found = core.get_events_by_date_range(self.path, first.isoformat(), last.isoformat(), calendar=calendars)
        if routines and ROUTINE_CALENDAR in (core.parse_calendar_filter(calendars) or [ROUTINE_CALENDAR]):
            occurrences = [{"id": f"routine_{row['id']}", "title": row["name"], "date": row["next_due_at"][:10], "time": None,
                       "end_time": None, "location": row["category"], "description": row["description"],
                       "calendar_id": ROUTINE_CALENDAR, "category": "routine", "status": "planned", "is_routine": True,
                       "exchange_id": dict(row).get("exchange_id")}
                      for row in due]
            # The selected live routine takes precedence over its own imported copies.
            # Keep appointments with the same title or date but a different identity.
            uids = {uid for event in occurrences if (uid := _occurrence_uid(event))}
            found = [event for event in found
                     if event.get("ics_uid") not in uids and event.get("external_id") not in uids]
            found.extend(occurrences)
        return sorted(found, key=lambda event: (event["date"], event["time"] or ""))

    def add_event(self, title: str, day: str, time: str | None = None, **fields: Any) -> str:
        self._open().close()
        return core.add_event(self.path, title, day, time, **fields)

    def move_event(self, event_id: str, action: str, calendar_id: str) -> str:
        """`mirror`, `transfer` or `clone` the appointment. Returns the id of the entry in `calendar_id`."""
        with closing(self._open()) as db:
            if db.execute("SELECT 1 FROM events WHERE id = ?", (event_id,)).fetchone() is None:
                raise KeyError(event_id)
        moves = {"mirror": core.mirror_event, "transfer": core.transfer_event, "clone": core.clone_event}
        if action not in moves:
            raise ValueError("unknown action")
        result = moves[action](self.path, event_id, calendar_id)
        return str(result["id"])

    def set_event_status(self, event_id: str, status: str) -> str:
        """Acknowledge the host's 'open' command and store it as the calendar's 'planned' state."""
        state = "planned" if status == "open" else status
        if state not in core.VALID_EVENT_STATUSES:
            raise ValueError("invalid event status")

        # The core's file opener also initializes calendars. This command can only
        # update an existing appointment, even if the file disappears during a rotation.
        try:
            connection = sqlite3.connect(self.path.absolute().as_uri() + "?mode=rw", uri=True)
        except sqlite3.OperationalError as exc:
            try:
                self.path.stat()
            except FileNotFoundError:
                raise KeyError(event_id) from exc
            raise
        with closing(connection) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'events'").fetchone() is None:
                raise KeyError(event_id)
            row = db.execute("SELECT link_mode, source_event_id FROM events WHERE id = ?", (event_id,)).fetchone()
            if row is None:
                raise KeyError(event_id)
            root = row[1] if row[0] == "mirror" and row[1] else event_id
            db.execute(
                """UPDATE events SET status = ?, updated_at = ?
                   WHERE id = ? OR (link_mode = 'mirror' AND source_event_id = ?)""",
                (state, datetime.now(timezone.utc).isoformat(), root, root),
            )
        return status

    def delete_event(self, event_id: str) -> None:
        if not core.delete_event(self.path, event_id):
            raise KeyError(event_id)

    def prepare_exchange(self) -> int:
        """Explicit upgrade of an existing Life store. Never run this during an export."""
        with closing(sqlite3.connect(self.path.resolve().as_uri() + "?mode=rw", uri=True)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if "exchange_id" not in {row[1] for row in db.execute("PRAGMA table_info(routines)")}:
                db.execute("ALTER TABLE routines ADD COLUMN exchange_id TEXT")
                db.execute("CREATE UNIQUE INDEX routine_exchange_ids ON routines(exchange_id)")
            count = db.execute("UPDATE routines SET exchange_id = lower(hex(randomblob(16))) "
                               "WHERE exchange_id IS NULL").rowcount
            return count

    def routines_for_exchange(self) -> list[dict[str, Any]]:
        """Stable library entries without local identifiers, completion history or agent assignments."""
        if not self.path.exists():
            return []
        with closing(sqlite3.connect(self.path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            columns = {row[1] for row in db.execute("PRAGMA table_info(routines)")}
            if not columns:
                return []
            if "exchange_id" not in columns:
                raise ExchangeNotPrepared
            rows = db.execute("SELECT exchange_id, name, description, interval_type, interval_value, "
                              "specific_day, is_active FROM routines ORDER BY id")
            return [{**dict(row), "exchange_id": _exchange_id(row)} for row in rows]

    def report(self, view: str, day: date, fmt: str, calendars: str = "all") -> bytes:
        """The period as html, pdf, md, txt or ics, due routines included."""
        return self.report_with_warnings(view, day, fmt, calendars)[0]

    def report_with_warnings(
        self, view: str, day: date, fmt: str, calendars: str = "all"
    ) -> tuple[bytes, list[str]]:
        """Return the file and its display warnings from the same calendar snapshot."""
        if not fmt:
            cfg = core.load_kalender_config()["config"]
            fmt = (cfg.get("output") or {}).get("default_format") or "html"
        fmt = str(fmt).strip().lower()
        if fmt not in core.VALID_REPORT_FORMATS:
            raise ValueError(f"Unknown report format: {fmt!r}")
        # Use the same snapshot for appointments and routines. Only the private copy may be upgraded.
        with TemporaryDirectory() as folder:
            copy = Path(folder) / "report.db"
            if self.path.exists():
                uri = self.path.resolve().as_uri() + "?mode=ro"
                with closing(sqlite3.connect(uri, uri=True)) as source, closing(sqlite3.connect(copy)) as target:
                    source.backup(target)
            snapshot = Life(copy)
            due = [(event, _occurrence_uid(event, required=fmt == "ics"))
                   for event in snapshot.events(view, day, calendars) if event.get("is_routine")]
            # An import into another calendar can have a prefixed ics_uid but the
            # original external_id. Reconcile only the isolated report snapshot.
            if due:
                with closing(sqlite3.connect(copy)) as db, db:
                    db.executemany("DELETE FROM events WHERE ics_uid = ? OR external_id = ?",
                                   [(uid, uid) for _, uid in due if uid])
            for event, uid in due:
                core.add_event(copy, event["title"], event["date"], location=event["location"],
                               calendar_id=ROUTINE_CALENDAR, ics_uid=uid)
            result = core.render_report(copy, fmt=fmt, calendar=calendars, **_window(view, day))
        data = result["pdf_bytes"] if fmt == "pdf" else result["content"].encode()
        return data, result["warnings"]

    # Routines ---------------------------------------------------------------------------------------------------
    def routines(self, today: date) -> list[dict[str, Any]]:
        with closing(self._open()) as db:
            rows = [dict(row) for row in db.execute(
                f"SELECT id, {', '.join(FIELDS)}, last_completed_at, next_due_at, is_active FROM routines"
                " ORDER BY priority, name")]
        for row in rows:
            due = (row["next_due_at"] or "")[:10] if row["is_active"] else ""
            row.update(is_active=bool(row["is_active"]), is_due_today=due == today.isoformat(),
                       is_overdue=bool(due) and due < today.isoformat())
        return rows

    @staticmethod
    def _routine(values: Mapping[str, Any]) -> dict[str, Any]:
        row = {**dict.fromkeys(FIELDS), "priority": 2, "interval_value": 1, **values}
        if set(row) != set(FIELDS) or not str(row["name"] or "").strip():
            raise ValueError("a routine needs a name and only known fields")
        next_due(date(2000, 1, 1), row["interval_type"], row["interval_value"])
        return row

    def add_routine(self, values: Mapping[str, Any], today: date) -> int:
        params = {**self._routine(values), "next_due_at": today.isoformat()}
        with closing(self._open()) as db, db:
            if "exchange_id" in {row[1] for row in db.execute("PRAGMA table_info(routines)")}:
                params["exchange_id"] = uuid4().hex
            fields = ", ".join(params)
            placeholders = ", ".join(":" + field for field in params)
            return int(db.execute(f"INSERT INTO routines ({fields}) VALUES ({placeholders})", params).lastrowid)

    def update_routine(self, routine_id: int, values: Mapping[str, Any]) -> None:
        self._change(f"UPDATE routines SET {', '.join(f'{f} = :{f}' for f in FIELDS)} WHERE id = :id",
                     {**self._routine(values), "id": routine_id}, routine_id)

    def complete_routine(self, routine_id: int, today: date) -> date:
        with closing(self._open()) as db:
            row = db.execute("SELECT interval_type, interval_value FROM routines WHERE id = ?", (routine_id,)).fetchone()
        if row is None:
            raise KeyError(routine_id)
        due = next_due(today, row[0], row[1] or 1)
        self._change("UPDATE routines SET last_completed_at = ?, next_due_at = ? WHERE id = ?",
                     (today.isoformat(), due.isoformat(), routine_id), routine_id)
        return due

    def delete_routine(self, routine_id: int) -> None:
        self._change("DELETE FROM routines WHERE id = ?", (routine_id,), routine_id)
