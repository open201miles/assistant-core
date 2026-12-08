# SPDX-License-Identifier: MIT
"""Behavioural tests against the exact BACH ``messages`` DDL (schema.sql, main f42c8cc)."""
import logging
import sqlite3
import threading
import time

import pytest

from assistant_core import MessageStore, OrderWorker, default_db_path, messages, pending_orders, run_once

BACH_MESSAGES_DDL = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    direction TEXT NOT NULL CHECK(direction IN ('inbox', 'outbox')),
    sender TEXT NOT NULL,
    recipient TEXT NOT NULL,
    subject TEXT,
    body TEXT NOT NULL,
    body_type TEXT DEFAULT 'text' CHECK(body_type IN ('text', 'markdown', 'html', 'json')),
    priority INTEGER DEFAULT 0,
    status TEXT DEFAULT 'unread' CHECK(status IN ('unread', 'read', 'archived', 'deleted')),
    tags TEXT,
    parent_id INTEGER REFERENCES messages(id),
    thread_id TEXT,
    topic TEXT,
    attachments TEXT,
    metadata TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    read_at TIMESTAMP,
    archived_at TIMESTAMP
, dist_type INTEGER DEFAULT 0);
"""


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "bach.db"
    with sqlite3.connect(path) as conn:
        conn.executescript(BACH_MESSAGES_DDL)
    return str(path)


@pytest.fixture
def store(db_path):
    return MessageStore(db_path)


class FailedAnswer(str):
    PREFIX = "Backend-Fehler: "


def test_store_creates_no_tables(db_path):
    """One data canon: the module must never add schema to the consumer's DB."""
    before = _tables(db_path)
    MessageStore(db_path).list()
    assert _tables(db_path) == before == ["messages"]


def test_create_order_matches_bach_semantics(store):
    msg_id = store.create_order("ollama", "Bitte fasse zusammen", subject="Zusammenfassung", priority=1)
    row = store.get(msg_id)
    assert row["direction"] == "outbox" and row["sender"] == "user" and row["recipient"] == "ollama"
    assert row["status"] == "unread" and row["priority"] == 1 and row["subject"] == "Zusammenfassung"


def test_list_filters_like_the_gui(store):
    a = store.create_order("ollama", "a")
    b = store.create_order("buddha", "b")
    store.mark_read(a)
    store.archive(b)
    c = store.create_order("ollama", "c")
    store.delete(c)
    assert {m["id"] for m in store.list()} == {a, b}
    assert [m["id"] for m in store.list(status="read")] == [a]
    assert [m["id"] for m in store.list(include_archived=False)] == [a]
    assert [m["id"] for m in store.list(partner="buddha")] == [b]
    assert store.list(direction="inbox") == []
    assert store.get(c)["status"] == "deleted"


def test_mark_all_read_and_unread_count(store):
    store.create_order("ollama", "x")
    store.create_order("ollama", "y")
    assert store.unread_count() == 2
    assert store.mark_all_read() == 2
    assert store.unread_count() == 0
    assert store.mark_all_read() == 0


def test_pending_orders_and_file_reply_link_by_parent_id(store):
    order_id = store.create_order("Ollama", "Was ist 2+2?", subject="Rechnen")
    store.create_order("user-only", "nicht fuer einen Agenten")
    pending = store.pending_orders()
    assert [o["id"] for o in pending] == [order_id]
    reply_id = store.file_reply(pending[0], "4")
    reply = store.get(reply_id)
    assert reply["direction"] == "inbox" and reply["sender"] == "Ollama" and reply["recipient"] == "user"
    assert reply["parent_id"] == order_id and reply["subject"] == "Re: Rechnen"
    assert store.pending_orders() == []
    assert store.partners() == ["Ollama"]


def test_deleted_and_empty_orders_are_not_pending(db_path, store):
    empty = store.create_order("ollama", "")
    gone = store.create_order("ollama", "weg")
    store.delete(gone)
    with sqlite3.connect(db_path) as conn:
        assert pending_orders(conn) == []
    assert empty and gone


