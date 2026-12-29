"""The offline calendar keeps the same appointment in the API and in exported files."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date

import pytest

from assistant_core import Life
from assistant_core.kalender import kalender_core as core

DAY = date(2027, 3, 10)


@pytest.fixture
def life(tmp_path):
    return Life(tmp_path / "calendar #1.db")


def statuses(life):
    return {entry["id"]: entry["status"] for entry in life.events("day", DAY)}


@pytest.mark.parametrize(("state", "ics_state"), [
    ("planned", "CONFIRMED"), ("done", "CONFIRMED"),
    ("tentative", "TENTATIVE"), ("cancelled", "CANCELLED"),
])
def test_export_and_reimport_status(life, tmp_path, state, ics_state):
    life.add_event("Visit", DAY.isoformat(), status=state)
    before = life.path.read_bytes()
    text = life.report("day", DAY, "ics").decode()
    assert life.path.read_bytes() == before
    lines = text.splitlines()
    assert lines.count("BEGIN:VEVENT") == 1
    assert [line for line in lines if line.startswith("STATUS:")] == ["STATUS:" + ics_state]
    assert lines.count("X-KALENDER-STATUS:DONE") == int(state == "done")
    assert core.parse_ics_events(text)[0]["status"] == state
    other = Life(tmp_path / "other.db")
    result = core.import_ics(other.path, text, raw_text=True)
    again = core.import_ics(other.path, text, raw_text=True)
    assert result["imported"] == again["unchanged"] == 1
    assert statuses(other) == {result["event_ids"][0]: state}


@pytest.mark.parametrize("old_value", ["COMPLETED", "DONE", "completed"])
def test_accept_old_values_but_never_write_completed(life, old_value):
    raw = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:one\r\n"
           "SUMMARY:Visit\r\nDTSTART;VALUE=DATE:20270310\r\n"
           f"STATUS:{old_value}\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
    core.import_ics(life.path, raw, raw_text=True)
    assert list(statuses(life).values()) == ["done"]
    out = life.report("day", DAY, "ics").decode()
    assert "STATUS:CONFIRMED\r\nX-KALENDER-STATUS:DONE\r\n" in out
    assert "STATUS:COMPLETED" not in out


def test_repeated_import_preserves_local_completion_unless_cancelled(life):
    key = life.add_event("Visit", DAY.isoformat())
    initial = life.report("day", DAY, "ics").decode()
    assert life.set_event_status(key, "done") == "done"
    changed = initial.replace("SUMMARY:Visit", "SUMMARY:Moved")
    assert core.import_ics(life.path, changed, calendar_id="user", raw_text=True)["updated"] == 1
    assert statuses(life) == {key: "done"}
    cancelled = changed.replace("STATUS:CONFIRMED", "STATUS:CANCELLED\r\nX-KALENDER-STATUS:DONE")
    assert core.import_ics(life.path, cancelled, calendar_id="user", raw_text=True)["updated"] == 1
    assert statuses(life) == {key: "cancelled"}
    assert "X-KALENDER-STATUS:DONE" not in life.report("day", DAY, "ics").decode()


def test_linked_mirrors_change_together_but_not_independent_copies(life):
    root = life.add_event("Trip", DAY.isoformat())
    mirror = life.move_event(root, "mirror", "tickets")
    second = life.move_event(mirror, "mirror", "finanzen")
    copy = life.move_event(root, "clone", "gesundheit")
    same = life.add_event("Trip", DAY.isoformat())
    for action, target, result in [
        ("done", mirror, "done"), ("done", second, "done"), ("open", root, "planned"),
        ("tentative", second, "tentative"), ("cancelled", root, "cancelled"),
        ("planned", mirror, "planned"),
    ]:
        assert life.set_event_status(target, action) == action
        assert statuses(Life(life.path)) == {
            root: result, mirror: result, second: result, copy: "planned", same: "planned",
        }
        lines = life.report("day", DAY, "ics").decode().splitlines()
        assert lines.count("BEGIN:VEVENT") == 5
        assert lines.count("X-KALENDER-STATUS:DONE") == (3 if result == "done" else 0)


def test_partial_mirror_write_rolls_back(life):
    root = life.add_event("Visit", DAY.isoformat())
    mirror = life.move_event(root, "mirror", "tickets")
    with closing(sqlite3.connect(life.path)) as conn, conn:
        conn.execute("""CREATE TRIGGER stop_change BEFORE UPDATE OF status ON events
                      WHEN OLD.link_mode = 'mirror' AND NEW.status = 'done'
                      BEGIN SELECT RAISE(ABORT, 'busy'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="busy"):
        life.set_event_status(root, "done")
    assert statuses(life) == {root: "planned", mirror: "planned"}


def test_missing_store_is_never_created_by_status_change(life):
    with pytest.raises(KeyError):
        life.set_event_status("unknown", "done")
    assert not life.path.exists()
    life.path.touch()
    with pytest.raises(KeyError):
        life.set_event_status("unknown", "done")
    assert life.path.read_bytes() == b""


def test_rotated_store_is_not_recreated(life, monkeypatch):
    key = life.add_event("Visit", DAY.isoformat())
    original = life.path.read_bytes()
    connect = sqlite3.connect
    backup = life.path.with_suffix(".before")

    def rotate(*args, **kwargs):
        life.path.rename(backup)
        return connect(*args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", rotate)
    with pytest.raises(KeyError):
        life.set_event_status(key, "done")
    assert not life.path.exists()
    assert backup.read_bytes() == original


def test_bad_input_and_unavailable_store_do_not_imply_success(life, monkeypatch):
    key = life.add_event("Visit", DAY.isoformat())
    with pytest.raises(ValueError):
        life.set_event_status(key, "deleted")
    with pytest.raises(KeyError):
        life.set_event_status("unknown", "done")
    assert statuses(life) == {key: "planned"}

    def denied(*args, **kwargs):
        raise sqlite3.OperationalError("access denied")

    monkeypatch.setattr(sqlite3, "connect", denied)
    with pytest.raises(sqlite3.OperationalError, match="access denied"):
        life.set_event_status(key, "done")
