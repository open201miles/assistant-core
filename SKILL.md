# SKILL — assistant-core

**Type:** Python Library Module (MIT)
**Ecosystem:** open201miles
**Version:** 0.2.2
**Status:** Active

## What This Module Does

`assistant-core` provides reusable tools for desktop assistants. Each caller chooses the sources and grants device access.

- **Message Domain (`MessageStore`, legacy drop-ins):** manages orders (`outbox`) and linked replies (`inbox` via immutable `parent_id`) against a consumer-supplied SQLite `messages` table (`INV-CANON-02`, zero `CREATE TABLE` or DDL alterations).
- **Order Worker (`OrderWorker`, `run_once`, `start_worker`):** polls unread orders and dispatches them to a consumer callback, logging only redacted diagnostic classes (`provider_exception`, `worker_cycle_exception`) and numeric order IDs.
- **Notification Core (`NotificationService`, `NotifyStorage`, `CHANNELS`):** queue-before-send dispatching via standard-library senders (`send_webhook`, `send_discord_webhook`, `send_slack`, `send_telegram`, `send_email`) and `resolve_secret_refs`.
- **Life**. `assistant_core.Life` manages a separate calendar and routines database. Its explicit exchange upgrade can update an existing schema. Back up the store before calling it.
- **Read-only views**. Use `assistant_core.agenda.agenda_overview` or `assistant_core.agenda_report.agenda_report` on an approved document. Use `assistant_core.health_summary.health_summary` on an explicitly selected, stationary local snapshot only. Never select a personal source automatically.

## Prerequisites & Installation

- Python 3.10+ (0 external runtime dependencies; Python Standard Library only).

```bash
pip install -e .
```

## Python API Entry Points

```python
from assistant_core import (
    MessageStore,
    NotificationService,
    OrderWorker,
    default_db_path,
    pending_orders,
    file_reply,
    run_once,
    start_worker,
)

store = MessageStore("/path/to/consumer.db")  # or default_db_path() via BACH_DB
order_id = store.create_order("ollama", "Summarize open tasks", subject="Digest")

def process_order(text: str, chat_id: str) -> str:
    return "Done."

worker = OrderWorker(store, process_order, recipients=("ollama", "bach"), interval=30)
processed = worker.run_once()
```

## Safety & Trust Boundaries

- Zero unsolicited network egress (`INV-LOCAL-01`): outbound requests happen only inside `notify.py` when explicitly invoked by the consumer.
- Single data canon (`INV-CANON-02`): expects an existing `messages` table and never creates or alters tables.
- Runs unprivileged in user space (`RunAsInvoker`).
- Plaintext legacy secret fields are ignored; secrets must be supplied via named secret references.
- For confidential vulnerability reports, see [SECURITY.md](SECURITY.md).

## Verification

```bash
python -m compileall -q src tests
ruff check src tests
pytest -ra -v
```

## Documentation Links

- [README.md](README.md) (English) · [README_de.md](README_de.md) (Deutsch)
- [llms.txt](llms.txt) (canonical LLM summary) · [llm.txt](llm.txt) (compatibility pointer)
- [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
