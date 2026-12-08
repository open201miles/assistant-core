# SPDX-License-Identifier: MIT
"""Message domain core: order messages ("Auftragsnachrichten") and their replies.

Extracted from BACH (``hub/_services/chat/message_worker.py`` plus the raw SQL
of the ``/api/messages`` endpoints in ``gui/server.py``) as wave 1 of the
BACH-GUI module cut (decision D-20260830-002, spec 2026-09-01).

Contract:

* **One data canon.** The module never owns tables. ``MessageStore`` is handed a
  SQLite path (the consumer's ``bach.db``); it reads and writes the existing
  ``messages`` table and creates nothing.
* **No UI toolkit, no HTTP.** Consumers (BACH GUI, unified-gui, a CLI) wire
  their endpoints and panels against this API.
* **Behaviour identical to BACH.** Every statement below is the one BACH ran
  before the extraction; only the call site moved.

An order is ``messages(direction='outbox', sender='user', recipient=<agent>)``.
Its reply is an *inbox* row whose ``parent_id`` points at the order -- that
link is the "answered" marker. No extra status, no second store.
"""
from __future__ import annotations

import logging
import os
import sqlite3
import threading
from collections.abc import Callable, Iterable
from datetime import datetime

log = logging.getLogger("assistant_core.messages")

DEFAULT_RECIPIENTS = ("ollama", "buddha", "bach")
POLL_SECONDS = 30
DB_ENV = "BACH_DB"
FAILED_ANSWER_PREFIX = "Backend-Fehler: "

ProcessFn = Callable[[str, str], str]


def _is_failed_answer(answer: object) -> bool:
    """Recognize BACH's provider-failure marker without importing BACH."""
    return isinstance(answer, str) and answer.startswith(FAILED_ANSWER_PREFIX)


def default_db_path() -> str | None:
    """The consumer's canonical database, if it announced one via ``BACH_DB``.

    This is the seam BACH already tolerates everywhere (``hub.bach_paths.BACH_DB``
    with the ``BACH_DB`` environment variable as fallback). The module reads the
    variable only; it never guesses a path of its own.
    """
    value = os.environ.get(DB_ENV, "").strip()
    return value or None


class MessageStore:
    """All reads and writes on the consumer's ``messages`` table."""

    def __init__(self, db_path: str | os.PathLike[str], timeout: float = 10.0) -> None:
        self.db_path = os.fspath(db_path)
        self.timeout = timeout

    # -- connection -------------------------------------------------------

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=self.timeout)
        conn.row_factory = sqlite3.Row
        return conn

    # -- GUI semantics (formerly raw SQL in gui/server.py) ----------------

    def create_order(self, recipient: str, body: str, subject: str | None = None, priority: int = 0) -> int:
        """File a user order to ``recipient``; returns the new message id."""
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO messages (direction, sender, recipient, subject, body, priority) "
                "VALUES ('outbox', 'user', ?, ?, ?, ?)",
                (recipient, subject, body, priority),
            )
            return int(cur.lastrowid or 0)

    def list(self, direction: str | None = None, status: str | None = None, partner: str | None = None,
             include_archived: bool = True, limit: int = 50) -> list[dict]:
        """Newest first, soft-deleted rows never included."""
        query = "SELECT * FROM messages WHERE status != 'deleted'"
        params: list[object] = []
        if direction:
            query += " AND direction = ?"
            params.append(direction)
        if status:
            query += " AND status = ?"
            params.append(status)
        elif not include_archived:
            query += " AND status != 'archived'"
        if partner:
            query += " AND (sender = ? OR recipient = ?)"
            params.extend([partner, partner])
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self.connect() as conn:
            return [dict(row) for row in conn.execute(query, params).fetchall()]

    def get(self, msg_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
            return dict(row) if row else None

    def mark_read(self, msg_id: int) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE messages SET status = 'read', read_at = ? WHERE id = ?",
                (datetime.now().isoformat(), msg_id),  # noqa: DTZ005 - preserve BACH's local timestamp format.
            )

    def mark_all_read(self) -> int:
        """Returns how many unread rows were marked."""
        with self.connect() as conn:
            cur = conn.execute(
                "UPDATE messages SET status = 'read', read_at = ? WHERE status = 'unread'",
                (datetime.now().isoformat(),),  # noqa: DTZ005 - preserve BACH's local timestamp format.
            )
            return int(cur.rowcount)

    def archive(self, msg_id: int) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE messages SET status = 'archived' WHERE id = ?", (msg_id,))

    def delete(self, msg_id: int) -> None:
        """Soft delete, exactly like BACH: the row stays, ``status`` becomes 'deleted'."""
        with self.connect() as conn:
            conn.execute("UPDATE messages SET status = 'deleted' WHERE id = ?", (msg_id,))

    def unread_count(self) -> int:
        with self.connect() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM messages WHERE status = 'unread'").fetchone()[0])

    def partners(self) -> list[str]:
        """Distinct non-user senders, as the GUI partner list uses them."""
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT sender FROM messages WHERE sender != 'user' AND sender IS NOT NULL ORDER BY sender"
            ).fetchall()
            return [row[0] for row in rows if row[0]]

    # -- worker semantics (formerly message_worker.py) ---------------------

    def pending_orders(self, recipients: Iterable[str] = DEFAULT_RECIPIENTS) -> list[dict]:
        with self.connect() as conn:
            return pending_orders(conn, recipients)

    def file_reply(self, order: dict, answer: str) -> int:
        with self.connect() as conn:
            return file_reply(conn, order, answer)


