<p align="center">
  <img src="assets/banner.png" alt="assistant-core banner" width="100%">
</p>

# assistant-core

<p align="center">
  <strong>Neutraler Fachkern für autonome Assistenzsysteme</strong><br>
  <em>Ein-Datenkanon-Nachrichtendomäne, unprivilegierte Order-Worker-Orchestrierung und Zero-Egress SQLite-Integration für BACH und 201miles-operator-console.</em>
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
  <a href="SKILL.md"><img src="https://img.shields.io/badge/SKILL.md-Ready-blue.svg" alt="Agent-Skill"></a>
  <a href="llms.txt"><img src="https://img.shields.io/badge/llms.txt-Ready-blue.svg" alt="LLM Context"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Gepr%C3%BCft-2026--12--08-blue.svg" alt="Geprüft: 2026-12-08"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Last%20Checked-2026--12--08-informational.svg" alt="Last Checked"></a>
  <a href="THIRD_PARTY_LICENSES.txt"><img src="https://img.shields.io/badge/Level%201%20SBOM-Plain%20Text%20auditiert-blue.svg" alt="Level 1 SBOM: Plain Text auditiert"></a>
  <a href="THIRD_PARTY_LICENSES.txt"><img src="https://img.shields.io/badge/Plain--Text%20Licenses-Verf%C3%BCgbar-blue.svg" alt="Plain-Text Licenses"></a>
</p>

---

### 🧭 Schnellnavigation

