# SPDX-License-Identifier: MIT
"""Only synthetic local stores. No application profile or outside service is required."""
import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

import pytest

from assistant_core.health_summary import health_summary

TODAY = date(2028, 2, 1)
SCHEMA = """
CREATE TABLE examination_plans(planned_date TEXT, done_date TEXT, created_at TEXT);
CREATE TABLE diagnoses(status TEXT, label TEXT);
CREATE TABLE symptoms(recorded_at TEXT, note TEXT);
CREATE TABLE energy_logs(recorded_at TEXT, spoon_budget INTEGER);
"""


def store(tmp_path, script=SCHEMA):
    path = tmp_path.resolve() / "synthetic #1.db"
    with closing(sqlite3.connect(path)) as db:
        db.executescript(script)
    return path


def test_only_public_aggregates_and_valid_calendar_dates(tmp_path, caplog, capsys):
    path = store(tmp_path, SCHEMA + """
        INSERT INTO examination_plans VALUES
            ('2028-01-31', NULL, NULL), ('2028-02-01', '', NULL),
            ('2028-02-29T10:00:00Z', NULL, '2028-01-01'), ('2028-02-30', NULL, NULL),
            ('2028-03-02', NULL, NULL), ('2028-03-03', NULL, NULL),
            ('2028-02-14', '2028-01-30', NULL);
        INSERT INTO diagnoses VALUES ('aktiv', 'private-marker'), ('other', 'private-marker');
        INSERT INTO symptoms VALUES ('2028-02-01 09:00:00', 'private-marker'), ('9999-13-40', 'private-marker');
        INSERT INTO energy_logs VALUES
            ('2028-01-30T14:00:00', 8), ('2028-01-30 15:00:00', 2), ('2028-01-30 15:00:00', 4),
            ('2028-01-31', 0), ('2028-01-31', 11), ('2028-01-31', 3.5), ('2028-02-31', 7);
    """)
    before = path.read_bytes(), path.stat().st_mtime_ns
    result = health_summary(path, today=TODAY)
    assert result == {
        "status": "ok", "data_source": "measured", "data-source": "measured", "local_only": True, "zero_pii": True,
        "upcoming_exams_30d": 3, "active_entries_count": 1, "spoon_budget": 4, "last_recorded_at": "2028-02-01",
    }
    assert before == (path.read_bytes(), path.stat().st_mtime_ns)
    assert list(path.parent.iterdir()) == [path]
    assert not caplog.records and capsys.readouterr() == ("", "")


def test_absent_store_is_not_created_and_empty_schema_has_measured_zeroes(tmp_path, monkeypatch):
    folder = tmp_path.resolve()
    monkeypatch.setenv("MEDIZIN_STORE", str(folder / "unused"))
    empty = health_summary(folder / "absent.db")
    assert empty["data_source"] == empty["data-source"] == "empty_configured"
    assert empty["reason_code"] == "health_store_not_created_yet"
    assert not list(folder.iterdir())
    measured = health_summary(store(folder))
    assert measured["data_source"] == "measured"
    assert measured["upcoming_exams_30d"] == measured["active_entries_count"] == 0
    assert measured["spoon_budget"] is measured["last_recorded_at"] is None


def test_optional_columns_and_unknown_measurements(tmp_path):
    path = store(tmp_path, """
        CREATE TABLE examination_plans(planned_date TEXT);
        INSERT INTO examination_plans VALUES ('2027-12-31'), ('2028-01-01'), ('2028-01-31');
    """)
    result = health_summary(path, today=date(2027, 12, 31))
    assert result["upcoming_exams_30d"] == 2
    assert result["active_entries_count"] is None
    assert result["last_recorded_at"] is None


@pytest.mark.parametrize("sql", [
    "CREATE TABLE unrelated(note TEXT)",
    "CREATE TABLE diagnoses(other TEXT)",
    "CREATE TABLE examination_plans(planned_date BLOB)",
    "CREATE TABLE energy_logs(recorded_at TEXT)",
    "CREATE TABLE symptoms(recorded_at TEXT); CREATE VIEW diagnoses AS SELECT 'aktiv' AS status",
])
def test_unrecognized_or_incomplete_contract_is_not_a_measurement(tmp_path, sql):
    result = health_summary(store(tmp_path, sql))
    assert result["data_source"] == "unavailable"
    assert result["reason_code"] == "health_source_unavailable"


@pytest.mark.parametrize("cloud", ["OneDrive - Demo", "Dropbox", "CloudStorage", "Mobile Documents", "iCloud Drive",
                                    "Google Drive", "GoogleDrive"])
