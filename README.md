<p align="center">
  <img src="assets/banner.png" alt="assistant-core banner" width="100%">
</p>

# assistant-core

<p align="center">
  <strong>Neutral Domain Core for Autonomous Assistant Systems</strong><br>
  <em>Single data canon message domain, unprivileged order worker orchestration, and zero-egress SQLite integration for BACH and 201miles-operator-console.</em>
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> |
  <a href="README_de.md"><strong>Deutsch</strong></a> |
  <a href="SKILL.md"><strong>SKILL.md</strong></a> |
  <a href="llms.txt"><strong>llms.txt</strong></a>
</p>

<p align="center">
  <a href="https://github.com/open201miles/assistant-core/actions/workflows/ci.yml"><img src="https://github.com/open201miles/assistant-core/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/open201miles/assistant-core/releases"><img src="https://img.shields.io/badge/version-0.2.2-blue.svg" alt="Version 0.2.2"></a>
  <a href="https://github.com/open201miles/assistant-core"><img src="https://img.shields.io/badge/pytest-passing%20%7C%20100%25%20green-brightgreen.svg" alt="Pytest Passing"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg" alt="Python Versions"></a>
  <a href="https://github.com/open201miles/assistant-core"><img src="https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-blue.svg" alt="Platform: Multi-OS"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/Privacy-100%25%20Local--First%20%7C%20Zero--Egress-brightgreen.svg" alt="Privacy: Local-First"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/Security-RunAsInvoker%20%7C%20Non--Elevation-blue.svg" alt="Security: RunAsInvoker"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/Security%20SLA-48h%20response%20%7C%205d%20triage-blue.svg" alt="Security SLA"></a>
  <a href="https://astral.sh/ruff"><img src="https://img.shields.io/badge/Code%20Style-Ruff-000000.svg" alt="Code Style: Ruff"></a>
  <a href="https://github.com/open201miles"><img src="https://img.shields.io/badge/Org-open201miles-orange.svg" alt="Org: open201miles"></a>
  <a href="NOTICE"><img src="https://img.shields.io/badge/Attribution-NOTICE-blue.svg" alt="Attribution: NOTICE"></a>
  <a href="SKILL.md"><img src="https://img.shields.io/badge/SKILL.md-Ready-blue.svg" alt="Agent Skill"></a>
  <a href="llms.txt"><img src="https://img.shields.io/badge/llms.txt-Ready-blue.svg" alt="LLM Context"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Verified-2026--12--08-blue.svg" alt="Verified: 2026-12-08"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Last%20Checked-2026--12--08-informational.svg" alt="Last Checked"></a>
  <a href="THIRD_PARTY_LICENSES.txt"><img src="https://img.shields.io/badge/Level%201%20SBOM-Plain%20Text%20Audited-blue.svg" alt="Level 1 SBOM: Plain Text Audited"></a>
  <a href="THIRD_PARTY_LICENSES.txt"><img src="https://img.shields.io/badge/Plain--Text%20Licenses-Available-blue.svg" alt="Plain-Text Licenses"></a>
</p>

---

### 🧭 Quick Navigation