- [1. Überblick & Warum dieses Modul existiert](#1-ueberblick--warum-dieses-modul-existiert)
- [2. Kernfähigkeiten & Architektur](#2-kernfaehigkeiten--architektur)
- [3. Visuelle Systemarchitektur (Flowchart)](#3-visuelle-systemarchitektur--flowchart)
- [4. Zielgruppen & Auffindbarkeit](#4-zielgruppen--auffindbarkeit)
- [5. Vergleichsmatrix gegenüber Alternativen](#5-vergleichsmatrix-gegenueber-alternativen)
- [6. Governance- & Laufzeit-Invarianten](#6-governance---laufzeit-invarianten)
- [7. Nachrichtendomäne & Zustandsautomat](#7-nachrichtendomaene--zustandsautomat)
- [8. End-to-End Ausführungslebenszyklus](#8-end-to-end-ausfuehrungslebenszyklus)
- [9. Ein-Datenkanon-Garantie & DDL-Vertrag](#9-ein-datenkanon-garantie--ddl-vertrag)
- [10. Order-Worker-Lebenszyklus & Nebenläufigkeit](#10-order-worker-lebenszyklus--nebenlaeufigkeit)
- [11. Benachrichtigungskern & Multi-Kanal-Versand](#11-benachrichtigungskern--multi-kanal-versand)
- [12. Drop-In Abwärtskompatibilität zu BACH](#12-drop-in-abwaertskompatibilitaet-zu-bach)
- [13. Integrationsleitfaden (BACH & unified-gui)](#13-integrationsleitfaden-bach--unified-gui)
- [14. Geschwister-Tools & Ökosystem-Matrix](#14-geschwister-tools--oekosystem-matrix)
- [15. Drittanbieter-Lizenzen & Transparenz](#15-drittanbieter-lizenzen--transparenz)
- [16. Sicherheitsrichtlinie & SLAs](#16-sicherheitsrichtlinie--slas)
- [17. Verifikation & Vertragstestsuite](#17-verifikation--vertragstestsuite)
- [18. Roadmap & Änderungsprotokoll](#18-roadmap--aenderungsprotokoll)

---

<a id="sec-01"></a><a id="1-overview--why-this-exists"></a>
<a id="overview--why-this-exists"></a>
<a id="1-ueberblick--warum-dieses-modul-existiert"></a>
<a id="ueberblick--warum-dieses-modul-existiert"></a>
## 1. Überblick & Warum dieses Modul existiert

Moderne autonome Desktop-Assistenzsysteme erfordern eine strikte Trennung von Verantwortlichkeiten. In früheren Versionen des **BACH**-Ökosystems waren Nachrichtenlogik, Hintergrund-Worker und GUI-Bindungen eng mit dem monolithischen Anwendungscode verwoben. Als [201miles-operator-console](https://github.com/open201miles/201miles-operator-console) eingeführt wurde, um eine systemübergreifende Management-Oberfläche bereitzustellen, führte die doppelte Pflege von SQL-Abfragen, Worker-Schleifen und Auftragsverfolgung zu erheblichem Risiko von Code- und Schema-Drift.

Gemäß Architekturentscheidung **D-20260830-002** wurde `assistant-core` als **reine, neutrale Fachbibliothek** ausgegliedert:

1. **Vermeidung von Redundanz und Drift**: Sowohl BACH als auch `201miles-operator-console` importieren exakt dieselbe Implementierung für das Nachrichtenmanagement.
2. **Local-First & Zero Egress**: Keine HTTP-Endpunkte, keine Telemetrie, keine Analytik, keine Hintergrundverbindungen und null Drittanbieter-Laufzeitabhängigkeiten. Ausgehender Verkehr entsteht ausschließlich dann, wenn der Konsument explizit eine Benachrichtigung an ein von ihm konfiguriertes Ziel sendet.
3. **Ein-Datenkanon-Garantie**: Die Bibliothek legt keine eigenen Tabellen an und verändert kein Datenbankschema; sie arbeitet ausschließlich auf der vorhandenen SQLite-Datenbank der Host-Anwendung.
4. **Zuverlässiger Thread-Worker**: Verteilt Nutzeraufträge („Auftragsnachrichten") an konfigurierbare lokale Ausführungs-Engines (z. B. Ollama, Buddha, benutzerdefinierte Agenten) und garantiert eine transaktionale Verknüpfung von Antworten über relationale Eltern-Kind-Marker.

---

<a id="sec-02"></a><a id="2-key-capabilities--architecture"></a>
<a id="key-capabilities--architecture"></a>
<a id="2-kernfaehigkeiten--architektur"></a>
<a id="kernfaehigkeiten--architektur"></a>
## 2. Kernfähigkeiten & Architektur

`assistant-core` stellt die grundlegenden Bausteine für die Koordination lokaler KI-Desktop-Agenten bereit:

- **Nachrichtendomänen-Kern (`MessageStore`)**: Vollständiges Nachrichtenlebenszyklus-Management für Aufträge (`outbox`), Antworten (`inbox`), Prioritätsfilterung, Gelesen/Ungelesen-Status und relationale Elternverknüpfung.
- **Asynchroner Auftragsverteiler (`OrderWorker`)**: Sauber stoppbarer Hintergrund-Daemon-Thread mit konfigurierbarem Polling-Intervall, robuster Signalsteuerung und deterministischer Einzelschritt-Ausführung über `run_once()`.
- **Welle 3 Benachrichtigungsdienst (`NotificationService`)**: Multi-Kanal-Ereignisversand mit Queue-before-Send-Garantie, ansteckbaren `NotifyStorage`-Adaptern und isolierten Standardbibliothek-Netzwerk-Sendern (Telegram, Webhook, Discord, Slack, SMTP).
- **Kalender und Routinen (`Life`)**: Termine in getrennten Kalendern und wiederkehrende persönliche Routinen, mit Tages-, Wochen-, Monats- und Jahresansicht und Berichten als HTML, PDF, Markdown, Text und ICS. Arbeitet offline in einer eigenen SQLite-Datei, deren Pfad die Anwendung vorgibt.
- **Schwerpunkte der Agenda**. Übergib ein ausdrücklich gewähltes Dokument an `assistant_core.agenda.agenda_overview(document, horizon="all")`. Die Filter `short`, `mid` und `long` gelten für die Liste und für `assistant_core.agenda_report.agenda_report(document, fmt, horizon)`. Der Bericht liefert HTML, Text, Markdown oder PDF als Bytes. Nutze bei `PdfTextUnavailable` HTML für Schriften außerhalb des eingebauten PDF-Zeichensatzes. Die Verarbeitung öffnet keine Pläne und setzt keine Aufgaben in Gang.
- **Lokale Zusammenfassung**. `assistant_core.health_summary.health_summary(path)` erwartet den absoluten Pfad zu einer ruhenden, lokalen Kopie des freigegebenen U4A-Bestands. Die Anwendung wählt Quelle und Gerät. Die Bibliothek sucht keine Datei im Benutzerprofil. Sie liefert nur Zählwerte, Energieangabe und Datum. Ein nicht erfasster Wert bleibt leer. Für eine fehlende Datei meldet sie `empty_configured`, für einen nicht lesbaren Bestand `unavailable`. Wähle ausschließlich einen lokal gespeicherten Ordner ohne Synchronisation. Bekannte Cloud-Pfade, Dateilinks und aktive Nebenjournale verhindern die Abfrage.
- **Routinenaustausch**. Sichere die vorhandene Life-Datenbank und führe vor dem ersten Austausch einmal `Life(pfad).prepare_exchange()` aus. Die Transaktion ergänzt anonyme Kennungen für alte Routinen. Sie ist wiederholbar und liefert die Anzahl ergänzter Kennungen. Neue Datenbanken erhalten diese von Anfang an. `routines_for_exchange()` liest die Routinenbibliothek. Die ICS-Kennung bleibt für dieselbe Routine am selben lokalen Fälligkeitstag auch nach einer Umbenennung erhalten. Der Export einer unvorbereiteten Routine löst `ExchangeNotPrepared` aus. Kommt ein bereits exportierter Eintrag per ICS zurück, zeigt die gemeinsame Ansicht die aktuelle Routine einmal. Filterst du nur nach dem Zielkalender der Kopie, bleibt deren Inhalt sichtbar. Andere Termine mit gleichem Titel bleiben erhalten. Frühere Exporte mit zufälligen Kennungen lassen sich nachträglich nicht zuordnen.
- **Null Schema-Fußabdruck bei Nachrichten**: Die Nachrichtendomäne führt niemals `CREATE TABLE` oder `ALTER TABLE` aus. Nur `Life` legt Tabellen an, in seiner eigenen Datei. Der Nachrichtenteil passt sich strikt an die existierende DDL der Tabelle `messages` an.
- **Unprivilegierte RunAsInvoker-Ausführung**: Voll funktionsfähig mit Standard-Benutzerrechten ohne administrative Freigaben oder UAC-Dialoge.

---

<a id="sec-03"></a><a id="3-visual-architecture--flowchart"></a>
<a id="visual-architecture--flowchart"></a>
<a id="3-visuelle-systemarchitektur--flowchart"></a>
<a id="visuelle-systemarchitektur--flowchart"></a>
## 3. Visuelle Systemarchitektur (Flowchart)

Das folgende Architekturdiagramm veranschaulicht das Zusammenspiel zwischen Konsumentensystemen, Schnittstellen und dem persistenten SQLite-Speicher:

```mermaid
flowchart TD
    subgraph Consumers["1. Host & Konsumentensysteme"]
        BACH["BACH Core<br/>(AI Desktop-Assistent)"]
        GUI["201miles-operator-console<br/>(Zentrales Management-GUI)"]
        External["Externe Clients / CLI<br/>(Lokale Skripte & Tools)"]
    end

    subgraph Seams["2. Nähte & Konfiguration"]
        Env["BACH_DB Umgebungsvariable"]
        Explicit["Explizites db_path Argument"]
        Hook["chat.runtime.process Callback"]
        NotifySeam["NotifyStorage Adapter Interface"]
    end

    subgraph CoreEngine["3. assistant-core API-Kern"]
        Store["MessageStore<br/>(CRUD, Outbox Aufträge, Inbox Antworten)"]
        Worker["OrderWorker<br/>(Thread-Schleife, Polling, Lifecycle)"]
        NotifyCore["NotificationService<br/>(Queue-Before-Send Versand)"]
        Legacy["Legacy Drop-in Funktionen<br/>(pending_orders, file_reply, run_once)"]
    end

    subgraph Storage["4. Konsumenten SQLite-Speicher (Ein Datenkanon)"]
        DB[("Konsumenten SQLite-Datenbank<br/>bach.db / custom.db")]
        Table["messages Tabelle<br/>(Existierende BACH-DDL)"]
        Guard["Read-Only Schema Guard<br/>(Keine Schema-Mutation)"]
    end

    subgraph Egress["5. Kontrollierter optionaler Egress (Welle 3)"]
        Senders["Kanal-Sender<br/>(Telegram, Webhook, Discord, Slack, SMTP)"]
    end

    Consumers --> Seams
    Seams --> CoreEngine
    CoreEngine --> Storage
    Table --- Guard
    NotifyCore -.->|"expliziter Konsumenten-Aufruf"| Senders
```

### ASCII-Architekturtopologie (Vier-Sichten-Projektion)

```text
========================================================================================
                   assistant-core: Vier-Sichten-Architekturtopologie
========================================================================================

[SICHT 1: CONSUMER-RUNTIMES, BENUTZEROBERFLÄCHEN & AGENTEN-CLIENTS]
  +----------------------------------------------------------------------------------+
  | Consumer-Anwendungen & Injizierte Rückrufe                                       |
  | - Desktop-Assistenten-Kern: BACH / mile200 (https://github.com/open201miles/mile200) |
  | - Zentrale Multi-Host-GUI: 201miles-operator-console                                |
  | - Automations-Clients: CLI-Harnesses, lokale Skripte & geplante Routinen         |
  | - Schnittstellen-Konfiguration: BACH_DB Umgebungsvariable ODER expliziter db_path|
  | - Agenten-Ausführungs-Hook: chat.runtime.process(prompt, chat_id, ...) Callback   |
  +----------------------------------------------------------------------------------+
                                           |
                                           | (create_order / list / OrderWorker-Schleife)
                                           v
[SICHT 2: ASSISTANT-CORE NEUTRALE DOMÄNEN-ENGINE & TRANSAKTIONALER WORKER]
  +----------------------------------------------------------------------------------+
  | Neutrale Nachrichtendomänen-Engine (assistant_core)                              |
  | - MessageStore: Domänen-CRUD, Outbox-Aufträge, Inbox-Antworten, Lese-Status      |
  | - OrderWorker: Sauber stoppbarer Daemon-Thread, Ereignissignalisierung, run_once|
  | - Relationale Auftragsverfolgung: Kind-Antwort (parent_id) als Beantwortet-Marker |
  | - Redigierte Diagnose: stabile Fehlerklassen (provider_exception, cycle_error)   |
  | - Welle 3 NotificationService: Queue-Before-Send transaktionale Zustellung       |
  +----------------------------------------------------------------------------------+
                                           |
                                           | (entspricht strikt dem bestehenden messages-DDL)
                                           v
[SICHT 3: RUNTIME-PERSISTENZ, EIN-DATENKANON & AUDIT-INTEGRITÄT]
  +----------------------------------------------------------------------------------+
  | SQLite Ein-Datenkanon-Persistenz (INV-CANON-02)                                  |
  | - Consumer-Datenbank: bach.db / custom.db ohne jegliche DDL-Tabellenerstellung   |
  | - messages-Tabellenschema: (id, direction, sender, recipient, body, status, ...) |
  | - Audit-Pfad: unveränderlicher parent_id Link garantiert null Auftragsverlust    |
  | - Benannte Geheimnisauflösung: resolve_secret_refs hält Anmeldedaten aus State   |
  +----------------------------------------------------------------------------------+
                                           |
                                           | (Air-Gap-Grenze & explizite Benachrichtigung)
                                           v
[SICHT 4: AIR-GAP-SICHERHEITSPERIMETER, ZERO-EGRESS & RUNASINVOKER-SCHUTZGRENZE]
  +----------------------------------------------------------------------------------+
  | Sicherheits-, Governance- & Rechtsperimeter                                      |
  | - 100% Local-First & Zero Egress: keine Hintergrundverbindungen, Telemetrie, PII |
  | - Unprivilegierter Benutzermodus: RunAsInvoker ohne Elevation (INV-PRIV-03)      |
  | - Kontrollierter Egress: urllib.request/smtplib nur bei explizitem Notify-Aufruf |
  | - Gesetzlicher Haftungsausschluss: § 521 BGB Gefälligkeitsrecht & 48h-Sicherheits-SLA|
  +----------------------------------------------------------------------------------+
========================================================================================
```

---

<a id="sec-04"></a><a id="4-target-personas--discoverability"></a>
<a id="target-personas--discoverability"></a>
<a id="4-zielgruppen--auffindbarkeit"></a>
<a id="zielgruppen--auffindbarkeit"></a>
## 4. Zielgruppen & Auffindbarkeit

`assistant-core` richtet sich an vier spezialisierte Zielgruppen, die robuste, lokale KI-Infrastruktur ohne Cloud-Bindung benötigen:

| Persona-Kürzel | Rolle & Technisches Profil | Herausforderungen & Schmerzpunkte | Lösung durch assistant-core |
|----------------|----------------------------|-----------------------------------|-----------------------------|
| **[PERSONA-01]** | **Desktop-Assistenten & KI-Agenten-Architekten** | Framework-Lock-in, ressourcenintensive Daemons, monolithischer Code-Ballast, instabile Statusverwaltung. | Neutraler Fachkern mit klaren Schnittstellen (`MessageStore`, `OrderWorker`), null Laufzeitabhängigkeiten und relationaler Auftragsverfolgung. |
| **[PERSONA-02]** | **Datenschutz- & Compliance-Beauftragte / SecOps** | Unkontrollierte Cloud-Telemetrie, ungefragte Netzwerkverbindungen, administrative Rechteanforderungen, ungeschwärzte Logs. | Strikte 100% Local-First-Garantie, unprivilegierter `RunAsInvoker`-Betrieb, geschwärztes Diagnose-Logging und formaler 48h-Sicherheits-SLA. |
| **[PERSONA-03]** | **Multi-GUI & Steuerzentralen-Entwickler** | Schema-Drift zwischen CLI, Web und PySide-GUIs, Datenbank-Lock-Konflikte, doppelte SQL-Abfragen. | Ein-Datenkanon-Garantie (`INV-CANON-02`), null Schema-Mutationen und gemeinsame SQLite-Nutzung über Umgebungsvariablen oder Pfadangaben. |
| **[PERSONA-04]** | **Benachrichtigungs- & Ereignis-Ingenieure** | Fehlerhafte Webhook-Zustellung, Benachrichtigungsverlust bei Netzausfall, Klartext-Passwörter in Konfigurationsdateien. | Welle 3 `NotificationService` mit transaktionaler Queue-before-Send-Semantik, referenzbasierter Secret-Auflösung und isolierten Sendern. |

### Hochrelevante Suchanfragen (High-Intent SEO)

- *„lokaler Desktop Assistent Nachrichten-Store Python"* -> `MessageStore`
- *„entkoppelter Agent Order Worker SQLite Aufgabenwarteschlange"* -> `OrderWorker`
- *„datenschutzkonforme lokale KI Laufzeitumgebung RunAsInvoker"* -> `assistant-core`
- *„gleiche SQLite Datenbank mehrere Python Oberflächen ohne Drift"* -> Ein-Datenkanon
- *„Python Benachrichtigungsdienst Warteschlange vor Versand fail-closed"* -> `NotificationService`

---

<a id="sec-05"></a><a id="5-comparative-matrix-vs-alternatives"></a>
<a id="comparative-matrix-vs-alternatives"></a>
<a id="5-vergleichsmatrix-gegenueber-alternativen"></a>
<a id="vergleichsmatrix-gegenueber-alternativen"></a>
## 5. Vergleichsmatrix gegenüber Alternativen

Die nachfolgende Matrix vergleicht `assistant-core` mit typischen Architekturmustern entlang der 10 Governance-Invarianten:

| Invarianten-Dimension | `assistant-core` | Monolithische Assistenten-Backends | Cloud-Agenten-Frameworks | Schwere Message-Broker (Celery/RabbitMQ) | Ad-Hoc SQLite / Datei-Skripte |
|-----------------------|------------------|------------------------------------|--------------------------|------------------------------------------|-------------------------------|
| **`INV-LOCAL-01` Zero Egress** | **100% Local-First** (Egress nur bei explizitem Nutzerbefehl) | Häufig vermischt mit Telemetrie & Analytics | Zwingender Cloud-Egress & SaaS-Abhängigkeit | Lokal, benötigt aber Netzwerk-Ports & Daemons | Unkontrollierte Netzwerkaufrufe in Skripten |
| **`INV-CANON-02` Datenkanon** | **Null DDL-Mutationen**; Konsument besitzt Schema | Automatische Schema-Migrationen & Sperren | Proprietäre, undurchsichtige Cloud-Tabellen | Proprietäre binäre Warteschlangen-Zustände | Fragile Schema-Abweichungen & Sperrkonflikte |
| **`INV-PRIV-03` RunAsInvoker** | **Unprivilegierter Standardnutzer** ohne Elevation | Erfordert oft Root- oder Dienstinstallation | Entfällt (Cloud), aber Worker erfordert Dienst | Hintergrunddienste benötigen Admin-Rechte | Ungeprüfte Annahmen über Betriebssystemrechte |
| **`INV-DROPIN-04` Kompatibilität** | **100% Drop-In** für BACH `message_worker.py` | Monolith selbst (eng verzahnt) | Erfordert vollständigen Neuaufbau der App | Vollständiger Umbau der Pipeline erforderlich | Fragmentierte, inkonsistente Signaturen |
| **`INV-PARENT-05` Relation** | **Eltern-Kind-Fremdschlüssel** als Erledigungsmarker | Fehleranfällige veränderliche Statusspalten | Opaque Task-IDs mit Webhook-Rückrufen | Flüchtige Bestätigungen ohne persistente Historie | Einfache Textspalten mit Race-Condition-Risiko |
| **`INV-FAILCLOSED-06` Logging** | **Geschwärzte Diagnoseklassen**; null PII in Logs | Ungefilterte Stacktraces & Payload-Dumps | Logs werden an Cloud-Überwachung gesendet | Broker-Logs enthalten Rohdaten von Nachrichten | Unbehandelte Ausnahmen auf Konsole ausgegeben |
| **`INV-THREAD-07` Threading** | **Daemon-Thread + Signal-Events + `run_once()`** | Unkontrollierte Threads blockieren die GUI | Asynchrone Schleifen mit Timeout-Abbrüchen | Hohe Komplexität bei Worker-Pool-Verwaltung | `sqlite3.OperationalError: database is locked` |
| **`INV-PLATFORM-08` Multi-OS** | **100% Plattformunabhängig** (Win/Linux/macOS) | Plattformspezifische OS-Annahmen | Docker-Container für lokale Ausführung nötig | Kompilierungshürden von C-Modulen unter Windows | Fest verdrahtete Pfadtrennzeichen (`/` vs `\`) |
| **`INV-SYNC-09` Multi-Host** | **Robust** gegen Sync-Konflikte & Dateisperren | Datenbankbeschädigung bei Multi-Device-Sync | Zentralisiert in der Cloud (kein lokaler Sync) | Split-Brain-Zustand ohne Routing im LAN | Stilles Überschreiben lokaler Dateiänderungen |
| **`INV-SLA-10` Governance-SLA** | **48h Antwort- & 5d Triage-SLA** unter open201miles | Undefinierte Antwortzeiten bei Ehrenamtlichen | Teure, intransparente Enterprise-Supportstufen | Allgemeines Issue-Tracking ohne Desktop-SLA | Keinerlei Wartungs- oder Sicherheitszusagen |

---

<a id="sec-06"></a><a id="6-governance--runtime-invariants"></a>
<a id="governance--runtime-invariants"></a>
<a id="6-governance---laufzeit-invarianten"></a>
<a id="governance---laufzeit-invarianten"></a>
## 6. Governance- & Laufzeit-Invarianten

Alle Versionen von `assistant-core` halten ausnahmslos 10 verbindliche Architektur-Invarianten ein:

| Bezeichner | Invarianten-Name | Geltungsbereich & Betriebsgarantie |
|------------|------------------|------------------------------------|
| `INV-LOCAL-01` | **Local-First, kein ungefragter Egress** | Null Telemetrie, null Analytik, null Hintergrundverbindungen. Ausgehender Datenverkehr entsteht ausschließlich bei explizitem Aufruf eines konfigurierten Ziels durch den Konsumenten (Welle 3 Sender in `notify.py`). |
| `INV-CANON-02` | **Ein Datenkanon (Single Data Canon)** | Arbeitet ausschließlich auf der vorhandenen SQLite-Datenbank; erstellt oder mutiert niemals Datenbankschemata. |
| `INV-PRIV-03` | **Nicht-Erhöhung (RunAsInvoker)** | Läuft unprivilegiert im Standard-Benutzermodus ohne Administrator- oder Root-Rechte. |
| `INV-DROPIN-04` | **Drop-In Abwärtskompatibilität** | Erhält exakt die Funktionssignaturen von BACHs historischem Modul `message_worker.py`. |
| `INV-PARENT-05` | **Unveränderliche Parent-ID-Verknüpfung** | Die relationale Verknüpfung (`parent_id`) repräsentiert den kanonischen Erledigungsmarker. |
| `INV-FAILCLOSED-06` | **Fail-Closed Fehlereingrenzung** | Verarbeitungsfehler lassen Aufträge unberührt; Nachrichten gehen niemals verloren oder werden beschädigt. |
| `INV-THREAD-07` | **Deterministischer Thread-Lebenszyklus** | Daemon-Thread mit Ereignissignalen; deterministische Testbarkeit über synchronen `run_once()`-Schritt. |
| `INV-PLATFORM-08` | **Plattformunabhängige OS-Parität** | 100% identisches Verhalten auf Linux, Windows und macOS ohne Binär-Erweiterungen. |
| `INV-SYNC-09` | **Multi-Host & Sync-Robustheit** | Unempfindlich gegenüber Synchronisations-Rennbedingungen; ignoriert Konfliktkopien und Lock-Muster. |
| `INV-SLA-10` | **48h Sicherheits- & 5d Triage-SLA** | Formale Sicherheitszusage gemäß den Richtlinien des `open201miles`-Ökosystems. |

---

<a id="sec-07"></a><a id="7-message-domain--state-machine"></a>
<a id="message-domain--state-machine"></a>
<a id="7-nachrichtendomaene--zustandsautomat"></a>
<a id="nachrichtendomaene--zustandsautomat"></a>
## 7. Nachrichtendomäne & Zustandsautomat

Der Kern aus Welle 1 implementiert die **Nachrichtendomäne**:

- **Auftragserstellung**: Der Nutzer erzeugt eine Nachricht mit `direction = 'outbox'`, `sender = 'user'`, `recipient = '<agent>'` (z. B. `ollama`, `buddha`, `bach`) und `status = 'unread'`.
- **Auftragserkennung**: `pending_orders()` identifiziert alle `outbox`-Einträge, für die noch kein zugehöriger `inbox`-Eintrag mit `parent_id = order.id` existiert.
- **Antwortablage**: Sobald der Hintergrund-Worker ein Ergebnis vom Agenten-Callback erhält, legt er eine `inbox`-Nachricht mit `direction = 'inbox'`, `sender = '<agent>'`, `recipient = 'user'` und `parent_id = order.id` an.
- **Abschlusszustand**: Das Vorhandensein der verknüpften Antwortzeile (`parent_id`) fungiert als unveränderlicher relationaler Erledigungsnachweis. Der ursprüngliche Auftrag wird anschließend auf `status = 'read'` aktualisiert.

---

<a id="sec-08"></a><a id="8-end-to-end-execution-sequence"></a>
<a id="end-to-end-execution-sequence"></a>
<a id="8-end-to-end-ausfuehrungslebenszyklus"></a>
<a id="end-to-end-ausfuehrungslebenszyklus"></a>
## 8. End-to-End Ausführungslebenszyklus

Das folgende Sequenzdiagramm zeigt den 10-stufigen Ablauf von der Auftragserstellung bis zur Antwortablage:

```mermaid
sequenceDiagram
    autonumber
    actor User as "Nutzer / GUI"
    participant App as "Konsumenten-App (BACH / GUI)"
    participant Store as "MessageStore"
    participant DB as "SQLite (messages)"
    participant Worker as "OrderWorker"
    participant Callback as "chat.runtime.process"

    User->>App: Erteilt Auftrag ("Fasse Posteingang zusammen")
    App->>Store: create_order(recipient="ollama", body=...)
    Store->>DB: INSERT INTO messages (direction='outbox', status='unread')
    Note over Worker: Polling-Zyklus oder expliziter run_once()-Aufruf
    Worker->>Store: pending_orders(recipients)
    Store->>DB: SELECT offene outbox-Aufträge ohne verknüpfte Antwort
    DB-->>Store: Auftragsdatensatz zurückgeben
    Store-->>Worker: Auftrags-Dict (id, recipient, body)
    Worker->>Callback: Aufruf von process(text, chat_id="msg-{id}")
    Callback-->>Worker: Antworttext zurückgeben ("Zusammenfassung: ...")
    Worker->>Store: file_reply(order, reply_text)
    Store->>DB: INSERT INTO messages (direction='inbox', parent_id=order.id)
    Worker->>Store: mark_read(order.id)
    Store->>DB: UPDATE messages SET status='read' WHERE id=order.id
    App-->>User: Zeigt erledigten Auftrag und Antwort in Benutzeroberfläche an
```

---

<a id="sec-09"></a><a id="9-single-data-canon--ddl-contract"></a>
<a id="single-data-canon--ddl-contract"></a>
<a id="9-ein-datenkanon-garantie--ddl-vertrag"></a>
<a id="ein-datenkanon-garantie--ddl-vertrag"></a>
## 9. Ein-Datenkanon-Garantie & DDL-Vertrag

`assistant-core` respektiert die Datenhoheit des Hostsystems uneingeschränkt:

- **Keine Schemamutationen**: `assistant-core` führt niemals `CREATE TABLE`, `ALTER TABLE` oder `DROP TABLE` aus.
- **Erwartete Tabellenstruktur**: Das Modul setzt voraus, dass die Host-Anwendung die standardmäßige BACH `messages`-Tabelle bereitstellt:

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

Sollte die Tabelle nicht existieren, bricht die Operation mit einer klaren Fehlermeldung ab, anstatt unbemerkt eigene Tabellen anzulegen.

---

<a id="sec-10"></a><a id="10-order-worker-lifecycle--concurrency"></a>
<a id="order-worker-lifecycle--concurrency"></a>
<a id="10-order-worker-lebenszyklus--nebenlaeufigkeit"></a>
<a id="order-worker-lebenszyklus--nebenlaeufigkeit"></a>
## 10. Order-Worker-Lebenszyklus & Nebenläufigkeit

`OrderWorker` koordiniert die asynchrone Hintergrundabarbeitung offener Aufträge:

1. **Daemon-Thread-Ausführung**: `worker.start()` startet einen nicht-blockierenden Hintergrund-Thread, der das Beenden der Hauptanwendung nicht verhindert.
2. **Sauberes Beenden**: Das Beenden erfolgt kontrolliert über ein internes `threading.Event`, wodurch laufende Einzelschritte vor dem Stopp via `worker.stop()` geordnet abgeschlossen werden.
3. **Synchroner Einzelschritt-Modus**: In Testsuiten oder geplanten Cron-Jobs führt `worker.run_once()` genau einen Abfragezyklus synchron aus und liefert die Anzahl bearbeiteter Aufträge zurück.
4. **Fehlereingrenzung & Log-Schwärzung**: Löst ein übergebener `process`-Callback eine unbehandelte Ausnahme aus, protokolliert `OrderWorker` ausschließlich eine neutrale Diagnoseklasse (`provider_exception` oder `worker_cycle_exception`) und die numerische Auftrags-ID. Fehlermeldungen, Pfade, Stacktraces und Nachrichteninhalte werden niemals in die Standard-Logs geschrieben. Der Auftrag verbleibt zur späteren Wiederholung im Status `unread`.

---

<a id="sec-11"></a><a id="11-notification-core--multi-channel-dispatch"></a>
<a id="notification-core--multi-channel-dispatch"></a>
<a id="11-benachrichtigungskern--multi-kanal-versand"></a>
<a id="benachrichtigungskern--multi-kanal-versand"></a>
## 11. Benachrichtigungskern & Multi-Kanal-Versand

Welle 3 führt den **Benachrichtigungskern** (`NotificationService`) ein, der zuverlässigen Ereignisversand mit striktem Fail-Closed-Schutz verbindet:

```python
from assistant_core import CHANNELS, NotificationService, NotifyStorage, SendResult

# 1. Host-Anwendung implementiert das NotifyStorage-Protokoll auf ihrer Datenbank
class AppNotifyStorage(NotifyStorage):
    def get_channel(self, channel_name: str):
        # Liefert Kanal-Konfigurations-Dictionary zurück
        return {"enabled": True, "target": "https://example.org/webhook"}

    def enqueue(self, channel: str, text: str, priority: int = 0) -> int:
        # Benachrichtigung vor dem Senden persistent einreihen
        return 42

    def mark_sent(self, notification_id: int) -> None:
        # Datensatz als erfolgreich gesendet markieren
        pass

# 2. Service mit Speicheradapter initialisieren
service = NotificationService(storage=AppNotifyStorage())

# 3. Benachrichtigung mit Queue-before-Send-Garantie absenden
result = service.send("webhook", "Datensicherung erfolgreich abgeschlossen.")
assert result.status in {"sent", "queued"}
```

### Unterstützte Kanäle & Secret-Auflösung

- **Standardbibliothek-Sender**: Vordefinierte Hilfsfunktionen in `notify.py` (`send_webhook`, `send_discord_webhook`, `send_slack`, `send_telegram`, `send_email`) basieren ausschließlich auf `urllib.request` und `smtplib`.
- **Queue-before-Send-Vertrag**: Jede ausgehende Benachrichtigung wird vor der Übertragung persistent eingereiht. Eine erfolgreiche Übertragung markiert exakt diese Nachricht; Netzwerkfehler belassen sie sicher in der Warteschlange.
- **Referenzbasierte Secret-Auflösung**: Klartext-Passwörter in Altsystemen werden ignoriert; Zugangsdaten werden über benannte Secret-Referenzen (`resolve_secret_refs`) durch Host-Hooks aufgelöst.

---

<a id="sec-12"></a><a id="12-drop-in-legacy-compatibility"></a>
<a id="drop-in-legacy-compatibility"></a>
<a id="12-drop-in-abwaertskompatibilitaet-zu-bach"></a>
<a id="drop-in-abwaertskompatibilitaet-zu-bach"></a>
## 12. Drop-In Abwärtskompatibilität zu BACH

Für eine nahtlose Migration bestehender Systeme exportiert `assistant-core` Funktionen auf oberster Modulebene, die exakt den Signaturen von BACHs ursprünglichem `message_worker.py` entsprechen:

| Funktionssignatur | Beschreibung |
|-------------------|--------------|
| `pending_orders(conn, recipients=...)` | Liefert offene Aufträge über eine direkte `sqlite3.Connection` |
| `file_reply(conn, order, reply_body)` | Schreibt eine verknüpfte Antwortzeile über eine direkte `sqlite3.Connection` |
| `run_once(db_path, process, recipients=...)` | Führt einen synchronen Abarbeitungsdurchlauf aus |
| `start_worker(db_path, process, recipients=..., interval=30)` | Startet einen verwalteten `OrderWorker`-Hintergrund-Thread |
| `default_db_path()` | Liest den kanonischen Datenbankpfad aus `os.environ["BACH_DB"]` |

---

<a id="sec-13"></a><a id="13-integration-guide-bach--unified-gui"></a>
<a id="integration-guide-bach--unified-gui"></a>
<a id="13-integrationsleitfaden-bach--unified-gui"></a>
<a id="integrationsleitfaden-bach--unified-gui"></a>
## 13. Integrationsleitfaden (BACH & unified-gui)

### Einbindung in BACH

In BACH wird der `MessageStore` mit Verweis auf die zentrale `bach.db` initialisiert:

```python
import os
from assistant_core import MessageStore, start_worker

db_path = os.environ.get("BACH_DB", "data/bach.db")
store = MessageStore(db_path)

# Store an Web-Routen übergeben:
# app.state.message_store = store

# Legacy-kompatiblen Worker-Thread starten:
worker_thread = start_worker(
    db_path=db_path,
    process=chat_runtime.process,
    recipients=("ollama", "buddha", "bach"),
    interval=30
)
```

### Einbindung in 201miles-operator-console

In `201miles-operator-console` können Aufträge direkt eingesehen und versendet werden, ohne SQL-Abfragen zu doppeln:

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
## 14. Geschwister-Tools & Ökosystem-Matrix

`assistant-core` ist ein zentraler Baustein des `open201miles`-Ökosystems:

| Organisation | Repository | Rolle & Systembeziehung |
|--------------|------------|-------------------------|
| `open201miles` | [mile200](https://github.com/open201miles/mile200) | Primäres KI-Assistenzsystem und Ursprung der ausgelagerten Nachrichtendomäne |
| `open201miles` | [201miles-operator-console](https://github.com/open201miles/201miles-operator-console) | Multi-Modell-Steuerzentrale mit direkter Einbindung von `assistant-core` |
| `open201miles` | [201miles-scheduler](https://github.com/open201miles/201miles-scheduler) | Geplanter Aufgaben-Daemon für autonome Agentenläufe |
| `open201miles` | [201miles-chat](https://github.com/open201miles/201miles-chat) | Backend-agnostische Chat-Laufzeitbibliothek für Assistenzsysteme |
| `open201miles` | [agent-ops-stack](https://github.com/open201miles/agent-ops-stack) | Multi-Agenten-Orchestrierung und Zustandssynchronisation |
| `open201miles` | [marblerun](https://github.com/open201miles/marblerun) | Iterative Multi-Agenten-Rundensteuerung und Prüfinstanz |
| `open201miles` | [gardener](https://github.com/open201miles/gardener) | Wissensgraph-, Vektor- und episodischer Speicherlayer |
| `open201miles` | [clip-storyboard-director](https://github.com/open201miles/clip-storyboard-director) | Szenenkontinuität und Storyboard-Orchestrierung |
| `open201miles` | [system-auditor](https://github.com/open201miles/system-auditor) | Host-übergreifende Zustands- und Integritätsvalidierung |
| `open201miles` | [claude-bridge](https://github.com/open201miles/claude-bridge) | Headless Claude Code CLI-Treiber, Mutex und Berechtigungsprofile |
| `dev-bricks` | [app-rotator](https://github.com/dev-bricks/app-rotator) | Tray-Rotator für lokale Desktop-Anwendungen |
| `dev-bricks` | [safe-start-for-codex](https://github.com/dev-bricks/safe-start-for-codex) | Defensiver Start-Orchestrator und Umgebungsprüfer |
| `dev-bricks` | [githubbot](https://github.com/dev-bricks/githubbot) | Ökosystem-Radar, Hygiene- und Discoverability-Bot |
| `file-bricks` | [file-cleaner](https://github.com/file-bricks/file-cleaner) | Lokales Tool zur sicheren Duplikat- und Dateibereinigung |
| `doc-bricks` | [CleanMarkdown](https://github.com/doc-bricks/CleanMarkdown) | Strukturelle Normalisierung und Validierung für Markdown |
| `open201miles` | [open201miles](https://github.com/open201miles) | Open-Source-Ökosystem und Governance-Hub für lokale Assistenzwerkzeuge |

---

<a id="sec-15"></a><a id="15-third-party-licenses--transparency"></a>
<a id="third-party-licenses--transparency"></a>
<a id="15-drittanbieter-lizenzen--transparenz"></a>
<a id="drittanbieter-lizenzen--transparenz"></a>
## 15. Drittanbieter-Lizenzen & Transparenz

`assistant-core` setzt eine geprüfte Null-Drittanbieter-Laufzeitabhängigkeits-Strategie um:

- **Laufzeit ohne externe Abhängigkeiten**: Basiert zu 100% auf der Python-Standardbibliothek (`sqlite3`, `threading`, `urllib`, `smtplib`, `json`, `dataclasses`, `time`, `typing`, `os`) unter der Python Software Foundation License (PSFL-2.0).
- **Zero-Copyleft-Garantie**: Nutzendencode, Nachrichteninhalte, SQLite-Datenbanken und Aufträge verbleiben zu 100% im Eigentum des Anwenders ohne virale Copyleft-Pflichten.
- **Unprivilegierte Ausführung**: Konzipiert für `RunAsInvoker`-Betrieb ohne Erfordernis von Root- oder Administratorrechten.
- **Entwicklungs- und Testwerkzeuge**: Entwicklungsabhängigkeiten beschränken sich auf `pytest` (MIT) und `ruff` (MIT/Apache-2.0).
- Vollständige Lizenztexte und SPDX-Konformitätsangaben sind in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) sowie dem Plain-Text-Begleitdokument [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt) dokumentiert.

---

<a id="sec-16"></a><a id="16-security-policy--slas"></a>
<a id="security-policy--slas"></a>
<a id="16-sicherheitsrichtlinie--slas"></a>
<a id="sicherheitsrichtlinie--slas"></a>
## 16. Sicherheitsrichtlinie & SLAs

- **Kein ungefragter Egress**: Keine Hintergrundtelemetrie, keine Analytik und keine ungefragten Netzwerkverbindungen. Welle-3-Sender verbinden sich nur bei expliziter Anweisung mit nutzerkonfigurierten Zielen.
- **Geschwärzte Worker-Logs**: Standard-Worker-Logs protokollieren ausschließlich neutrale Diagnoseklassen (`provider_exception`, `worker_cycle_exception`) und die numerische Auftrags-ID. Fehlermeldungen, Pfade, Stacktraces und Nachrichteninhalte werden niemals in Standard-Logs ausgegeben.
- **RunAsInvoker-Sicherheit**: Läuft vollständig unprivilegiert ohne Rechteerweiterung.
- **Fail-Closed Verarbeitung**: Fehler während der Verarbeitung belassen die Datenbank in einem konsistenten, intakten Zustand.
- **Formale Sicherheits-SLA**: 48-Stunden-Reaktionszeit und 5-Werktage-Triage-Zusage.
- Detaillierte Richtlinien zur Meldung von Sicherheitslücken finden sich in [SECURITY.md](SECURITY.md).

---

<a id="sec-17"></a><a id="17-verification--contract-test-suite"></a>
<a id="verification--contract-test-suite"></a>
<a id="17-verifikation--vertragstestsuite"></a>
<a id="verifikation--vertragstestsuite"></a>
## 17. Verifikation & Vertragstestsuite

Die Testsuite prüft sowohl das funktionale Nachrichtenverhalten als auch architektonische Invarianten:

```bash
# Gesamte Testsuite ausführen
pytest -ra -v

# Linter ausführen
ruff check src tests

# Bytecode-Kompilierung prüfen
python -m compileall -q src tests

# Mermaid-Diagramm-Syntax validieren
python _tools/lint_mermaid.py .
```

---

<a id="sec-18"></a><a id="18-roadmap--changelog"></a>
<a id="roadmap--changelog"></a>
<a id="18-roadmap--aenderungsprotokoll"></a>
<a id="roadmap--aenderungsprotokoll"></a>
## 18. Roadmap & Änderungsprotokoll

- [x] **Welle 1 (Veröffentlicht - v0.1.x)**: Nachrichtendomänen-Kern (`MessageStore`), OrderWorker-Lebenszyklus (`OrderWorker`) und Drop-In-Kompatibilität zu BACH.
- [ ] **Welle 2**: Chat-Runtime-Kern mit Tool-Schnittstelle, Streaming-Pufferung und ansteckbaren Modell-Treibern.
- [x] **Welle 3 (Veröffentlicht - v0.2.0)**: Benachrichtigungskern (`NotificationService`) mit Queue-before-Send-Semantik, erweiterbaren `NotifyStorage`-Adaptern und neutralen Sendern (Telegram, Webhook, Discord, Slack, SMTP).
- [x] **Pfad B Discoverability (Veröffentlicht - v0.2.1)**: 18-Punkte-Navigationsparität, 4 Zielgruppen mit High-Intent-Suchanfragen, 10-dimensionale Vergleichsmatrix gegenüber 4 Alternativen und Erweiterung der Vertragstestsuite.
- [x] **Pfad A Technische Hygiene & CI-Sicherheitshärtung (Veröffentlicht - v0.2.2)**: PEP 561 Typisierungs-Marker (`py.typed`), `Typing :: Typed` Paketierung, GitHub Actions explizite Read-Only-Berechtigungen (`permissions: contents: read`), Job-Timeout-Begrenzung (`timeout-minutes: 10`) und Erweiterung der Vertragstestsuite.
- [ ] **Welle 4**: Multi-Agenten-Delegations-Hooks und belegbasierte Verifikation.

Siehe [CHANGELOG.md](CHANGELOG.md) für das vollständige Versionsprotokoll.

---

## Lizenz & Danksagung

Lizenziert unter der [MIT-Lizenz](LICENSE).
Copyright (c) 2026 Lukas Geiger. Veröffentlicht unter der Governance von [open201miles](https://github.com/open201miles).
Attribution- und Drittanbieter-Transparenzhinweise sind in [NOTICE](NOTICE) und [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) dokumentiert.

### Gesetzlicher Hinweis & Haftungsbeschränkung (§ 521 BGB Gefälligkeitsrecht)

Die Bereitstellung dieser Software und der zugehörigen Dokumentation erfolgt unentgeltlich. Gemäß dem gesetzlichen Haftungsregime des deutschen Bürgerlichen Gesetzbuches für unentgeltliche Leistungen (**§ 521 BGB** — *Haftung des Schenkers*) ist die Haftung für Sach- und Rechtsmängel auf Vorsatz und grobe Fahrlässigkeit beschränkt. Jede weitergehende gesetzliche Gewährleistung oder deliktische Haftung für einfache Fahrlässigkeit ist im gesetzlich maximal zulässigen Umfang ausgeschlossen.
