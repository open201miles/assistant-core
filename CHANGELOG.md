# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- Add `Life.report_with_warnings()` to return the file and any display warnings in one rendering.
  Existing `Life.report()` callers still receive bytes.
- Calendar core 0.3.4: `render_report` and the calendar command name characters the built-in PDF font cannot show
  (in `warnings`) and point to the HTML report. Western European characters and decomposed umlauts appear correctly.

- Preserve appointment status in calendar files and reports with the public calendar core 0.3.3.
- Preview status changes without writing and keep linked appointments in sync when importing updates from older calendars.
  Update the source and its mirrors together when completing or reopening an appointment.

- Project a selected agenda into a filtered list and matching text, Markdown, HTML and PDF reports.
- Read U4A counts, energy and date from an explicitly selected local snapshot without returning private fields.

- ICS reports keep the same UID for each routine and due date. Use the explicit, transactional
  `Life.prepare_exchange()` upgrade once for old routine stores. Exports leave the source alone.
- Normalize report formats before assigning UIDs. Keep a due routine once when its calendar
  entry has been imported back, even after a rename. Imported copies remain in the source.

### Calendar and personal routines (2026-12-24)
- `Life` keeps appointments and personal routines in one SQLite file that the caller chooses. It has day, week, month and
  year views, separate calendars, copies between them and reports as HTML, PDF, Markdown, text and ICS.
- The calendar core comes unchanged from the public skill `assist/kalender`. No new dependency and no network access.

### Discoverability, 4-View ASCII Topology, Level 1 SBOM Text Companion & PEP 621 URLs (Pfad B Audit - 2026-10-02)
- **ASCII Four-View Architectural Topology**:
  - Embedded standard 4-view ASCII topology into Section 3 of both `README.md` and `README_de.md` (`[VIEW 1: CALLER RUNTIMES, USER INTERFACES & AGENT CLIENTS]`, `[VIEW 2: ASSISTANT-CORE NEUTRAL DOMAIN ENGINE & TRANSACTIONAL WORKER]`, `[VIEW 3: RUNTIME PERSISTENCE, SINGLE DATA CANON & AUDIT INTEGRITY]`, `[VIEW 4: AIR-GAP DEFENSE PERIMETER, ZERO-EGRESS & RUNASINVOKER BOUNDARY]`; German counterparts `[SICHT 1]` through `[SICHT 4]`).
  - Cross-references all 10 governance invariants (`INV-LOCAL-01` through `INV-SLA-10`), air-gap defense, unprivileged RunAsInvoker mode, and single data canon storage.
- **Bilingual Contributing Guidelines (`CONTRIBUTING.md`)**:
  - Created root `CONTRIBUTING.md` with complete English and German guidelines specifying Plan D local Git development workflow, zero-direct cloud mutation policy, 10 governance invariants, unprivileged `RunAsInvoker` mode, statutory German disclaimer (§ 521 BGB Gefälligkeitsrecht), and 48h Security Response SLA.
- **Level 1 SBOM Plain-Text Companion & Full-Text Licenses**:
  - Updated `THIRD_PARTY_LICENSES.txt` with audit date `2026-10-02`, 10-invariant compliance status, full-text appendices for MIT and PSF-2.0 licenses, statutory German limitation of liability (§ 521 BGB), and 48h Security Response SLA.
  - Re-audited `THIRD_PARTY_LICENSES.md` with audit currency `2026-10-02`.
- **PEP 621 Standardisierung in `pyproject.toml`**:
  - Registered canonical URLs for `"Contributing"`, `"Level 1 SBOM"`, `"Third-Party Licenses (Text)"`, and anchored `Homepage` to `#readme`.
- **Documentation, Badges & AI Context**:
  - Synchronized Shields.io badges in `README.md` and `README_de.md` with audit timestamp `2026-10-02`, verified badges, and Level 1 SBOM plain-text audited markers.
  - Synchronized `llms.txt` with audit timestamp `2026-10-02` and expanded test counts.
- **Automated Contract Test Suite Expansion**:
  - Expanded `tests/test_metadata.py` with contract tests verifying ASCII 4-view topology parity, `CONTRIBUTING.md` bilingual structure and invariants, PEP 621 Level 1 SBOM URLs, `THIRD_PARTY_LICENSES.txt` full-text appendices and currency, and changelog currency.
  - Verified 100% test pass rate across unit and contract test suites; version remains `0.2.2`.

