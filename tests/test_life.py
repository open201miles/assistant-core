"""Appointments and routines against a temporary store with invented entries."""
import sqlite3
from contextlib import closing
from datetime import date

import pytest

from assistant_core import Life
from assistant_core.life import next_due

DAY = date(2027, 3, 10)  # a Wednesday
ROUTINE = {"name": "Water the plants", "category": "Haushalt", "interval_type": "woechentlich"}


@pytest.fixture
def life(tmp_path):
    return Life(tmp_path / "life.db")


@pytest.mark.parametrize(("done", "interval", "value", "due"), [
    ("2027-03-10", "taeglich", 2, "2027-03-12"),
    ("2027-03-10", "woechentlich", 1, "2027-03-17"),
    ("2027-01-31", "monatlich", 1, "2027-02-28"),
    ("2027-11-30", "quartal", 1, "2028-02-29"),
    ("2027-08-31", "halbjaehrlich", 1, "2028-02-29"),
    ("2028-02-29", "jaehrlich", 1, "2029-02-28"),
    ("2027-12-15", "monatlich", 12, "2028-12-15"),
])
def test_next_due(done, interval, value, due):
    assert next_due(date.fromisoformat(done), interval, value).isoformat() == due


@pytest.mark.parametrize("wrong", [("weekly", 1), ("monatlich", 0), (None, 1)])
def test_an_unknown_interval_is_refused(wrong):
    with pytest.raises(ValueError):
        next_due(DAY, *wrong)


def test_views_calendars_and_moves(life):
    first = life.add_event("Dentist", "2027-03-10", "09:30", calendar_id="gesundheit")
    life.add_event("Trip", "2027-03-14")
    life.add_event("Later", "2027-04-01", "08:00")
    found = {view: [e["title"] for e in life.events(view, DAY)] for view in ("day", "week", "month", "year")}
    assert found == {"day": ["Dentist"], "week": ["Dentist", "Trip"], "month": ["Dentist", "Trip"],
                     "year": ["Dentist", "Trip", "Later"]}
    assert [e["title"] for e in life.events("year", DAY, "gesundheit")] == ["Dentist"]
    copy = life.move_event(first, "mirror", "user")
    assert copy != first and life.move_event(first, "transfer", "tickets") == first
    assert {e["calendar_id"] for e in life.events("day", DAY)} == {"user", "tickets"}
    life.delete_event(first)
    assert [e["id"] for e in life.events("day", DAY)] == [copy]
    for call in (lambda: life.delete_event(first), lambda: life.move_event("none", "clone", "user")):
        with pytest.raises(KeyError):
            call()
    with pytest.raises(ValueError):
        life.move_event(copy, "clone", "no-such-calendar")


def test_routines_appear_in_the_calendar_and_move_on(life):
    number = life.add_routine(ROUTINE, DAY)
    assert life.routines(DAY)[0]["is_due_today"] and life.routines(date(2027, 3, 11))[0]["is_overdue"]
    assert [e["id"] for e in life.events("day", DAY)] == [f"routine_{number}"]
    assert life.events("day", DAY, "user") == [] == life.events("day", DAY, routines=False)
    assert next(c["count"] for c in life.calendars() if c["id"] == "routinen") == 1
    assert life.complete_routine(number, DAY) == date(2027, 3, 17) == life.complete_routine(number, DAY)
    row = life.routines(DAY)[0]
    assert (row["is_due_today"], row["is_overdue"], row["last_completed_at"]) == (False, False, "2027-03-10")
    life.update_routine(number, {**ROUTINE, "name": "Water", "interval_type": "quartal"})
    assert life.routines(DAY)[0]["name"] == "Water" and life.routines(DAY)[0]["next_due_at"] == "2027-03-17"
    with pytest.raises(ValueError):
        life.update_routine(number, {**ROUTINE, "is_active": 0})
    life.delete_routine(number)
    for call in (life.delete_routine, lambda n: life.complete_routine(n, DAY), lambda n: life.update_routine(n, ROUTINE)):
        with pytest.raises(KeyError):
            call(number)


@pytest.mark.parametrize(("kind", "start"), [("html", b"<!"), ("pdf", b"%PDF"), ("md", b"#"), ("txt", b""), ("ics", b"BEGIN:VCALENDAR")])
def test_reports_include_routines_and_leave_the_store_alone(life, kind, start):
    life.add_event("Dentist", "2027-03-10", "09:30")
    life.add_routine(ROUTINE, DAY)
    report = life.report("month", DAY, kind)
    assert report.lower().startswith(start.lower())
    if kind != "pdf":
        assert b"Dentist" in report and b"Water the plants" in report
    with closing(sqlite3.connect(life.path)) as db:
        assert db.execute("SELECT count(*) FROM events").fetchone() == (1,)


def test_a_routines_table_from_mile200_is_kept(tmp_path):
    with closing(sqlite3.connect(tmp_path / "old.db")) as db:
        db.execute("CREATE TABLE routines (id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT, category TEXT,"
                   " interval_type TEXT, interval_value INTEGER, specific_day TEXT, last_completed_at TEXT, next_due_at TEXT,"
                   " is_active INTEGER, priority INTEGER, duration_minutes INTEGER, source TEXT)")
        db.execute("INSERT INTO routines (name, interval_type, next_due_at, is_active, priority)"
                   " VALUES ('Old', 'quartal', '2027-01-01', 1, 1)")
        db.commit()
    old = Life(tmp_path / "old.db")
    assert old.routines(DAY)[0]["is_overdue"]
    assert old.complete_routine(1, DAY) == date(2027, 6, 10)
