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


def test_report_with_warnings_uses_one_snapshot_and_keeps_bytes_api(life, monkeypatch):
    from assistant_core.life import core

    life.add_event("Büro Ж 会议 Ж", DAY.isoformat())
    before = life.path.read_bytes()
    calls = []
    render = core.render_report

    def capture(*args, **kwargs):
        result = render(*args, **kwargs)
        calls.append(result)
        return result

    monkeypatch.setattr(core, "render_report", capture)
    data, warnings = life.report_with_warnings("day", DAY, " PDF ")
    assert len(calls) == 1
    assert data == calls[0]["pdf_bytes"] and data.startswith(b"%PDF")
    assert warnings == calls[0]["warnings"] and len(warnings) == 1
    assert "Ж 会 议" in warnings[0] and "html" in warnings[0].lower()
    assert life.path.read_bytes() == before
    html, notes = life.report_with_warnings("day", DAY, "html")
    assert notes == [] and "Büro Ж 会议 Ж" in html.decode()
    assert isinstance(life.report("day", DAY, "pdf"), bytes)
    assert life.path.read_bytes() == before


def test_report_warnings_follow_calendar_and_do_not_create_the_live_file(life):
    data, notes = life.report_with_warnings("day", DAY, "pdf")
    assert data.startswith(b"%PDF") and notes == [] and not life.path.exists()
    life.add_event("Rückruf", DAY.isoformat(), calendar_id="user")
    life.add_event("Treffen", DAY.isoformat(), calendar_id="gesundheit", location="東京")
    assert life.report_with_warnings("day", DAY, "pdf", "user")[1] == []
    assert "東 京" in life.report_with_warnings("day", DAY, "pdf", "gesundheit")[1][0]


@pytest.mark.parametrize("kind", ["html", "pdf", "md", "txt", "ics"])
def test_plain_report_with_warnings_preserves_all_formats(life, kind):
    life.add_event("München", DAY.isoformat())
    data, warnings = life.report_with_warnings("day", DAY, kind)
    assert isinstance(data, bytes) and data and warnings == []
    if kind not in ("ics", "pdf"):  # Separate renderings may carry a timestamp.
        assert data == life.report("day", DAY, kind)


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


def test_ics_identity_is_the_routine_and_local_due_day(life, tmp_path):
    import re

    def uid(source, day=DAY, view="day"):
        return set(re.findall(rb"^UID:([^\r\n]+)", source.report(view, day, "ics"), re.MULTILINE))

    number = life.add_routine(ROUTINE, DAY)
    first = uid(life)
    assert len(first) == 1 and b"2027-03-10@routine.mile201" in next(iter(first))
    assert b"DTSTART;VALUE=DATE:20270310" in life.report("day", DAY, "ics")
    life.update_routine(number, {**ROUTINE, "name": "Changed"})
    assert uid(Life(life.path), view="month") == first
    other = Life(tmp_path / "independent.db")
    other.add_routine(ROUTINE, DAY)
    assert not uid(other) & first
    life.add_routine(ROUTINE, DAY)
    assert len(uid(life)) == 2
    life.complete_routine(number, DAY)
    assert uid(life, date(2027, 3, 17)).isdisjoint(first)
    assert len(uid(life, date(2027, 3, 17))) == 1
    life.delete_routine(number)
    other.delete_routine(1)
    old_id = other.add_routine(ROUTINE, DAY)
    before = uid(other)
    other.delete_routine(old_id)
    assert other.add_routine(ROUTINE, DAY) == old_id
    assert not uid(other) & before