### Repository Hygiene, CI Lifecycle Workflows, Multi-Host Defense & Plain-Text Licenses (Pfad A Audit - 2026-09-28)
- **CI/CD Lifecycle Workflows & Standard Labels**:
  - Added `.github/workflows/auto-assign.yml` (`actions/github-script@v7`, `timeout-minutes: 5`, Concurrency `cancel-in-progress: true`, least-privilege `issues: write`, `pull-requests: write`).
  - Added `.github/workflows/label-sync.yml` (`EndBug/label-sync@v2`, `timeout-minutes: 5`, Concurrency `cancel-in-progress: true`, least-privilege `issues: write`).
  - Added `.github/labels.yml` with 11 standard governance labels adhering to `GOVERNANCE.md §4.2`.
- **Cloud-Sync-, Lock- und Cache-Schutz in `.gitignore`**:
  - Expanded `.gitignore` with canonical lock patterns (`LOCK.user.*`, `LOCK.until.*`, `LOCK.condition.*`, `.automation-lock`), test/coverage caches (`.pytest_temp/`, `.pytest_tmp*/`, `.tox/`), and OS files (`Desktop.ini`).
- **PEP 621 Standardisierung & Plain-Text Licenses**:
  - Added `THIRD_PARTY_LICENSES.txt` Level 1 SBOM Plain-Text Companion in repository root documenting runtime dependencies and all 10 governance invariants (`INV-LOCAL-01` through `INV-SLA-10`).
  - Updated `pyproject.toml` `license-files` to include `"THIRD_PARTY_LICENSES.txt"`.
  - Added `"Plain-Text Licenses"` URL to `[project.urls]` in `pyproject.toml`.
  - Standardized `[tool.pytest.ini_options]` with `addopts = "-ra -v --basetemp=.pytest_temp"`, `norecursedirs`, and `minversion = "7.0"`.
- **Documentation, Badges & AI Context**:
  - Synchronized `README.md`, `README_de.md`, and `llms.txt` with audit date `2026-09-28` and updated test baselines.
  - Linked Plain-Text Licenses companion across documentation.
- **Contract Test Suite Expansion**:
  - Added contract tests in `tests/test_metadata.py` verifying CI lifecycle workflows, labels manifest, `.pytest_temp` configuration, `THIRD_PARTY_LICENSES.txt` Level 1 SBOM text companion, and CHANGELOG Pfad A entry.
  - Total test suite verified 100% green. Version remains `0.2.2`.

### Marketing, Discoverability, Visual Architecture & Legal Hardening (Pfad B Audit - 2026-09-24)
- **Canonical Root `NOTICE` File & Attribution**: Created root `NOTICE` with explicit copyright, ecosystem attribution to `open201miles`, and pointer to `THIRD_PARTY_LICENSES.md`. Added `NOTICE` to `license-files` in `pyproject.toml` (PEP 621 / PEP 639) and project URLs.
- **Level 1 SBOM Invariant Cross-Reference Matrix**: Audited `THIRD_PARTY_LICENSES.md` with a formal 10-dimension Level 1 SBOM matrix cross-referencing runtime invariants (`INV-LOCAL-01` through `INV-SLA-10`) against zero external runtime dependencies.
- **Dual Reciprocal Anchors (`sec-01` through `sec-18`)**: Prepend standardized `<a id="sec-01"></a>` through `<a id="sec-18"></a>` anchor aliases across both English (`README.md`) and German (`README_de.md`) documentation for robust cross-linking and machine parsing.
- **20/20 GitHub Topics Saturation & Canonical Homepage**: Saturated repository topics to the maximum limit of 20 keywords aligning with `pyproject.toml` keywords, and set the repository homepage to the canonical readme anchor.
- **German Statutory Notice (§ 521 BGB Gefälligkeitsrecht)**: Embedded German statutory liability limitation notice for gratuitous software provision under § 521 BGB into `SECURITY.md`, `README.md`, and `README_de.md`.
- **48h Security Response SLA & Verification**: Re-verified the formal 48-hour response and 5-business-day triage commitment across documentation.
- **Machine-Readable LLM Context (`llms.txt`)**: Updated `llms.txt` with audit date `2026-09-24`, pointer to root `NOTICE`, and Level 1 SBOM cross-reference.
- **Contract Test Suite Expansion**: Added metadata tests in `tests/test_metadata.py` verifying root `NOTICE`, `sec-01`..`sec-18` dual anchors, 20 saturated keywords, § 521 BGB notice, and Level 1 SBOM matrix. Version remains `0.2.2`.

---

## [0.2.2] - 2026-09-18

