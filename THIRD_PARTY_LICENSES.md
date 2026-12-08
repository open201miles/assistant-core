# Third-Party Licenses & Transparency Notice

> **Project:** `open201miles/assistant-core`<br>
> **Audited:** 2026-10-02 (Pfad B Discoverability, 4-View ASCII Topology, Level 1 SBOM Text Companion & Contract Tests; 2026-09-28 Pfad A; 2026-09-24 Pfad B; 2026-09-18 Pfad A; Initial: 2026-09-09)<br>
> **Repository License:** [MIT License](LICENSE)<br>
> **Attribution:** [NOTICE](NOTICE)<br>
> **Plain-Text Companion:** [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt)<br>
> **Architecture & Privacy:** 100% Local-First, Zero-Egress Core, Unprivileged User-Mode (`RunAsInvoker`)

---

## 1. Runtime Dependencies

`assistant-core` strictly enforces an audited **zero external runtime dependency** policy.
It operates entirely on the Python Standard Library without external third-party package requirements.

| Component | License | Origin | Operational Usage |
|-----------|---------|--------|-------------------|
| Python Standard Library (`sqlite3`, `threading`, `time`, `typing`, `os`, `json`, `dataclasses`, `datetime`, `re`) | Python Software Foundation License (PSFL-2.0) | Python Software Foundation | Core database operations, daemon worker threads, data models, and type safety |
| Python Standard Library Network Modules (`urllib.request`, `smtplib`) | Python Software Foundation License (PSFL-2.0) | Python Software Foundation | Isolated Wave 3 channel senders in `notify.py` invoked strictly upon explicit consumer dispatch |

No third-party packages are installed, required, or imported for production runtime execution.

---

## 2. Zero-Copyleft & Data Sovereignty Guarantee

- **Zero-Copyleft Guarantee**: `assistant-core` is licensed under the permissive MIT License. Neither `assistant-core` nor any of its underlying standard library components impose viral copyleft obligations.
- **Data Sovereignty**: User messages, task payloads, database structures, and agent execution results remain 100% owned by the host application and user.
- **Unprivileged RunAsInvoker Model**: The software operates entirely in unprivileged standard user space without requiring administrator rights, elevation, or system service daemons.

---

## 3. Level 1 SBOM Invariant Cross-Reference Matrix

| Invariant Code | Core Requirement | Implementation Mechanism | License / Dependency Impact | Compliance Status |
|:---|:---|:---|:---|:---:|
| `INV-LOCAL-01` | 100% Local-First & Zero Egress | Core message domain on standard library (`sqlite3`, `threading`) | Zero external runtime network dependencies | **PASS (100% Offline)** |
| `INV-CANON-02` | Single Data Canon | Zero DDL operations; operates strictly on host application's DDL | No table creation, mutation, or migration handles | **PASS (Single Canon)** |
| `INV-PRIV-03` | Unprivileged RunAsInvoker | Standard user token execution without elevation prompts | Zero administrator or root requirements | **PASS (Non-Elevation)** |
| `INV-DROPIN-04` | Drop-In Backward Compatibility | Preserves legacy BACH worker signatures and functions | Zero breaking interface changes | **PASS (Drop-In)** |
| `INV-PARENT-05` | Parent-ID Order-Reply Linking | Relational parent marker coupling in SQLite `messages` | Deterministic transactional task tracking | **PASS (Relational)** |
| `INV-FAILCLOSED-06`| Fail-Closed Error Isolation | Worker exceptions keep orders pending; PII redacted logs | Fail-closed execution without data corruption | **PASS (Fail-Closed)** |
| `INV-THREAD-07`| Deterministic Thread Lifecycle | Stoppable daemon thread with event signaling & `run_once()` | Standard library `threading.Event` | **PASS (Deterministic)**|
| `INV-PLATFORM-08`| Cross-Platform Parity | Verified cross-platform execution on Linux, Windows, macOS | Zero OS-specific native binaries | **PASS (Cross-OS)** |
| `INV-SYNC-09` | Multi-Host Sync & Lock Defense | Defense against sync conflict copies and multi-agent locks | Comprehensive `.gitignore` and lock compliance | **PASS (Lock-Safe)** |
| `INV-SLA-10` | 48h Security SLA & Parity | Binding 48h response / 5d triage commitment & 3-OS CI matrix | Public disclosure channels & rapid patch SLA | **PASS (Contractual)** |

---

## 4. Development & Testing Dependencies

The following tools are used exclusively for offline development, automated contract verification, and code linting:

| Package | Version Range | License | Project URL |
|---------|---------------|---------|-------------|
| `pytest` | `>=8.0` | MIT License | https://github.com/pytest-dev/pytest |
| `ruff` | `>=0.5` | MIT / Apache-2.0 | https://github.com/astral-sh/ruff |

### pytest License (MIT License)

```text
The MIT License (MIT)

Copyright (c) 2004-2024 Holger Krekel and others

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### ruff License (MIT License / Apache 2.0)

```text
Copyright (c) 2023 Astral Software Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