- [1. Overview & Why This Exists](#1-overview--why-this-exists)
- [2. Key Capabilities & Architecture](#2-key-capabilities--architecture)
- [3. Visual Architecture & Flowchart](#3-visual-architecture--flowchart)
- [4. Target Personas & Discoverability](#4-target-personas--discoverability)
- [5. Comparative Matrix vs. Alternatives](#5-comparative-matrix-vs-alternatives)
- [6. Governance & Runtime Invariants](#6-governance--runtime-invariants)
- [7. Message Domain & State Machine](#7-message-domain--state-machine)
- [8. End-to-End Execution Sequence](#8-end-to-end-execution-sequence)
- [9. Single Data Canon & DDL Contract](#9-single-data-canon--ddl-contract)
- [10. Order Worker Lifecycle & Concurrency](#10-order-worker-lifecycle--concurrency)
- [11. Notification Core & Multi-Channel Dispatch](#11-notification-core--multi-channel-dispatch)
- [12. Drop-In Legacy Compatibility](#12-drop-in-legacy-compatibility)
- [13. Integration Guide (BACH & unified-gui)](#13-integration-guide-bach--unified-gui)
- [14. Sibling Ecosystem Matrix](#14-sibling-ecosystem-matrix)
- [15. Third-Party Licenses & Transparency](#15-third-party-licenses--transparency)
- [16. Security Policy & SLAs](#16-security-policy--slas)
- [17. Verification & Contract Test Suite](#17-verification--contract-test-suite)
- [18. Roadmap & Changelog](#18-roadmap--changelog)

---

<a id="sec-01"></a><a id="1-overview--why-this-exists"></a>
<a id="overview--why-this-exists"></a>
<a id="1-ueberblick--warum-dieses-modul-existiert"></a>
<a id="ueberblick--warum-dieses-modul-existiert"></a>
## 1. Overview & Why This Exists

Modern autonomous desktop assistant environments need clean separation of concerns. In earlier iterations of the **BACH** ecosystem, core message domain logic, background workers, and GUI bindings were tightly coupled within the monolithic application codebase. When [201miles-operator-console](https://github.com/open201miles/201miles-operator-console) was introduced to provide an independent control center across systems, maintaining duplicate SQL queries, worker loops, and order tracking created an acute risk of code and schema drift.

Under architectural decision **D-20260830-002**, `assistant-core` was extracted as a **pure, neutral domain library**:

1. **Eliminate Duplication & Drift**: Both BACH and `201miles-operator-console` import the exact same message management core.
2. **Local-First & Zero Egress**: No HTTP listeners, no telemetry, no analytics, no background connections, and zero third-party runtime dependencies. Outbound traffic occurs only when the consumer explicitly dispatches a notification to a destination it configured.
3. **Single Data Canon Guarantee**: The library creates zero database tables and mutates zero schemas; it operates entirely on the host application's existing SQLite database.
4. **Resilient Threaded Order Worker**: Dispatches user tasks ("Auftragsnachrichten") to pluggable local runtimes (e.g. Ollama, Buddha, custom agent engines) and guarantees transactional reply filing via parent-child relational markers.

---

<a id="sec-02"></a><a id="2-key-capabilities--architecture"></a>
<a id="key-capabilities--architecture"></a>
<a id="2-kernfaehigkeiten--architektur"></a>
<a id="kernfaehigkeiten--architektur"></a>
## 2. Key Capabilities & Architecture

`assistant-core` provides the foundational building blocks required for desktop AI agent coordination:

- **Message Domain Core (`MessageStore`)**: Complete message lifecycle management covering task orders (`outbox`), replies (`inbox`), priority filtering, read/unread status tracking, and relational parent linking.
- **Asynchronous Task Dispatcher (`OrderWorker`)**: Cleanly stoppable background daemon thread with poll interval configuration, graceful cancellation, and deterministic single-pass execution via `run_once()`.
- **Wave 3 Notification Engine (`NotificationService`)**: Multi-channel event dispatching with queue-before-send semantics, pluggable `NotifyStorage` adapters, and isolated standard-library network senders (Telegram, Webhook, Discord, Slack, SMTP).
- **Calendar and Routines (`Life`)**: Appointments in separate calendars and recurring personal routines, with day, week, month and year views and reports as HTML, PDF, Markdown, text and ICS. It works offline in its own SQLite file; the caller chooses the path.
- **Agenda priorities**. Give an explicitly selected document to `assistant_core.agenda.agenda_overview(document, horizon="all")`. Filters `short`, `mid` and `long` also apply to `assistant_core.agenda_report.agenda_report(document, fmt, horizon, language="en")`. The report returns HTML, plain text, Markdown or PDF bytes. Use HTML if `PdfTextUnavailable` reports that the built-in PDF font cannot represent a character. No plans are opened and no work is scheduled.
- **Local summary**. `assistant_core.health_summary.health_summary(path)` requires the absolute path to an approved, stationary local U4A snapshot. The application chooses the source and grants device access. There is no profile discovery. The result contains only counts, a recorded energy level and a date. An unmeasured value remains empty. A missing file yields `empty_configured`. An unreadable snapshot yields `unavailable`. Use a local directory outside sync services. Known cloud paths, links and journal sidecars prevent the read.
- **Routine exchange**. Back up the existing Life database and run `Life(path).prepare_exchange()` once before the first exchange. This explicit transaction adds anonymous identifiers to old routine rows. It is safe to repeat and returns the number of identifiers added. New stores have these identifiers from the start. `routines_for_exchange()` reads the routine library. Each ICS occurrence keeps its UID for the same routine and local due date, even after a rename. Exporting an unprepared occurrence raises `ExchangeNotPrepared`. When an exported occurrence is imported back, the combined view shows the current routine once. Filtering by the destination calendar alone still shows the imported copy. Distinct appointments sharing its title remain visible. Old exports with random UIDs cannot be matched retrospectively.
- **Zero Schema Footprint for messages**: The message domain never executes `CREATE TABLE` or `ALTER TABLE`. Only `Life` sets up tables, in its own file. Messages conform strictly to the consumer's pre-existing `messages` DDL.
- **Unprivileged RunAsInvoker Execution**: Fully operational in standard user privileges without administrative rights or elevation prompts.

---

<a id="sec-03"></a><a id="3-visual-architecture--flowchart"></a>
<a id="visual-architecture--flowchart"></a>
<a id="3-visuelle-systemarchitektur--flowchart"></a>
<a id="visuelle-systemarchitektur--flowchart"></a>
## 3. Visual Architecture & Flowchart

The following architecture diagram illustrates how `assistant-core` bridges consumer host applications with persistent SQLite storage:

```mermaid
flowchart TD
    subgraph Consumers["1. Host & Consumer Systems"]
        BACH["BACH Core<br/>(AI Desktop Assistant)"]
        GUI["201miles-operator-console<br/>(Unified Management GUI)"]
        External["External Client / CLI<br/>(Local Tools & Scripts)"]
    end

    subgraph Seams["2. Seams & Configuration"]
        Env["BACH_DB Environment Variable"]
        Explicit["Explicit db_path Argument"]
        Hook["chat.runtime.process Callback"]
        NotifySeam["NotifyStorage Adapter Interface"]
    end

    subgraph CoreEngine["3. assistant-core Engine"]
        Store["MessageStore<br/>(CRUD, Outbox Orders, Inbox Replies)"]
        Worker["OrderWorker<br/>(Thread Loop, Polling, Lifecycle)"]
        NotifyCore["NotificationService<br/>(Queue-Before-Send Dispatch)"]
        Legacy["Legacy Drop-in Functions<br/>(pending_orders, file_reply, run_once)"]
    end

    subgraph Storage["4. Consumer SQLite Storage (Single Data Canon)"]
        DB[("Consumer SQLite Database<br/>bach.db / custom.db")]
        Table["messages Table<br/>(Existing BACH DDL)"]
        Guard["Read-Only Schema Guard<br/>(Zero DDL Alteration)"]
    end

    subgraph Egress["5. Controlled Optional Outbound (Wave 3)"]
        Senders["Channel Senders<br/>(Telegram, Webhook, Discord, Slack, SMTP)"]
    end

    Consumers --> Seams
    Seams --> CoreEngine
    CoreEngine --> Storage
    Table --- Guard
    NotifyCore -.->|"explicit consumer send"| Senders
```

### ASCII Architectural Topology (Four-View Projection)

```text
========================================================================================
                   assistant-core: Four-View Architectural Topology
========================================================================================

[VIEW 1: CALLER RUNTIMES, USER INTERFACES & AGENT CLIENTS]
  +----------------------------------------------------------------------------------+
  | Consumer Applications & Injected Callbacks                                       |
  | - Desktop Assistant Core: BACH / mile200 (https://github.com/open201miles/mile200) |
  | - Unified Multi-Host GUI: 201miles-operator-console                                |
  | - Automation Clients: CLI harnesses, local batch scripts & scheduled routines   |
  | - Seams & Configuration: BACH_DB environment variable OR explicit db_path       |
  | - Agent Dispatch Hook: chat.runtime.process(prompt, chat_id, ...) callback        |
  +----------------------------------------------------------------------------------+
                                           |
                                           | (create_order / list / OrderWorker loop)
                                           v
[VIEW 2: ASSISTANT-CORE NEUTRAL DOMAIN ENGINE & TRANSACTIONAL WORKER]
  +----------------------------------------------------------------------------------+
  | Neutral Message Domain Core (assistant_core)                                     |
  | - MessageStore: Domain CRUD, outbox orders, inbox replies, read/unread states    |
  | - OrderWorker: Cleanly stoppable daemon thread, event signaling & run_once()     |
  | - Relational Order Tracking: child reply (parent_id) serves as answered marker   |
  | - Redacted Diagnostics: stable error classes (provider_exception, cycle_error)   |
  | - Wave 3 NotificationService: queue-before-send transactional dispatch           |
  +----------------------------------------------------------------------------------+
                                           |
                                           | (conforms strictly to consumer messages DDL)
                                           v
[VIEW 3: RUNTIME PERSISTENCE, SINGLE DATA CANON & AUDIT INTEGRITY]
  +----------------------------------------------------------------------------------+
  | SQLite Single Data Canon Storage (INV-CANON-02)                                  |
  | - Consumer Database: bach.db / custom.db with zero DDL table creation / mutation |
  | - messages Table Schema: (id, direction, sender, recipient, body, status, ...)   |
  | - Audit Trail: immutable parent_id link guarantees zero lost or corrupted orders |
  | - Named Secret Resolution: resolve_secret_refs keeps credentials out of state    |
  +----------------------------------------------------------------------------------+
                                           |
                                           | (air-gap boundary & explicit outbound seam)
                                           v
[VIEW 4: AIR-GAP DEFENSE PERIMETER, ZERO-EGRESS & RUNASINVOKER BOUNDARY]
  +----------------------------------------------------------------------------------+
  | Security, Compliance & Legal Perimeter                                           |
  | - 100% Local-First & Zero Egress: zero background connections, telemetry or PII  |
  | - Unprivileged User Mode: RunAsInvoker non-elevation (INV-PRIV-03)               |
  | - Controlled Outbound Seam: urllib.request/smtplib only on explicit notify dispatch|
  | - Statutory Disclaimer: German § 521 BGB Gefälligkeitsrecht & 48h Security SLA   |
  +----------------------------------------------------------------------------------+
========================================================================================
```

---

<a id="sec-04"></a><a id="4-target-personas--discoverability"></a>
<a id="target-personas--discoverability"></a>
<a id="4-zielgruppen--auffindbarkeit"></a>
<a id="zielgruppen--auffindbarkeit"></a>
## 4. Target Personas & Discoverability

`assistant-core` is engineered for four distinct technical personas who require reliable, offline-first assistant infrastructure:

| Persona Identifier | Role & Technical Profile | Primary Pain Points & Challenges | How assistant-core Resolves It |
|--------------------|--------------------------|----------------------------------|--------------------------------|
| **[PERSONA-01]** | **Desktop Assistant & Agent Architects** | Framework lock-in, heavy background daemons, monolithic code bloat, fragile state tracking. | Neutral domain core with clean `MessageStore` and `OrderWorker` interfaces, zero runtime dependencies, and parent-child order tracking. |
| **[PERSONA-02]** | **Privacy & Compliance Officers / Enterprise SecOps** | Mandatory cloud telemetry, unsolicited outbound egress, administrative privilege risks, unredacted log leaks. | Strict 100% Local-First zero-egress guarantee, unprivileged `RunAsInvoker` mode, redacted diagnostic logging, and formal 48h SLA. |
| **[PERSONA-03]** | **Multi-UI & Control Center Developers** | Schema drift between CLI, web, and desktop GUIs, database lock contention, duplicate SQL queries. | Single data canon contract (`INV-CANON-02`), zero schema mutations, and shared SQLite access via environment variable or explicit path. |
| **[PERSONA-04]** | **Notification & Event Integration Engineers** | Fragile webhook dispatching, loss of alerts on network drops, plain-text credential leaks in configs. | Wave 3 `NotificationService` with transactional queue-before-send semantics, named secret resolution (`resolve_secret_refs`), and isolated channel senders. |

### High-Intent Search Queries

- *"local python assistant message store without cloud dependencies"* -> `MessageStore`
- *"decoupled desktop ai agent order worker sqlite queue"* -> `OrderWorker`
- *"zero telemetry python assistant runtime runasinvoker"* -> `assistant-core`
- *"sqlite single data canon agent multi gui control center"* -> Single Data Canon
- *"python agent notification queue before send fail closed"* -> `NotificationService`

---

<a id="sec-05"></a><a id="5-comparative-matrix-vs-alternatives"></a>
<a id="comparative-matrix-vs-alternatives"></a>
<a id="5-vergleichsmatrix-gegenueber-alternativen"></a>
<a id="vergleichsmatrix-gegenueber-alternativen"></a>
## 5. Comparative Matrix vs. Alternatives

The table below contrasts `assistant-core` against common architectural approaches across the 10 runtime invariants:

| Invariant Dimension | `assistant-core` | Monolithic Assistant Backends | Cloud Agent Frameworks | Heavy Message Brokers (Celery/RabbitMQ) | Ad-Hoc SQLite / File Scripts |
|---------------------|------------------|-------------------------------|------------------------|-----------------------------------------|------------------------------|
| **`INV-LOCAL-01` Zero Egress** | **100% Local-First** (egress strictly on user notification) | Often bundles telemetry & cloud checks | Mandatory cloud egress & SaaS reliance | Local, but opens network ports/daemons | Uncontrolled network imports across scripts |
| **`INV-CANON-02` Single Canon** | **Zero DDL mutations**; consumer owns database schema | Monolithic auto-migrations & schema locks | Vendor-hosted opaque cloud schemas | Proprietary binary message queue state | Fragile schema drift & concurrent DDL conflicts |
| **`INV-PRIV-03` RunAsInvoker** | **Unprivileged standard user** execution | Often requires system service / root rights | N/A (cloud), but worker requires system daemon | Daemon services require admin installation | Unchecked OS privilege assumptions |
| **`INV-DROPIN-04` Compatibility** | **100% Drop-in** for BACH `message_worker.py` | Monolith itself (tightly coupled) | Requires total application rewrite | Requires rewriting complete order pipeline | Fragmented and drifting function signatures |
| **`INV-PARENT-05` Relational Link** | **Parent-child foreign key** as answered marker | Fragile mutable status flag columns | Opaque task IDs with async webhook polling | Ephemeral acknowledgments without relational history | Simple string columns prone to race conditions |
| **`INV-FAILCLOSED-06` Safe Logging** | **Redacted diagnostic classes**; zero PII in logs | Raw stack traces & message body dumps | Logs exported to cloud monitoring dashboards | Log files contain raw message payload dumps | Uncaught tracebacks printed to stdout |
| **`INV-THREAD-07` Threading** | **Daemon thread + event signaling + `run_once()`** | Unmanaged background threads freezing GUI | Async event loops prone to timeout disconnects | High consumer worker pool complexity | `sqlite3.OperationalError: database is locked` |
| **`INV-PLATFORM-08` Multi-OS** | **100% Cross-Platform** (Win/Linux/macOS) pure Python | Hardcoded platform OS assumptions | Docker container mandatory for local execution | Erlang / C build compilation hurdles on Windows | Hardcoded path separators (`/` vs `\`) |
| **`INV-SYNC-09` Multi-Host** | **Resilient** to sync conflicts & file locks | Corrupts database on multi-device sync | Cloud centralized (no local multi-host sync) | Split-brain cluster state without LAN routing | Silent overwriting of file state |
| **`INV-SLA-10` Governance SLA** | **48h response & 5d triage SLA** under open201miles | Undefined volunteer maintainer response | Opaque enterprise paywalled support tiers | Broad community bug tracker without desktop SLA | Zero maintenance or security commitments |

---

<a id="sec-06"></a><a id="6-governance--runtime-invariants"></a>
<a id="governance--runtime-invariants"></a>
<a id="6-governance---laufzeit-invarianten"></a>
<a id="governance---laufzeit-invarianten"></a>
## 6. Governance & Runtime Invariants

All releases of `assistant-core` uphold 10 strict architectural invariants:

| Identifier | Invariant Name | Scope & Operational Guarantee |
|------------|----------------|-------------------------------|
| `INV-LOCAL-01` | **Local-First, no unsolicited egress** | Zero telemetry, zero analytics, no background connections. Outbound traffic occurs only on an explicit consumer call to a configured notification destination (Wave 3 senders in `notify.py`). |
| `INV-CANON-02` | **Single Data Canon** | Operates exclusively on consumer SQLite DB; never creates or mutates schema definitions. |
| `INV-PRIV-03` | **Non-Elevation (RunAsInvoker)** | Runs unprivileged in standard user mode without root/administrator rights. |
| `INV-DROPIN-04` | **Drop-In Backward Compatibility** | Preserves exact function signatures of BACH's legacy `message_worker.py`. |
| `INV-PARENT-05` | **Immutable Parent-ID Link** | Relational link (`parent_id`) represents canonical answered status marker. |
| `INV-FAILCLOSED-06` | **Fail-Closed Error Boundary** | Processing exceptions leave orders intact; messages are never lost, corrupted, or leaked to standard logs. |
| `INV-THREAD-07` | **Deterministic Thread Lifecycle** | Daemon thread with event signaling; deterministic testability via synchronous `run_once()`. |
| `INV-PLATFORM-08` | **Cross-Platform OS Parity** | 100% platform-agnostic across Linux, Windows, and macOS without binary extensions. |
| `INV-SYNC-09` | **Multi-Host & Sync Resilience** | Resilient against sync race conditions; ignores conflict copies and multi-agent lock patterns. |
| `INV-SLA-10` | **48h Security & 5d Triage SLA** | Formal vulnerability commitment under the `open201miles` ecosystem guidelines. |

---

<a id="sec-07"></a><a id="7-message-domain--state-machine"></a>
<a id="message-domain--state-machine"></a>
<a id="7-nachrichtendomaene--zustandsautomat"></a>
<a id="nachrichtendomaene--zustandsautomat"></a>
## 7. Message Domain & State Machine

The core of Wave 1 implements the **Message Domain**:

- **Order Creation**: The user posts a message with `direction = 'outbox'`, `sender = 'user'`, `recipient = '<agent>'` (e.g. `ollama`, `buddha`, `bach`), and `status = 'unread'`.
- **Order Detection**: `pending_orders()` identifies all `outbox` records where no corresponding `inbox` record exists with `parent_id = order.id`.
- **Reply Filing**: When the background worker receives an answer from the agent callback, it files an `inbox` message with `direction = 'inbox'`, `sender = '<agent>'`, `recipient = 'user'`, and crucially `parent_id = order.id`.
- **Completion State**: The presence of the child reply (`parent_id`) acts as the immutable relational answered marker. The original order's status is subsequently marked as `read`.

---

<a id="sec-08"></a><a id="8-end-to-end-execution-sequence"></a>
<a id="end-to-end-execution-sequence"></a>
<a id="8-end-to-end-ausfuehrungslebenszyklus"></a>
<a id="end-to-end-ausfuehrungslebenszyklus"></a>
## 8. End-to-End Execution Sequence

The sequence diagram below details the 10-step lifecycle from order creation to reply filing:

```mermaid
sequenceDiagram
    autonumber
    actor User as "User / GUI"
    participant App as "Consumer App (BACH / GUI)"
    participant Store as "MessageStore"
    participant DB as "SQLite (messages)"
    participant Worker as "OrderWorker"
    participant Callback as "chat.runtime.process"

    User->>App: Submits Order ("Summarize inbox")
    App->>Store: create_order(recipient="ollama", body=...)
    Store->>DB: INSERT INTO messages (direction='outbox', status='unread')
    Note over Worker: Polling cycle or explicit run_once()
    Worker->>Store: pending_orders(recipients)
    Store->>DB: SELECT unread outbox orders without inbox replies
    DB-->>Store: Return order row
    Store-->>Worker: Order dict (id, recipient, body)
    Worker->>Callback: Invokes process(text, chat_id="msg-{id}")
    Callback-->>Worker: Returns reply text ("Summary: ...")
    Worker->>Store: file_reply(order, reply_text)
    Store->>DB: INSERT INTO messages (direction='inbox', parent_id=order.id)
    Worker->>Store: mark_read(order.id)
    Store->>DB: UPDATE messages SET status='read' WHERE id=order.id
    App-->>User: Visualizes completed order & reply in UI
```

---

<a id="sec-09"></a><a id="9-single-data-canon--ddl-contract"></a>
<a id="single-data-canon--ddl-contract"></a>
<a id="9-ein-datenkanon-garantie--ddl-vertrag"></a>
<a id="ein-datenkanon-garantie--ddl-vertrag"></a>
## 9. Single Data Canon & DDL Contract

`assistant-core` strictly respects the host system's ownership of data:

- **No Schema Mutations**: `assistant-core` never issues `CREATE TABLE`, `ALTER TABLE`, or `DROP TABLE`.
- **Pre-Existing Table Expectation**: It expects the consumer's database to supply the standard BACH `messages` table:

```sql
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
    archived_at TIMESTAMP,
    dist_type INTEGER DEFAULT 0
);
```

If the table does not exist, operations fail clearly rather than silently creating unintended structures.

---

<a id="sec-10"></a><a id="10-order-worker-lifecycle--concurrency"></a>
<a id="order-worker-lifecycle--concurrency"></a>
<a id="10-order-worker-lebenszyklus--nebenlaeufigkeit"></a>
<a id="order-worker-lebenszyklus--nebenlaeufigkeit"></a>
## 10. Order Worker Lifecycle & Concurrency

`OrderWorker` coordinates the asynchronous background resolution of pending orders:

1. **Daemon Thread Execution**: `worker.start()` spawns a non-blocking background daemon thread that will not prevent process exit.
2. **Graceful Cancellation**: Controlled shutdown is achieved via an internal `threading.Event`, allowing running tasks to conclude safely before termination via `worker.stop()`.
3. **Synchronous Single-Pass Execution**: In test suites or scheduled cron-style tasks, `worker.run_once()` executes one pass over pending orders synchronously and returns the number of processed orders.
4. **Error Isolation & Log Redaction**: If an injected `process` callback raises an unhandled exception, `OrderWorker` logs a redacted diagnostic class (`provider_exception` or `worker_cycle_exception`) and the opaque numeric order ID. Exception names, messages, tracebacks, database paths, and message bodies are never written to standard logs. The order remains pending for safe retries.

---

<a id="sec-11"></a><a id="11-notification-core--multi-channel-dispatch"></a>
<a id="notification-core--multi-channel-dispatch"></a>
<a id="11-benachrichtigungskern--multi-kanal-versand"></a>
<a id="benachrichtigungskern--multi-kanal-versand"></a>
## 11. Notification Core & Multi-Channel Dispatch

Wave 3 introduces the **Notification Core** (`NotificationService`), providing reliable event dispatching with strict fail-closed safety:

```python
from assistant_core import CHANNELS, NotificationService, NotifyStorage, SendResult

# 1. Consumer implements NotifyStorage protocol on its database
class AppNotifyStorage(NotifyStorage):
    def get_channel(self, channel_name: str):
        # Return channel configuration dictionary
        return {"enabled": True, "target": "https://example.org/webhook"}

    def enqueue(self, channel: str, text: str, priority: int = 0) -> int:
        # Enqueue notification in consumer table before sending
        return 42

    def mark_sent(self, notification_id: int) -> None:
        # Update record status to sent
        pass

# 2. Instantiate service with optional dispatch handler
service = NotificationService(storage=AppNotifyStorage())

# 3. Dispatch notification with queue-before-send guarantee
result = service.send("webhook", "Backup completed successfully.")
assert result.status in {"sent", "queued"}
```

### Supported Channel Senders & Secret Resolution

- **Standard Library Senders**: Dedicated helpers in `notify.py` (`send_webhook`, `send_discord_webhook`, `send_slack`, `send_telegram`, `send_email`) built purely on `urllib.request` and `smtplib`.
- **Queue-Before-Send Contract**: Every outgoing notification is durably enqueued before transmission. Successful dispatch marks the specific message; network failures leave it safely queued for retry.
- **Named Secret References**: Plaintext secrets in legacy configurations are ignored; secrets are resolved via named references (`resolve_secret_refs`) injected by the host application.

---

<a id="sec-12"></a><a id="12-drop-in-legacy-compatibility"></a>
<a id="drop-in-legacy-compatibility"></a>
<a id="12-drop-in-abwaertskompatibilitaet-zu-bach"></a>
<a id="drop-in-abwaertskompatibilitaet-zu-bach"></a>
## 12. Drop-In Legacy Compatibility

To enable immediate migration for existing systems, `assistant-core` exports top-level functional wrappers matching the signatures of BACH's legacy `message_worker.py`:

| Function Signature | Description |
|--------------------|-------------|
| `pending_orders(conn, recipients=...)` | Returns open orders using a direct `sqlite3.Connection` |
| `file_reply(conn, order, reply_body)` | Files a linked reply row using a direct `sqlite3.Connection` |
| `run_once(db_path, process, recipients=...)` | Runs a single synchronous resolution cycle |
| `start_worker(db_path, process, recipients=..., interval=30)` | Spawns a managed background `OrderWorker` |
| `default_db_path()` | Reads the host database path from `os.environ["BACH_DB"]` |

---

<a id="sec-13"></a><a id="13-integration-guide-bach--unified-gui"></a>
<a id="integration-guide-bach--unified-gui"></a>
<a id="13-integrationsleitfaden-bach--unified-gui"></a>
<a id="integrationsleitfaden-bach--unified-gui"></a>
## 13. Integration Guide (BACH & unified-gui)

### Wiring into BACH

In BACH, initialize `MessageStore` pointing to the canonical `bach.db`:

```python
import os
from assistant_core import MessageStore, start_worker

db_path = os.environ.get("BACH_DB", "data/bach.db")
store = MessageStore(db_path)

# Pass store to Flask/FastAPI routes:
# app.state.message_store = store

# Start legacy-compatible worker thread:
worker_thread = start_worker(
    db_path=db_path,
    process=chat_runtime.process,
    recipients=("ollama", "buddha", "bach"),
    interval=30
)
```

### Wiring into 201miles-operator-console

In `201miles-operator-console`, consume orders and monitor statuses directly without duplicating database queries:

```python
from assistant_core import MessageStore

class UnifiedMessageController:
    def __init__(self, db_path: str):
        self.store = MessageStore(db_path)

    def get_inbox(self):
        return self.store.list(direction="inbox", limit=50)

    def get_pending_outbox(self):
        return self.store.pending_orders()

    def send_order(self, agent: str, task: str):
        return self.store.create_order(recipient=agent, body=task)
```

---

<a id="sec-14"></a><a id="14-sibling-ecosystem-matrix"></a>
<a id="sibling-ecosystem-matrix"></a>
<a id="14-geschwister-tools--oekosystem-matrix"></a>
<a id="geschwister-tools--oekosystem-matrix"></a>
## 14. Sibling Ecosystem Matrix

`assistant-core` functions as an integral building block within the `open201miles` ecosystem:

| Organization | Repository | Role & Architectural Relationship |
|--------------|------------|-----------------------------------|
| `open201miles` | [mile200](https://github.com/open201miles/mile200) | Primary AI assistant system and origin of extracted message domain |
| `open201miles` | [201miles-operator-console](https://github.com/open201miles/201miles-operator-console) | Multi-model GUI client integrating `assistant-core` for order handling |
| `open201miles` | [201miles-scheduler](https://github.com/open201miles/201miles-scheduler) | Scheduled task runner and execution daemon for autonomous agent jobs |
| `open201miles` | [201miles-chat](https://github.com/open201miles/201miles-chat) | Backend-agnostic chat runtime library for assistant executors |
| `open201miles` | [agent-ops-stack](https://github.com/open201miles/agent-ops-stack) | Multi-agent orchestration, coordination, and state synchronisation |
| `open201miles` | [marblerun](https://github.com/open201miles/marblerun) | Multi-agent iterative round controller and audit engine |
| `open201miles` | [gardener](https://github.com/open201miles/gardener) | Knowledge graph, vector, and episodic memory persistence layer |
| `open201miles` | [clip-storyboard-director](https://github.com/open201miles/clip-storyboard-director) | Scene continuity and storyboard orchestration engine |
| `open201miles` | [system-auditor](https://github.com/open201miles/system-auditor) | Multi-host state validation and integrity verification |
| `open201miles` | [claude-bridge](https://github.com/open201miles/claude-bridge) | Headless Claude Code CLI driver, mutex, and permission profiles |
| `dev-bricks` | [app-rotator](https://github.com/dev-bricks/app-rotator) | Time-slicing tray rotator for local AI desktop applications |
| `dev-bricks` | [safe-start-for-codex](https://github.com/dev-bricks/safe-start-for-codex) | Defensive launch orchestrator and environment verifier |
| `dev-bricks` | [githubbot](https://github.com/dev-bricks/githubbot) | Ecosystem radar, hygiene, and discoverability bot |
| `file-bricks` | [file-cleaner](https://github.com/file-bricks/file-cleaner) | Safe local duplicate and artifact cleanup utility |
| `doc-bricks` | [CleanMarkdown](https://github.com/doc-bricks/CleanMarkdown) | Structural normalization and validation for markdown files |
| `open201miles` | [open201miles](https://github.com/open201miles) | Open-source ecosystem and governance hub for local-first assistant tooling |

---

<a id="sec-15"></a><a id="15-third-party-licenses--transparency"></a>
<a id="third-party-licenses--transparency"></a>
<a id="15-drittanbieter-lizenzen--transparenz"></a>
<a id="drittanbieter-lizenzen--transparenz"></a>
## 15. Third-Party Licenses & Transparency

`assistant-core` strictly enforces an audited zero external runtime dependency policy:

- **Runtime Zero-Dependencies**: Operates 100% on the Python Standard Library (`sqlite3`, `threading`, `urllib`, `smtplib`, `json`, `dataclasses`, `time`, `typing`, `os`) under the Python Software Foundation License (PSFL-2.0).
- **Zero-Copyleft Guarantee**: User code, message payloads, SQLite databases, and orders remain 100% owned by the user without viral copyleft obligations.
- **Unprivileged Execution**: Built from the ground up for `RunAsInvoker` operation without root or administrator requirements.
- **Development & Linting Tools**: Development dependencies are isolated to `pytest` (MIT) and `ruff` (MIT/Apache-2.0).
- Detailed license texts and SPDX declarations are documented in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) and plain-text companion [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

---

<a id="sec-16"></a><a id="16-security-policy--slas"></a>
<a id="security-policy--slas"></a>
<a id="16-sicherheitsrichtlinie--slas"></a>
<a id="sicherheitsrichtlinie--slas"></a>
## 16. Security Policy & SLAs

- **No Unsolicited Egress**: Zero background telemetry, analytics, or unsolicited network calls. Wave 3 senders connect only to user-configured endpoints on explicit command.
- **Redacted Worker Logs**: Standard worker logs record only stable diagnostic classes (`provider_exception`, `worker_cycle_exception`) and opaque order IDs. Exception names, messages, tracebacks, database paths, and message bodies are never written to standard logs.
- **RunAsInvoker Security**: Operates completely unprivileged without elevation.
- **Fail-Closed Processing**: Runtime failures leave database state consistent and intact.
- **Formal Security SLA**: 48-hour response and 5-business-day triage commitment.
- Detailed vulnerability reporting guidelines are provided in [SECURITY.md](SECURITY.md).

---

<a id="sec-17"></a><a id="17-verification--contract-test-suite"></a>
<a id="verification--contract-test-suite"></a>
<a id="17-verifikation--vertragstestsuite"></a>
<a id="verifikation--vertragstestsuite"></a>
## 17. Verification & Contract Test Suite

The test suite validates both operational message behaviour and architectural invariants:

```bash
# Run full Pytest contract and behavioral suite
pytest -ra -v

# Run Ruff linter
ruff check src tests

# Verify bytecode compilation
python -m compileall -q src tests

# Validate Mermaid diagram syntax
python _tools/lint_mermaid.py .
```

---

<a id="sec-18"></a><a id="18-roadmap--changelog"></a>
<a id="roadmap--changelog"></a>
<a id="18-roadmap--aenderungsprotokoll"></a>
<a id="roadmap--aenderungsprotokoll"></a>
## 18. Roadmap & Changelog

- [x] **Wave 1 (Shipped - v0.1.x)**: Message domain core (`MessageStore`), order worker lifecycle (`OrderWorker`), and drop-in BACH compatibility.
- [ ] **Wave 2**: Chat runtime core with tool interface, stream buffering, and pluggable model drivers.
- [x] **Wave 3 (Shipped - v0.2.0)**: Notification core (`NotificationService`) with queue-before-send semantics, extensible `NotifyStorage` adapters, and neutral channel dispatchers (Telegram, Webhook, Discord, Slack, SMTP).
- [x] **Pfad B Discoverability (Shipped - v0.2.1)**: 18-Point quick navigation parity, 4 target personas with high-intent SEO queries, 10-dimension comparative matrix vs. 4 alternatives, and comprehensive contract test suite expansion.
- [x] **Pfad A Technical Hygiene & CI Security Hardening (Shipped - v0.2.2)**: PEP 561 typing marker (`py.typed`), `Typing :: Typed` packaging, GitHub Actions explicit read-only permissions (`permissions: contents: read`), job execution timeout (`timeout-minutes: 10`), and contract test expansion.
- [ ] **Wave 4**: Multi-agent delegation hooks and receipt-based verification.

See [CHANGELOG.md](CHANGELOG.md) for full version history.

---

## License & Credits

Licensed under the [MIT License](LICENSE).
Copyright (c) 2026 Lukas Geiger. Distributed under the governance of [open201miles](https://github.com/open201miles).
Attribution and third-party transparency notices are documented in [NOTICE](NOTICE) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

### German Statutory Notice & Liability Limitation (§ 521 BGB Gefälligkeitsrecht)

The provision of this software and its associated documentation is gratuitous (unentgeltliche Bereitstellung). In accordance with the statutory liability regime under German Civil Law governing gratuitous services (**§ 521 BGB** — *Haftung des Schenkers*), liability for any defects of quality or title (Sach- und Rechtsmängel) is strictly limited to cases of intentional misconduct (**Vorsatz**) and gross negligence (**grobe Fahrlässigkeit**). Any broader statutory warranty or tortious liability for slight negligence is expressly excluded to the fullest extent permitted by applicable law.