### Technical Hygiene, PEP 561 Typing & CI Security Hardening (Pfad A)
- **PEP 561 Inline Typing & Packaging**: Added `src/assistant_core/py.typed` marker file, registered package data `assistant_core = ["py.typed"]` in `pyproject.toml`, added `keywords = [..., "typing", "pep561"]`, and added `"Typing :: Typed"` trove classifier to provide full static analysis and autocomplete support for downstream consumers (mypy, pyright, IDE language servers).
- **CI Security & Timeout Hardening**: Hardened GitHub Actions CI workflow (`.github/workflows/ci.yml`) with top-level `permissions: contents: read` (defending against unprivileged workflow token privilege escalation) and job execution boundary `timeout-minutes: 10`.
- **Version & Metadata Parity**: Synchronized version to `0.2.2` across `pyproject.toml`, `src/assistant_core/__init__.py`, `llms.txt`, `README.md`, and `README_de.md`. Updated check dates to `2026-09-18`.
- **Automated Contract Test Suite Expansion**: Expanded `tests/test_metadata.py` with tests for PEP 561 typing compliance (`test_pep561_typing_marker_and_packaging`) and CI workflow security permissions/timeouts (`test_ci_security_permissions_and_timeout`).

---

## [0.2.1] - 2026-09-16

### Marketing, Discoverability, Visual Architecture & 18-Point Navigation (Pfad B)
- **Worker Diagnostics & Privacy Hardening**: Worker warnings emit only stable diagnostic classes (`provider_exception`, `worker_cycle_exception`) and opaque order IDs; exception names, messages, tracebacks, message bodies, provider responses, and database paths stay out of standard logs.
- **18-Point Navigation Parity**: Upgraded both `README.md` and `README_de.md` to standardized 18-point quick navigation with 100% bidirectional anchor parity and dual HTML anchor tags (`<a id="1-..."></a><a id="..."></a>`).
- **Target Personas & Discoverability ([PERSONA-01] to [PERSONA-04])**: Added 4 target developer/operator personas (Desktop Assistant & Agent Architects, Privacy & Compliance Officers / Enterprise SecOps, Multi-UI & Control Center Developers, Notification & Event Integration Engineers) complete with bilingual High-Intent SEO search queries and solution matrices.
- **10-Dimension Comparative Matrix vs. 4 Alternatives**: Mapped technical capabilities vs. Monolithic Assistant Backends, Cloud Agent Frameworks, Heavy Message Brokers, and Ad-Hoc SQLite/File Scripts across all 10 Governance & Runtime Invariants (`INV-LOCAL-01` to `INV-SLA-10`).
- **Wave 3 Notification Core Showcase**: Expanded documentation for `NotificationService`, `NotifyStorage`, queue-before-send transactional dispatch, and standard library channel senders (Telegram, Webhook, Discord, Slack, SMTP).
- **Third-Party License Transparency & RunAsInvoker**: Updated `THIRD_PARTY_LICENSES.md` with complete SPDX audit, Zero-Copyleft guarantee for user data, and unprivileged execution assurance.
- **PEP 621 Metadata Expansion**: Added `"LLM Ready"` URL to `pyproject.toml` pointing to canonical `llms.txt`.
- **Badges & LLM Context**: Synchronized badges in `README.md` and `README_de.md` to Version 0.2.1, 55+ Pytest suites passed, RunAsInvoker, and Last Checked 2026-09-16. Synchronized `llms.txt` to v0.2.1 and current test counts.
- **Automated Contract Tests**: Expanded `tests/test_metadata.py` with comprehensive verification of 18-point navigation parity, target personas, comparative matrix, and Mermaid diagram syntax integrity.

---

## [0.2.0] - 2026-09-12

Wave 3 of the BACH-GUI module cut (built 2026-09-09, released 2026-09-12).

- Add `NotificationService` with queue-before-send semantics and an injected
  `NotifyStorage`; the module creates no tables and owns no notification data.
- Add structured channel/history records and exact per-message sent marking.
- Extract reusable Telegram, webhook, Discord, Slack and SMTP senders from BACH.
- Keep Telegram connector construction and secret resolution as consumer-injected hooks.
- Ignore legacy plaintext secret fields and resolve only named secret references.
- Export `CHANNELS` and `NotificationService` from the package root; BACH's
  `hub/notify.py` imports both and was merged before this provider existed.

---

## [0.1.2] - 2026-09-10

