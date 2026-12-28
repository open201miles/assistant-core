# Security Policy / Sicherheitsrichtlinie

> **Response times:** This is a small open-source project. All response times named in this repository are goals, not commitments.
>
> **Antwortzeiten:** Dies ist ein kleines Open-Source-Projekt. Alle in diesem Repository genannten Antwortzeiten sind Ziele, keine Zusagen.

[English](#english) | [Deutsch](#deutsch)

---

<a name="english"></a>
## English

### Reporting Security Vulnerabilities

The `assistant-core` team takes the security, reliability, and data privacy of local assistant systems seriously. If you discover a potential vulnerability or security flaw, please report it promptly through private channels.

**Please do not report security issues via public GitHub issues or discussions.**

### Preferred Disclosure Channels

1. **GitHub Security Advisory (Preferred)**:
   Submit a private advisory report directly via [GitHub Security Advisories](https://github.com/open201miles/assistant-core/security/advisories/new).

2. **Direct Maintainer Contact**:
   If GitHub Advisories is unavailable, contact:
   - `kontakt@lukas-geiger-ai.de` (Project Maintainer)

### Supported Versions

Only the latest active minor release line receives security patches and vulnerability evaluations:

| Version | Supported          | Security SLA Status |
| ------- | ------------------ | ------------------- |
| 0.2.x   | :white_check_mark: | Actively Supported  |
| 0.1.x   | :white_check_mark: | Actively Supported  |
| < 0.1.0 | :x:                | End of Life (EOL)   |

### Service Level Agreements (SLAs)

- **48-Hour Initial Response SLA**: We acknowledge receipt of any security disclosure within 48 hours.
- **5-Business-Day Triage Goal**: A comprehensive assessment, classification, and reproduction status will be delivered within 5 business days.
- **Remediation & Advisory**: Coordinated security patches will be published alongside a GitHub Advisory and release notes.

### German Statutory Notice & Liability Limitation (§ 521 BGB Gefälligkeitsrecht)

The provision of this software and its associated documentation is gratuitous (unentgeltliche Bereitstellung). In accordance with the statutory liability regime under German Civil Law governing gratuitous services (**§ 521 BGB** — *Haftung des Schenkers*), liability for any defects of quality or title (Sach- und Rechtsmängel) is strictly limited to cases of intentional misconduct (**Vorsatz**) and gross negligence (**grobe Fahrlässigkeit**). Any broader statutory warranty or tortious liability for slight negligence is expressly excluded to the fullest extent permitted by applicable law.

### Security Invariants & Zero-Egress Architecture

`assistant-core` is architected with strict defensive guarantees:

1. **100% Local-First, no unsolicited egress**: The package sends nothing on its own -- zero telemetry, zero remote analytics, no background connections. Message processing occurs strictly on the local database provided by the host application. Since wave 3 (v0.2.0) the module ships notification senders (webhook, Discord, Slack, SMTP in `notify.py`); they reach the network only when the consumer calls them for a destination it configured.
2. **Single Data Canon & Read-Only Schema Invariant**: `assistant-core` operates exclusively on the consumer's provided SQLite database and schema. It never issues `CREATE TABLE` statements, never modifies schema definitions, and creates no auxiliary databases.
3. **Unprivileged Execution (RunAsInvoker)**: The code runs strictly in standard user mode without requiring administrative or elevated privileges.
4. **Isolated Error Boundaries**: Unhandled exceptions during order processing leave pending messages intact, preventing data loss or message state corruption.

---

<a name="deutsch"></a>
## Deutsch

### Meldung von Sicherheitslücken

Das Team von `assistant-core` legt höchsten Wert auf Sicherheit, Stabilität und den kompromisslosen Schutz lokaler Daten in Assistenzsystemen. Sollten Sie eine potenzielle Sicherheitslücke entdecken, bitten wir um eine vertrauliche Meldung über unsere gesicherten Kanäle.

**Bitte melden Sie sicherheitsrelevante Schwachstellen keinesfalls über öffentliche GitHub Issues oder Foren.**

### Bevorzugte Meldewege

1. **GitHub Security Advisory (Bevorzugt)**:
   Reichen Sie eine vertrauliche Meldung direkt über [GitHub Security Advisories](https://github.com/open201miles/assistant-core/security/advisories/new) ein.

2. **Direkter Maintainer-Kontakt**:
   Falls GitHub Advisories nicht verfügbar ist:
   - `kontakt@lukas-geiger-ai.de` (Projekt-Maintainer)

### Unterstützte Versionen

Nur die aktuelle Minor-Releaseserie wird aktiv mit Sicherheitsupdates versorgt:

| Version | Unterstützt        | Sicherheits-SLA-Status |
| ------- | ------------------ | ---------------------- |
| 0.2.x   | :white_check_mark: | Aktiv unterstützt      |
| 0.1.x   | :white_check_mark: | Aktiv unterstützt      |
| < 0.1.0 | :x:                | Nicht unterstützt      |

### Service-Level-Agreements (SLAs)

- **48-Stunden-Reaktions-SLA**: Jede Sicherheitsmeldung wird innerhalb von 48 Stunden bestätigt.
- **5-Werktage-Triage-Zielfrist**: Eine vollständige technische Bewertung, Einstufung und Reproduktionsanalyse erfolgt innerhalb von 5 Werktagen.
- **Transparente Fehlerbehebung**: Sicherheitspatches werden als koordinierter Release gemeinsam mit einem GitHub Advisory bereitgestellt.

### Gesetzlicher Hinweis & Haftungsbeschränkung (§ 521 BGB Gefälligkeitsrecht)

Die Bereitstellung dieser Software und der zugehörigen Dokumentation erfolgt unentgeltlich. Gemäß dem gesetzlichen Haftungsregime des deutschen Bürgerlichen Gesetzbuches für unentgeltliche Leistungen (**§ 521 BGB** — *Haftung des Schenkers*) ist die Haftung für Sach- und Rechtsmängel auf Vorsatz und grobe Fahrlässigkeit beschränkt. Jede weitergehende gesetzliche Gewährleistung oder deliktische Haftung für einfache Fahrlässigkeit ist im gesetzlich maximal zulässigen Umfang ausgeschlossen.

### Sicherheits-Invarianten & Zero-Egress-Datenschutz

`assistant-core` folgt verbindlichen Schutzrichtlinien:

1. **100% Local-First, kein unaufgeforderter ausgehender Verkehr**: Das Modul sendet von sich aus nichts -- keine Telemetrie, keine Analytik, keine Hintergrundverbindungen. Seit Welle 3 (v0.2.0) liefert es Benachrichtigungs-Sender mit (Webhook, Discord, Slack, SMTP in `notify.py`); sie gehen ins Netz nur auf ausdrücklichen Aufruf des Konsumenten an ein von ihm konfiguriertes Ziel.
2. **Ein-Datenkanon-Garantie**: Es nutzt ausschließlich die vom Konsumenten bereitgestellte SQLite-Datenbank (`messages`-Tabelle) und nimmt keine Schema-Änderungen vor.
3. **Unprivilegierter Modus (RunAsInvoker)**: Die Ausführung erfolgt im regulären Benutzerkontext ohne Admin-Rechte.
4. **Fehlertolerante Zustandskontrolle**: Laufzeitfehler in Verarbeitungs-Callbacks führen nicht zu Datenverlust oder fälschlich quittierten Nachrichten.