def test_cloud_even_if_file_is_absent(tmp_path, cloud):
    result = health_summary(tmp_path.resolve() / cloud / "not-created.db")
    assert result["reason_code"] == "cloud_path_forbidden"
    assert result["status"] == result["data_source"] == result["data-source"] == "unavailable"


@pytest.mark.parametrize("suffix", ["-wal", "-shm", "-journal"])
def test_sidecars_block_even_an_otherwise_valid_snapshot(tmp_path, suffix):
    path = store(tmp_path)
    sidecar = Path(str(path) + suffix)
    sidecar.write_bytes(b"synthetic")
    assert health_summary(path)["status"] == "unavailable"
    assert sidecar.read_bytes() == b"synthetic"


def test_reject_links_to_files_and_parents(tmp_path):
    path = store(tmp_path)
    alias = path.parent / "alias"
    folder = path.parent / "folder"
    try:
        alias.symlink_to(path)
        folder.symlink_to(path.parent, target_is_directory=True)
    except OSError:
        pytest.skip("symlink creation unavailable")
    for item in (alias, folder / path.name, folder / "absent"):
        assert health_summary(item)["status"] == "unavailable"


def test_corrupt_or_nonlocal_sources_never_disclose_paths_or_errors(tmp_path, caplog, capsys):
    path = tmp_path.resolve() / "private-marker.db"
    path.write_bytes(b"private-marker")
    for item in (path, path.parent, Path("private-marker"), Path("//host.invalid/share/private-marker")):
        result = health_summary(item)
        assert result["status"] == "unavailable"
        assert "private-marker" not in json.dumps(result)
    assert not caplog.records and capsys.readouterr() == ("", "")


def test_access_time_alone_is_not_a_source_change(tmp_path, monkeypatch):
    import os

    original = sqlite3.connect
    path = store(tmp_path)
    os.utime(path, (1, path.stat().st_mtime))

    def readonly(database, **kwargs):
        assert database == path.as_uri() + "?mode=ro&immutable=1" and kwargs["uri"] is True
        return original(database, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", readonly)
    assert health_summary(path)["data_source"] == "measured"


def test_file_swap_during_read_discards_measurements(tmp_path, monkeypatch):
    path = store(tmp_path, SCHEMA + "INSERT INTO diagnoses VALUES ('aktiv', 'private-marker');")
    elsewhere = path.parent / "other"
    elsewhere.mkdir()
    other = store(elsewhere)
    original = sqlite3.connect

    class SwappingConnection(sqlite3.Connection):
        def close(self):
            super().close()
            path.rename(path.parent / "first.db")
            other.rename(path)

    def swap(*args, **kwargs):
        return original(*args, factory=SwappingConnection, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", swap)
    result = health_summary(path)
    assert result["status"] == "unavailable"
    assert result["active_entries_count"] is None

@pytest.mark.parametrize("plan,done,created", [
    ("planned_date", "Done_Date", "created_at"),
    ("planned_date", "DONE_DATE", "CREATED_AT"),
    ("PLANNED_DATE", "DONE_DATE", "CREATED_AT"),
    ("Planned_Date", "done_date", "created_at"),
])
def test_sqlite_column_case_does_not_reopen_completed_exams(tmp_path, plan, done, created):
    db = store(tmp_path, f"""
        CREATE TABLE Examination_Plans({plan} TEXT, {done} TEXT, {created} TEXT);
        INSERT INTO examination_plans VALUES ('2028-02-20', '2028-02-02', '2028-01-31');
        CREATE TABLE ENERGY_LOGS(RECORDED_AT TEXT, SPOON_BUDGET INTEGER);
        INSERT INTO energy_logs VALUES ('2028-01-30', 5);
        CREATE TABLE Diagnoses(Status TEXT);
        INSERT INTO diagnoses VALUES ('aktiv');
    """)
    result = health_summary(db, today=TODAY)
    assert result["data_source"] == "measured"
    assert result["upcoming_exams_30d"] == 0
    assert result["last_recorded_at"] == "2028-02-02"
    assert result["active_entries_count"] == 1
    assert result["spoon_budget"] == 5


@pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 31, 0), reason="no generated columns")
def test_generated_completion_date_is_not_treated_as_an_absent_column(tmp_path):
    db = store(tmp_path, """
        CREATE TABLE examination_plans(planned_date TEXT, created_at TEXT,
            done_date TEXT GENERATED ALWAYS AS (created_at) VIRTUAL);
        INSERT INTO examination_plans VALUES ('2028-02-20', '2028-01-31');
    """)
    assert health_summary(db, today=TODAY)["data_source"] == "unavailable"