### Technical Hygiene & CI Hardening (Pfad A)
- **Multi-Host Sync & Lock Defense**: Hardened `.gitignore` against cloud-sync conflict patterns (`*-conflict-*`, `*.sync-conflict-*`, `* (kopie)*`, `* (copy)*`), multi-agent lock patterns (`LOCK`, `LOCK.*`, `*.lock`, `LOCK*.txt`, `LOCK.permissions.json`, `uv.lock`), coverage caches (`.coverage.*`), and packaging artifacts (`wheelhouse/`, `.wheel-smoke/`).
- **CI & Test Standardization**: Standardized test execution flags (`pytest -ra -v`) across `pyproject.toml` and GitHub Actions CI workflow (`.github/workflows/ci.yml`).
- **Metadata & LLM Context Synchronization**: Synchronized package version to `0.1.2` across `pyproject.toml` and `src/assistant_core/__init__.py`. Updated `llms.txt`, `README.md`, and `README_de.md` with `2026-09-10` timestamp and `v0.1.2` release status.
- **Automated Contract Test Suite Expansion**: Expanded `tests/test_metadata.py` with 4 new contract tests (`test_gitignore_hygiene_patterns`, `test_pytest_configuration_and_flags`, `test_ci_workflow_pytest_flags`, `test_changelog_recent_pfad_a_entry`) covering gitignore hygiene, pytest configuration, CI workflow flags, and changelog verification.

---

## [0.1.1] - 2026-09-09

### Marketing, Design & Architectural Governance (Pfad B)
- **Bilingual Documentation Architecture**: Complete dual English (`README.md`) and German (`README_de.md`) documentation with 14-point quick navigation and exact bidirectional anchor parity.
- **Dual Mermaid Diagrams**:
  - `flowchart TD`: Decoupled multi-tier system architecture illustrating Consumer Applications (BACH, 201miles-operator-console), API Seams, SQLite Storage Layer, and OrderWorker execution core.
  - `sequenceDiagram`: End-to-end 10-step message execution and reply filing lifecycle with autonumbering.
- **Governance & Runtime Invariants**: Formalized 10 strict architectural guarantees (`INV-LOCAL-01` to `INV-SLA-10`) covering local-first privacy, single data canon, fail-closed error handling, and thread safety.
- **Sibling Ecosystem Matrix**: Mapped partner repositories across `open201miles`, `dev-bricks`, `file-bricks`, and `doc-bricks`.
- **Shields.io Badges**: Integrated standard shields for CI status, Version 0.1.1, Pytest passing, Python 3.10-3.13, Platforms Linux/Windows/macOS, MIT license, 100% Local-First / Zero-Egress, Non-Elevation / RunAsInvoker, 48h Security SLA, Ruff code style, open201miles org, llms.txt, and last-checked date.
- **Security Policy (`SECURITY.md`)**: Shipped bilingual security policy with 48h initial response SLA, 5-business-day triage commitment, private GitHub security advisory links, and ecosystem contacts.
- **GitHub Actions CI (`.github/workflows/ci.yml`)**: Multi-OS matrix workflow across Ubuntu, Windows, and macOS with Python 3.10-3.13, concurrency (`cancel-in-progress: true`), bytecode compilation gate (`compileall`), and ruff linting.
- **PEP 621 Standard URLs**: Updated `pyproject.toml` with project URLs (Homepage, Repository, Parent Organization, Security, Changelog, Third-Party Licenses) and pytest configuration (`-ra -v`).
- **Sync & Lock Hardening (`.gitignore`)**: Added patterns for multi-host sync conflict copies (`*-conflict-*`, `*.sync-conflict-*`), multi-agent lock patterns (`LOCK`, `LOCK.*`), and caching artifacts.
- **Dependency Inventory (`THIRD_PARTY_LICENSES.md`)**: Documented strict zero external runtime dependency policy and license details for development tools.
- **Machine-Readable LLM Context (`llms.txt`)**: Published comprehensive machine-readable context file.
- **Automated Contract Test Suite (`tests/test_metadata.py`)**: Added test suite validating quick navigation anchors, Mermaid diagrams, invariant tables, security SLAs, gitignore hygiene, and cross-file version synchronization.

---

## [0.1.0] - 2026-09-03

Wave 1 of the BACH-GUI module cut (decision D-20260830-002, spec `MODULSCHNITT-BACH-GUI-FACHFUNKTIONEN_2026-09-01.md`).

- `MessageStore(db_path)`: `create_order`, `list`, `get`, `mark_read`, `mark_all_read`, `archive`, `delete` (soft), `unread_count`, `partners`, `pending_orders`, `file_reply` -- the exact SQL BACH's `/api/messages` endpoints and `message_worker.py` used, behind one API.
- `OrderWorker(store, process, recipients, interval)`: `run_once`, `start`, `stop`.
- Module-level `pending_orders`, `file_reply`, `run_once`, `start_worker` keep the signature of BACH's former `message_worker.py` for a drop-in import switch.
- `default_db_path()` reads the consumer's `BACH_DB` environment seam and nothing else.
- Nine behavioural tests against the exact BACH `messages` DDL, including the "module creates no tables" guard.