def test_run_once_keeps_failed_orders_pending(store, db_path):
    ok = store.create_order("ollama", "gut")
    bad = store.create_order("bach", "boom")

    def process(text, chat_id):
        assert chat_id.startswith("msg-")
        if text == "boom":
            raise RuntimeError("backend down")
        return f"Antwort auf {text}"

    assert run_once(db_path, process) == 1
    assert [o["id"] for o in store.pending_orders()] == [bad]
    assert store.get(ok) and store.list(direction="inbox")[0]["body"] == "Antwort auf gut"


def test_run_once_keeps_failed_answer_pending(store, db_path):
    order_id = store.create_order("ollama", "noch einmal versuchen")

    def process(_text, _chat_id):
        return FailedAnswer(f"{FailedAnswer.PREFIX}ReadTimeout")

    assert run_once(db_path, process) == 0
    assert [o["id"] for o in store.pending_orders()] == [order_id]
    assert store.list(direction="inbox") == []

    with sqlite3.connect(db_path) as conn:
        order = pending_orders(conn)[0]
        assert messages.file_reply(conn, order, process("", "")) == 0
    assert [o["id"] for o in store.pending_orders()] == [order_id]


def test_run_once_log_omits_provider_exception_details(store, db_path, caplog):
    canary_marker = "CANARY-provider-secret"
    path = "C:/private/CANARY/provider-response.json"
    body = "CANARY response body"
    error_name = "CanaryNamedProviderFailure"
    error_type = type(error_name, (RuntimeError,), {})
    order_id = store.create_order("ollama", body)

    def process(_text, _chat_id):
        raise error_type(f"{canary_marker}; path={path}; response={body}")

    with caplog.at_level(logging.WARNING, logger="assistant_core.messages"):
        assert run_once(db_path, process) == 0

    diagnostic = caplog.text
    assert f"#{order_id}" in diagnostic
    assert "error_class=provider_exception" in diagnostic
    assert all(record.exc_info is None for record in caplog.records)
    for sensitive in (error_name, canary_marker, path, body):
        assert sensitive not in diagnostic


def test_worker_cycle_log_omits_exception_and_database_details(tmp_path, monkeypatch, caplog):
    canary_marker = "CANARY-worker-secret"
    db_path = str(tmp_path / "CANARY-private" / "bach.db")
    error_name = "CanaryNamedWorkerFailure"
    error_type = type(error_name, (OSError,), {})
    attempted = threading.Event()
    stop = threading.Event()

    def fail_cycle(*_args, **_kwargs):
        attempted.set()
        raise error_type(f"{canary_marker}; database={db_path}")

    monkeypatch.setattr(messages, "run_once", fail_cycle)
    with caplog.at_level(logging.WARNING, logger="assistant_core.messages"):
        thread = messages.start_worker(db_path, lambda _text, _chat_id: "", interval=0.01, stop=stop)
        assert attempted.wait(1.0)
        deadline = time.monotonic() + 1.0
        while "error_class=worker_cycle_exception" not in caplog.text and time.monotonic() < deadline:
            time.sleep(0.01)
        stop.set()
        thread.join(1.0)

    assert not thread.is_alive()
    diagnostic = caplog.text
    assert "error_class=worker_cycle_exception" in diagnostic
    assert all(record.exc_info is None for record in caplog.records)
    for sensitive in (error_name, canary_marker, db_path):
        assert sensitive not in diagnostic


def test_order_worker_polls_and_stops(store):
    store.create_order("ollama", "poll mich")
    seen = threading.Event()

    def process(text, chat_id):
        seen.set()
        return "ok"

    worker = OrderWorker(store, process, interval=0.05)
    thread = worker.start()
    assert seen.wait(2.0), "worker never processed the order"
    worker.stop()
    time.sleep(0.1)
    assert not thread.is_alive()
    assert store.pending_orders() == []
    assert worker.run_once() == 0


def test_default_db_path_reads_only_the_env(monkeypatch):
    monkeypatch.delenv("BACH_DB", raising=False)
    assert default_db_path() is None
    monkeypatch.setenv("BACH_DB", "  C:/somewhere/bach.db ")
    assert default_db_path() == "C:/somewhere/bach.db"


def _tables(db_path):
    with sqlite3.connect(db_path) as conn:
        return sorted(r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"))
