# Contributing to assistant-core

[English](#english) | [Deutsch](#deutsch)

---

## English

Thank you for your interest in contributing to `assistant-core`! This document establishes the guidelines, technical invariants, and workflows required for all contributions.

### 1. Architectural Philosophy & Zero-Egress Perimeter

`assistant-core` is a neutral, decoupled domain library for desktop assistant environments (BACH, `201miles-operator-console`). All contributions must adhere to our core architectural principles:

- **100% Local-First & Zero Egress (`INV-LOCAL-01`)**: The core message domain operates strictly on the local machine using the Python Standard Library (`sqlite3`, `threading`). No background network egress, no telemetry, and no unsolicited external connections are permitted. Controlled outbound network traffic is confined strictly to explicit consumer notification dispatch in `notify.py`.
- **Single Data Canon (`INV-CANON-02`)**: `assistant-core` never creates database tables (`CREATE TABLE` is prohibited) and never migrates consumer schemas. It operates purely against the consumer host's pre-existing `messages` DDL.
- **Unprivileged RunAsInvoker Execution (`INV-PRIV-03`)**: All code must execute safely in unprivileged standard user space without administrative rights or elevation prompts.

### 2. The 10 Governance & Runtime Invariants

Every contribution must verify and preserve the full suite of 10 architectural invariants:

1. `INV-LOCAL-01`: **Local-First, no unsolicited egress** — Core domain offline; outbound traffic exclusively upon explicit consumer request.
2. `INV-CANON-02`: **Single Data Canon** — Operates on consumer SQLite DB; zero schema mutations or DDL creations.
3. `INV-PRIV-03`: **Non-Elevation (RunAsInvoker)** — Standard user privileges without elevation prompts.
4. `INV-DROPIN-04`: **Drop-In Backward Compatibility** — Strict adherence to legacy worker signatures and APIs.
5. `INV-PARENT-05`: **Immutable Parent-ID Link** — Relational `parent_id` linking between order and reply represents the canonical answered state marker.
6. `INV-FAILCLOSED-06`: **Fail-Closed Error Boundary** — Processing exceptions leave orders intact; PII, stack traces, and database paths are redacted in diagnostic logs.
7. `INV-THREAD-07`: **Deterministic Thread Lifecycle** — Daemon worker thread with clean event signaling and deterministic synchronous `run_once()` step testing.
8. `INV-PLATFORM-08`: **Cross-Platform OS Parity** — Platform-agnostic execution across Linux, Windows, and macOS with zero binary dependencies.
9. `INV-SYNC-09`: **Multi-Host & Sync Resilience** — Resilient against file synchronizer conflicts, multi-agent locks, and ephemeral cache pollution.
10. `INV-SLA-10`: **48h Security & 5d Triage SLA** — Contractual commitment to security disclosures under `open201miles` guidelines.

### 3. Local Development Workflow (Plan D)

In accordance with our development standards:
- **Canonical Repository (Source of Truth)**: Code is developed, tested, and committed in a clean local Git clone and pushed to GitHub `origin/main`.
- **Zero-Direct Cloud Modification**: Never develop directly within cloud synchronization trees.
- **Version Freeze Discipline**: Do not increment version numbers in `pyproject.toml` unless explicitly instructed; document additions under `## [Unreleased]` in `CHANGELOG.md`.

### 4. Quality Assurance & Verification Gates

Before submitting any changes, all local validation gates must pass with zero warnings or errors:

```bash
# 1. Bytecode compilation verification
python -m compileall -q src tests

# 2. Code formatting and linting
ruff check .

# 3. Automated contract and unit test suite
pytest

# 4. Whitespace and Git integrity check
git diff --check
```

### 5. Statutory Legal Notice & Security SLA

- **Statutory Limitation of Liability (§ 521 BGB)**: Software provided gratuitously is subject to statutory German liability provisions pursuant to § 521 BGB (liability restricted to intent and gross negligence).
- **Security SLA**: Vulnerability reports submitted via [GitHub Security Advisories](https://github.com/open201miles/assistant-core/security/advisories/new) receive an initial acknowledgement within **48 hours** and triage within **5 business days**.

---

## Deutsch

Vielen Dank für Ihr Interesse an einer Mitarbeit bei `assistant-core`! Dieses Dokument definiert die Richtlinien, technischen Invarianten und Entwicklungsabläufe für alle Beiträge.

### 1. Architekturphilosophie & Zero-Egress-Perimeter

`assistant-core` ist eine neutrale, entkoppelte Domänenbibliothek für Desktop-Assistenten-Umgebungen (BACH, `201miles-operator-console`). Alle Beiträge müssen unseren architektonischen Kernprinzipien genügen:

- **100% Local-First & Zero Egress (`INV-LOCAL-01`)**: Die Kern-Nachrichtendomäne operiert ausschließlich lokal unter Verwendung der Python-Standardbibliothek (`sqlite3`, `threading`). Es gibt keinerlei Hintergrund-Netzwerkverbindungen, Telemetrie oder unaufgeforderte externe Zugriffe. Kontrollierter Netzwerkverkehr beschränkt sich ausschließlich auf explizite Benachrichtigungsaufrufe in `notify.py`.
- **Ein-Datenkanon-Garantie (`INV-CANON-02`)**: `assistant-core` erstellt niemals Datenbanktabellen (`CREATE TABLE` ist verboten) und mutiert niemals bestehende Schemata. Die Bibliothek operiert rein auf dem vorbestehenden `messages`-DDL des Host-Systems.
- **Unprivilegierte RunAsInvoker-Ausführung (`INV-PRIV-03`)**: Sämtlicher Code muss sicher im unprivilegierten Standard-Benutzermodus ohne Administratorrechte oder UAC-Prompts ausführbar sein.

### 2. Die 10 Governance- & Laufzeit-Invarianten

Jeder Beitrag muss die 10 architektonischen Invarianten vollständig verifizieren und einhalten:

1. `INV-LOCAL-01`: **Local-First, kein unaufgeforderter Egress** — Kerndomäne offline; ausgehender Datenverkehr nur bei explizitem Aufruf.
2. `INV-CANON-02`: **Ein-Datenkanon** — Operiert auf der bestehenden SQLite-DB; null Schema-Mutationen oder DDL-Erstellungen.
3. `INV-PRIV-03`: **Nicht-Elevation (RunAsInvoker)** — Standard-Benutzerberechtigungen ohne Administrationsrechte.
4. `INV-DROPIN-04`: **Drop-In-Abwärtskompatibilität** — Strikte Beibehaltung aller legacy Funktionssignaturen.
5. `INV-PARENT-05`: **Unveränderlicher Parent-ID-Link** — Die relationale `parent_id`-Verknüpfung zwischen Auftrag und Antwort ist der kanonische Beantwortet-Marker.
6. `INV-FAILCLOSED-06`: **Fail-Closed-Fehlergrenze** — Ausführungsfehler belassen Aufträge im Status ungelesen; PII, Stacktraces und DB-Pfade werden redigiert.
7. `INV-THREAD-07`: **Deterministischer Thread-Lebenszyklus** — Sauber stoppbarer Daemon-Worker mit Ereignissignalisierung und synchronem `run_once()`-Testschritt.
8. `INV-PLATFORM-08`: **Plattformübergreifende OS-Parität** — Identische Funktion unter Linux, Windows und macOS ohne native Binärmodule.
9. `INV-SYNC-09`: **Multi-Host- & Sync-Resilienz** — Resilienz gegen Synchronisations-Konflikte, Multi-Agenten-Locks und temporäre Caches.
10. `INV-SLA-10`: **48h-Sicherheits- & 5-Tage-Triage-SLA** — Verbindliche Zusage für Sicherheitsberichte gemäß `open201miles`-Governance.

### 3. Lokaler Entwicklungs-Workflow (Plan D)

Gemäß unseren Entwicklungsstandards:
- **Kanonisches Repository (Source of Truth)**: Entwicklung, Tests und Commits erfolgen in einem lokalen Git-Klon mit Remote-Push nach GitHub `origin/main`.
- **Keine Direktbearbeitung in Cloud-Speichern**: Niemals direkt innerhalb von Cloud-Synchronisationsverzeichnissen entwickeln.
- **Version-Freeze Disziplin**: Keine eigenmächtigen Versionserhöhungen in `pyproject.toml`; neue Funktionen werden unter `## [Unreleased]` in `CHANGELOG.md` dokumentiert.

### 4. Qualitätssicherung & Prüfgates

Vor jedem Commit müssen alle Prüfschritte fehlerfrei durchlaufen:

```bash
# 1. Bytecode-Kompilierung
python -m compileall -q src tests

# 2. Linter & Code-Formatierung
ruff check .

# 3. Automatisierte Vertragstestsuite
pytest

# 4. Whitespace- und Git-Integritätsprüfung
git diff --check
```

### 5. Gesetzlicher Hinweis & Sicherheits-SLA

- **Haftungsbeschränkung nach § 521 BGB**: Bei unentgeltlicher Bereitstellung der Software gilt das gesetzliche Gefälligkeitsrecht gemäß § 521 BGB (Haftung beschränkt auf Vorsatz und grobe Fahrlässigkeit).
- **Sicherheits-SLA**: Meldungen über [GitHub Security Advisories](https://github.com/open201miles/assistant-core/security/advisories/new) werden innerhalb von **48 Stunden** bestätigt und innerhalb von **5 Werktagen** triagiert.