class OrderWorker:
    """Poll a store and answer pending orders through ``process(text, chat_id)``.

    ``process`` stays a callback: BACH injects ``ChatRuntime.process``; a test
    injects a stub. An exception from ``process`` or a ``FailedAnswer`` marker
    leaves the order pending (it is retried on the next poll). Only a
    successful returned string is filed as the reply.
    """

    def __init__(self, store: MessageStore, process: ProcessFn,
                 recipients: Iterable[str] = DEFAULT_RECIPIENTS, interval: float = POLL_SECONDS) -> None:
        self.store = store
        self.process = process
        self.recipients = tuple(recipients)
        self.interval = interval
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def run_once(self) -> int:
        """Answer every pending order once; returns how many were answered."""
        return run_once(self.store.db_path, self.process, self.recipients)

    def start(self, name: str = "assistant-order-worker") -> threading.Thread:
        self._stop.clear()
        self._thread = start_worker(self.store.db_path, self.process, self.recipients, self.interval, self._stop, name)
        return self._thread

    def stop(self, join_timeout: float = 5.0) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(join_timeout)


# -- module-level functions: 1:1 the BACH message_worker API --------------

def pending_orders(conn: sqlite3.Connection, recipients: Iterable[str] = DEFAULT_RECIPIENTS) -> list[dict]:
    """Outbox orders to ``recipients`` that have no inbox reply yet (oldest first)."""
    names = [r.lower() for r in recipients]
    marks = ",".join("?" * len(names))
    rows = conn.execute(
        f"""
        SELECT o.id, o.recipient, o.subject, o.body, o.thread_id
        FROM messages o
        WHERE o.direction = 'outbox'
          AND LOWER(o.recipient) IN ({marks})
          AND COALESCE(o.status, '') != 'deleted'
          AND COALESCE(o.body, '') != ''
          AND NOT EXISTS (
              SELECT 1 FROM messages r WHERE r.parent_id = o.id AND r.direction = 'inbox'
          )
        ORDER BY o.id
        """,
        names,
    ).fetchall()
    keys = ("id", "recipient", "subject", "body", "thread_id")
    return [dict(zip(keys, tuple(row))) for row in rows]


def file_reply(conn: sqlite3.Connection, order: dict, answer: str) -> int:
    """Store a successful ``answer``; failed answers remain pending."""
    if _is_failed_answer(answer):
        return 0
    subject = order.get("subject") or order["body"][:60]
    cur = conn.execute(
        """
        INSERT INTO messages (direction, sender, recipient, subject, body, parent_id, thread_id)
        VALUES ('inbox', ?, 'user', ?, ?, ?, ?)
        """,
        (order["recipient"], f"Re: {subject}", answer, order["id"], order.get("thread_id")),
    )
    conn.commit()
    return int(cur.lastrowid or 0)


def run_once(db_path: str, process: ProcessFn, recipients: Iterable[str] = DEFAULT_RECIPIENTS) -> int:
    """Answer every pending order once. Returns how many were answered."""
    conn = sqlite3.connect(db_path, timeout=10)
    try:
        answered = 0
        for order in pending_orders(conn, recipients):
            try:
                answer = process(order["body"], f"msg-{order['id']}")
            except Exception:  # noqa: BLE001 - keep polling, report once per round
                log.warning(
                    "Auftragsnachricht #%s nicht beantwortet (error_class=provider_exception)",
                    order["id"],
                )
                continue
            if _is_failed_answer(answer):
                log.warning(
                    "Auftragsnachricht #%s nicht beantwortet (error_class=provider_failure)",
                    order["id"],
                )
                continue
            file_reply(conn, order, answer)
            answered += 1
        return answered
    finally:
        conn.close()


def start_worker(
    db_path: str,
    process: ProcessFn,
    recipients: Iterable[str] = DEFAULT_RECIPIENTS,
    interval: float = POLL_SECONDS,
    stop: threading.Event | None = None,
    name: str = "assistant-order-worker",
) -> threading.Thread:
    """Poll ``db_path`` every ``interval`` seconds in a daemon thread."""
    stop = stop or threading.Event()

    def _loop() -> None:
        while not stop.is_set():
            try:
                answered = run_once(db_path, process, recipients)
                if answered:
                    log.info("%d Auftragsnachricht(en) beantwortet", answered)
            except Exception:  # noqa: BLE001 - a poll failure must not kill the consumer
                log.warning("Order-Worker-Durchlauf fehlgeschlagen (error_class=worker_cycle_exception)")
            stop.wait(interval)

    thread = threading.Thread(target=_loop, name=name, daemon=True)
    thread.start()
    return thread
