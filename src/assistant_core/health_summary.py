# SPDX-License-Identifier: MIT
"""U4A projection for an explicitly selected, stationary local SQLite snapshot."""
from __future__ import annotations

import os
import re
import sqlite3
import stat
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path

_CLOUD = ("onedrive", "dropbox", "icloud", "googledrive", "cloudstorage", "mobiledocuments")
_REQUIRED = {
    "examination_plans": {"planned_date"},
    "diagnoses": {"status"},
    "symptoms": {"recorded_at"},
    "energy_logs": {"recorded_at", "spoon_budget"},
}


def _result(source: str, reason: str | None = None) -> dict:
    return {
        "status": "unavailable" if source == "unavailable" else "ok",
        "data_source": source, "data-source": source, "local_only": True, "zero_pii": True,
        "upcoming_exams_30d": None, "active_entries_count": None, "spoon_budget": None, "last_recorded_at": None,
        **({"reason_code": reason} if reason else {}),
    }


def _snapshot(path: Path) -> os.stat_result:
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not (stat.S_ISREG if part == path else stat.S_ISDIR)(info.st_mode)):
            raise ValueError
    if info.st_nlink != 1:
        raise ValueError
    # immutable=1 must never silently omit an outstanding journal or WAL.
    for suffix in ("-wal", "-shm", "-journal"):
        try:
            path.with_name(path.name + suffix).lstat()
        except FileNotFoundError:
            continue
        raise ValueError
    return info


def _stamp(value: object) -> str | None:
    """Normalize for local calendar comparisons without exporting time or arbitrary text."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[ T].{1,40})?", value):
        return None
    try:
        stamp = datetime.fromisoformat(value.removesuffix("Z") if len(value) > 10 else value)
    except ValueError:
        return None
    return stamp.replace(tzinfo=None).isoformat()


def _measure(db: sqlite3.Connection, today: date) -> dict:
    db.execute("PRAGMA query_only=ON")
    db.execute("PRAGMA trusted_schema=OFF")
    db.execute("PRAGMA temp_store=MEMORY")
    db.create_function("u4a_stamp", 1, _stamp)
    available = {}
    for table, required in _REQUIRED.items():
        row = db.execute("SELECT type, sql FROM sqlite_master WHERE name=? COLLATE NOCASE", (table,)).fetchone()
        if not row:
            continue
        if row[0] != "table" or not row[1].upper().startswith("CREATE TABLE "):
            raise ValueError
        # SQLite compares these ASCII identifiers without regard to case. table_info
        # omits generated columns, which could hide a completion date and reopen an exam.
        optional = {"done_date", "created_at"} if table == "examination_plans" else set()
        columns = {}
        for field in db.execute(f"PRAGMA table_xinfo({table})"):
            key = field[1].lower() if field[1].isascii() else field[1]
            if key in required or key in optional:
                if field[6] != 0:
                    raise ValueError
                columns[key] = field[2].upper()
        if not required <= columns.keys():
            raise ValueError
        for key in required | (optional & columns.keys()):
            kind = columns[key]
            if key == "spoon_budget":
                if kind and "INT" not in kind:
                    raise ValueError
            elif kind and kind not in {"TEXT", "DATE", "DATETIME", "TIMESTAMP"} and "CHAR" not in kind:
                raise ValueError
        available[table] = columns
    if not available:
        raise ValueError

    result = _result("measured")
    dates = []
    if "examination_plans" in available:
        columns = available["examination_plans"]
        open_only = " AND (done_date IS NULL OR done_date = '')" if "done_date" in columns else ""
        until = today + timedelta(days=min(30, (date.max - today).days))
        result["upcoming_exams_30d"] = db.execute(
            "SELECT count(*) FROM examination_plans WHERE substr(u4a_stamp(planned_date),1,10) BETWEEN ? AND ?"
            + open_only, (today.isoformat(), until.isoformat()),
        ).fetchone()[0]
        for col in ("done_date", "created_at"):
            if col in columns:
                dates.append(db.execute(f"SELECT max(u4a_stamp({col})) FROM examination_plans").fetchone()[0])
    if "diagnoses" in available:
        result["active_entries_count"] = db.execute("SELECT count(*) FROM diagnoses WHERE status='aktiv'").fetchone()[0]
    for table in ("symptoms", "energy_logs"):
        if table in available:
            dates.append(db.execute(f"SELECT max(u4a_stamp(recorded_at)) FROM {table}").fetchone()[0])
    if "energy_logs" in available:
        row = db.execute(
            "SELECT spoon_budget FROM energy_logs WHERE typeof(spoon_budget)='integer' AND spoon_budget BETWEEN 1 AND 10 "
            "AND u4a_stamp(recorded_at) IS NOT NULL ORDER BY u4a_stamp(recorded_at) DESC, rowid DESC LIMIT 1"
        ).fetchone()
        if row:
            result["spoon_budget"] = row[0]
    result["last_recorded_at"] = max((value[:10] for value in dates if value), default=None)
    return result


def health_summary(path: Path, *, today: date | None = None) -> dict:
    """Read aggregate values only. The caller must supply a local, quiescent file, never a live database."""
    unavailable = _result("unavailable", "health_source_unavailable")
    if (not isinstance(path, Path) or not path.is_absolute() or ".." in path.parts
            or str(path).startswith(("//", "\\\\")) or ":" in str(path)[len(path.drive):]):
        return unavailable
    for part in path.parts:
        name = re.sub(r"[\s_-]+", "", part.casefold())
        if any(marker in name for marker in _CLOUD):
            return _result("unavailable", "cloud_path_forbidden")
    try:
        try:
            before = _snapshot(path)
        except FileNotFoundError:
            return _result("empty_configured", "health_store_not_created_yet")
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True, timeout=0)) as db:
            result = _measure(db, today or date.today())
        after = _snapshot(path)
        # A read can change atime. Identity, size and modification metadata must remain stable.
        if (not os.path.samestat(before, after) or before.st_size != after.st_size
                or before.st_mtime_ns != after.st_mtime_ns or before.st_ctime_ns != after.st_ctime_ns):
            return unavailable
        return result
    except (OSError, sqlite3.Error, ValueError, OverflowError):
        return unavailable