def test_exchange_upgrade_is_explicit_atomic_and_repeatable(life):
    from assistant_core import ExchangeNotPrepared

    life.add_routine(ROUTINE, DAY)
    life.add_routine(ROUTINE, DAY)
    with closing(sqlite3.connect(life.path)) as db:
        db.execute("CREATE TABLE old AS SELECT id, name, category, interval_type, interval_value, "
                   "specific_day, is_active, description, next_due_at FROM routines")
        db.execute("DROP TABLE routines")
        db.execute("ALTER TABLE old RENAME TO routines")
        db.execute("CREATE TRIGGER refusal BEFORE UPDATE ON routines WHEN OLD.id = 2 "
                   "BEGIN SELECT RAISE(ABORT, 'fixture'); END")
        db.commit()
    original = life.path.read_bytes()
    with pytest.raises(ExchangeNotPrepared):
        life.report("day", DAY, "ics")
    with pytest.raises(ExchangeNotPrepared):
        life.routines_for_exchange()
    assert life.report("day", DAY, "ics", "user").startswith(b"BEGIN:VCALENDAR")
    assert life.path.read_bytes() == original
    with pytest.raises(sqlite3.IntegrityError):
        life.prepare_exchange()
    with closing(sqlite3.connect(life.path)) as db:
        assert "exchange_id" not in {row[1] for row in db.execute("PRAGMA table_info(routines)")}
        db.execute("DROP TRIGGER refusal")
        db.commit()
    assert life.prepare_exchange() == 2
    rows = life.routines_for_exchange()
    assert len({row["exchange_id"] for row in rows}) == 2
    restarted = Life(life.path)
    assert restarted.prepare_exchange() == 0
    before = life.path.read_bytes()
    assert restarted.routines_for_exchange() == rows
    assert restarted.report("day", DAY, "ics").count(b"UID:") == 2
    assert life.path.read_bytes() == before


def test_export_does_not_create_a_missing_store(life):
    assert life.routines_for_exchange() == []
    assert life.report("day", DAY, "ics").startswith(b"BEGIN:VCALENDAR")
    with pytest.raises(sqlite3.OperationalError):
        life.prepare_exchange()
    assert not life.path.exists()

@pytest.mark.parametrize("fmt", ["ICS", "  iCs ", "ics"])
def test_exports_survive_ics_returning_to_the_same_calendar(life, fmt):
    from assistant_core.kalender import kalender_core as core

    number = life.add_routine(ROUTINE, DAY)
    source = life.report("day", DAY, "ics").decode()
    uid = core.parse_ics_events(source)[0]["uid"]
    for destination in ("user", "routinen"):
        core.import_ics(life.path, source, calendar_id=destination, raw_text=True)
    # A distinct event with an identical title and date must stay visible.
    life.add_event(ROUTINE["name"], DAY.isoformat())
    life.update_routine(number, {**ROUTINE, "name": "Revised routine"})
    original = life.path.read_bytes()

    for calendars in ("all", "routinen", "user", "user, routinen"):
        report = Life(life.path).report("day", DAY, fmt, calendars)
        events = core.parse_ics_events(report.decode())
        assert len(events) == (1 if calendars == "routinen" else 2)
        assert [row["title"] for row in events if row["uid"] == uid] == [
            ROUTINE["name"] if calendars == "user" else "Revised routine"
        ]
    assert life.path.read_bytes() == original
    assert len(life.events("day", DAY)) == 2
    assert len(life.events("day", DAY, routines=False)) == 3
    assert len(life.events("day", DAY, "user")) == 2


@pytest.mark.parametrize("fmt", ["ICS", "  iCs "])
def test_unprepared_export_rejects_all_accepted_ics_spellings(life, fmt):
    from assistant_core import ExchangeNotPrepared

    life.add_routine(ROUTINE, DAY)
    with closing(sqlite3.connect(life.path)) as db, db:
        db.execute("UPDATE routines SET exchange_id=NULL")
    original = life.path.read_bytes()
    with pytest.raises(ExchangeNotPrepared):
        life.report("day", DAY, fmt)
    assert life.path.read_bytes() == original


def test_report_uses_the_selected_output_format(life, monkeypatch):
    from assistant_core.kalender import kalender_core as core

    life.add_routine(ROUTINE, DAY)
    assert life.report("day", DAY, " PDF ").startswith(b"%PDF")
    expected = core.parse_ics_events(life.report("day", DAY, "ics").decode())[0]["uid"]
    original = core.load_kalender_config

    def default_ics(*args, **kwargs):
        config = original(*args, **kwargs)
        config["config"]["output"]["default_format"] = "ics"
        return config

    monkeypatch.setattr(core, "load_kalender_config", default_ics)
    assert core.parse_ics_events(life.report("day", DAY, "").decode())[0]["uid"] == expected
