# SPDX-License-Identifier: MIT
"""Contract tests for repository hygiene, PEP 621 metadata, CI guardrails, and Pfad B invariants."""

from __future__ import annotations

import ast
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 is part of the supported CI matrix.
    import tomli as tomllib

import assistant_core

ROOT = Path(__file__).resolve().parents[1]


def test_pyproject_pep621_metadata_and_urls() -> None:
    """Verify PEP 621 compliance, version, and required project URLs in pyproject.toml."""
    pyproject_path = ROOT / "pyproject.toml"
    assert pyproject_path.is_file()

    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project = data.get("project", {})

    assert project.get("name") == "assistant-core"
    assert project.get("version") == "0.2.2"

    urls = project.get("urls", {})
    required_urls = [
        "Homepage",
        "Repository",
        "Parent Organization",
        "Security",
        "Changelog",
        "Skill",
        "Third-Party Licenses",
        "LLM Ready",
    ]
    for key in required_urls:
        assert key in urls, f"Missing project URL: {key}"
        assert urls[key].startswith("https://"), f"Invalid URL for {key}: {urls[key]}"

    classifiers = project.get("classifiers", [])
    assert "Operating System :: OS Independent" in classifiers
    assert "Operating System :: Microsoft :: Windows" in classifiers
    assert "Operating System :: POSIX :: Linux" in classifiers
    assert "Operating System :: MacOS" in classifiers
    assert "Programming Language :: Python :: 3.10" in classifiers
    assert "Programming Language :: Python :: 3.11" in classifiers
    assert "Programming Language :: Python :: 3.12" in classifiers
    assert "Programming Language :: Python :: 3.13" in classifiers
    assert project.get("license") == "MIT"
    assert not any(value.startswith("License ::") for value in classifiers)
    assert "Typing :: Typed" in classifiers

    pytest_opts = data.get("tool", {}).get("pytest", {}).get("ini_options", {})
    assert "-v" in pytest_opts.get("addopts", "")


def test_ci_workflow_guardrails() -> None:
    """Verify CI workflow includes concurrency, ruff linting, compileall, and pytest -v."""
    ci_path = ROOT / ".github" / "workflows" / "ci.yml"
    assert ci_path.is_file()

    content = ci_path.read_text(encoding="utf-8")
    assert "cancel-in-progress: true" in content
    assert "ubuntu-latest" in content
    assert "windows-latest" in content
    assert "macos-latest" in content
    assert "3.10" in content
    assert "3.11" in content
    assert "3.12" in content
    assert "3.13" in content
    assert "python -m compileall -q src tests" in content
    assert "ruff check src tests" in content
    assert "pytest -ra -v" in content


def test_security_policy_structure() -> None:
    """Verify SECURITY.md bilingual structure, supported versions, SLAs, and maintainer contacts."""
    security_path = ROOT / "SECURITY.md"
    assert security_path.is_file()

    content = security_path.read_text(encoding="utf-8")
    assert "## English" in content
    assert "## Deutsch" in content
    assert "0.1.x" in content
    assert "github.com/open201miles/assistant-core/security/advisories/new" in content
    assert "lukisch@users.noreply.github.com" in content
    assert "100% Local-First & Zero Network Egress" in content or "100% Local-First" in content
    assert "48-Hour" in content or "48-Stunden" in content
    assert "5-Business-Day" in content or "5-Werktage" in content


def test_llms_txt_and_docs_sync() -> None:
    """Verify llms.txt contains canonical repository, version, invariants, and timestamp."""
    llms_path = ROOT / "llms.txt"
    assert llms_path.is_file()

    content = llms_path.read_text(encoding="utf-8")
    assert "Last-checked" in content
    assert "2026-12-08" in content
    assert "https://github.com/open201miles/assistant-core" in content
    assert "0.2.2" in content
    assert "INV-LOCAL-01" in content
    assert "INV-SLA-10" in content
    assert "NOTICE" in content
    assert "SKILL.md" in content
    assert "THIRD_PARTY_LICENSES.md" in content


def test_readme_badges_consistency() -> None:
    """Verify essential shields.io badges in English and German READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    for readme in (readme_en, readme_de):
        assert "actions/workflows/ci.yml/badge.svg" in readme
        assert "badge/version-0.2.2-blue.svg" in readme
        assert "badge/pytest-passing" in readme
        assert "badge/Python-3.10" in readme
        assert "badge/License-MIT-green.svg" in readme
        assert "Local--First" in readme
        assert "RunAsInvoker" in readme
        assert "48h" in readme
        assert "open201miles" in readme
        assert "SKILL.md" in readme
        assert "llms.txt" in readme
        assert "Attribution-NOTICE" in readme
        assert "2026--12--08" in readme
        assert "Level%201%20SBOM" in readme
        assert "Plain--Text%20Licenses" in readme


def test_quick_navigation_18_points_parity() -> None:
    """Verify exactly 18 quick navigation points are defined with parity across READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "### 🧭 Quick Navigation" in readme_en
    assert "### 🧭 Schnellnavigation" in readme_de

    for i in range(1, 19):
        assert f"- [{i}." in readme_en, f"Missing navigation point {i} in README.md"
        assert f"- [{i}." in readme_de, f"Missing navigation point {i} in README_de.md"
        assert f"## {i}." in readme_en, f"Missing section header {i} in README.md"
        assert f"## {i}." in readme_de, f"Missing section header {i} in README_de.md"


def test_dual_anchor_navigation_targets() -> None:
    """Verify dual HTML anchors exist for seamless cross-linking in both READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    anchors = [
        "1-overview--why-this-exists",
        "overview--why-this-exists",
        "2-key-capabilities--architecture",
        "key-capabilities--architecture",
        "3-visual-architecture--flowchart",
        "visual-architecture--flowchart",
        "4-target-personas--discoverability",
        "target-personas--discoverability",
        "5-comparative-matrix-vs-alternatives",
        "comparative-matrix-vs-alternatives",
        "6-governance--runtime-invariants",
        "governance--runtime-invariants",
        "7-message-domain--state-machine",
        "message-domain--state-machine",
        "8-end-to-end-execution-sequence",
        "end-to-end-execution-sequence",
        "9-single-data-canon--ddl-contract",
        "single-data-canon--ddl-contract",
        "10-order-worker-lifecycle--concurrency",
        "order-worker-lifecycle--concurrency",
        "11-notification-core--multi-channel-dispatch",
        "notification-core--multi-channel-dispatch",
        "12-drop-in-legacy-compatibility",
        "drop-in-legacy-compatibility",
        "13-integration-guide-bach--unified-gui",
        "integration-guide-bach--unified-gui",
        "14-sibling-ecosystem-matrix",
        "sibling-ecosystem-matrix",
        "15-third-party-licenses--transparency",
        "third-party-licenses--transparency",
        "16-security-policy--slas",
        "security-policy--slas",
        "17-verification--contract-test-suite",
        "verification--contract-test-suite",
        "18-roadmap--changelog",
        "roadmap--changelog",
    ]

    for anchor in anchors:
        assert f'<a id="{anchor}">' in readme_en, f"Missing anchor {anchor} in README.md"
        assert f'<a id="{anchor}">' in readme_de, f"Missing anchor {anchor} in README_de.md"

    for i in range(1, 19):
        sec_anchor = f"sec-{i:02d}"
        assert f'<a id="{sec_anchor}">' in readme_en, f"Missing anchor {sec_anchor} in README.md"
        assert f'<a id="{sec_anchor}">' in readme_de, f"Missing anchor {sec_anchor} in README_de.md"


def test_dual_mermaid_diagrams_in_readmes() -> None:
    """Verify dual interactive Mermaid diagrams (flowchart and sequenceDiagram) in both READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    for readme in (readme_en, readme_de):
        assert "```mermaid\nflowchart TD" in readme
        assert "```mermaid\nsequenceDiagram\n    autonumber" in readme
        assert "MessageStore" in readme
        assert "OrderWorker" in readme
        assert "chat.runtime.process" in readme
        assert "messages" in readme


def test_governance_invariants_table_parity() -> None:
    """Verify all 10 governance and runtime invariants are documented in both READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    invariants = [
        "INV-LOCAL-01",
        "INV-CANON-02",
        "INV-PRIV-03",
        "INV-DROPIN-04",
        "INV-PARENT-05",
        "INV-FAILCLOSED-06",
        "INV-THREAD-07",
        "INV-PLATFORM-08",
        "INV-SYNC-09",
        "INV-SLA-10",
    ]
    for inv in invariants:
        assert inv in readme_en, f"Missing invariant {inv} in README.md"
        assert inv in readme_de, f"Missing invariant {inv} in README_de.md"


def test_sibling_ecosystem_matrix_parity() -> None:
    """Verify partner repositories are linked and described in both READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    partner_repos = [
        "mile200",
        "201miles-operator-console",
        "201miles-scheduler",
        "201miles-chat",
        "agent-ops-stack",
        "marblerun",
        "gardener",
        "clip-storyboard-director",
        "system-auditor",
        "claude-bridge",
        "app-rotator",
        "safe-start-for-codex",
        "githubbot",
        "file-cleaner",
        "CleanMarkdown",
        "open201miles",
    ]
    for repo in partner_repos:
        assert repo.lower() in readme_en.lower(), f"Missing partner repo {repo} in README.md"
        assert repo.lower() in readme_de.lower(), f"Missing partner repo {repo} in README_de.md"


def test_version_parity() -> None:
    """Verify package version is consistent across pyproject, __init__, and CHANGELOG."""
    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    pyproject_version = data.get("project", {}).get("version")

    package_version = assistant_core.__version__
    assert package_version == pyproject_version == "0.2.2"
    assert (ROOT / "SKILL.md").is_file()
    assert (ROOT / "llm.txt").is_file()

    changelog_content = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{package_version}]" in changelog_content

    llms_content = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert f"**Version**: {package_version}" in llms_content


def test_german_umlauts_utf8_integrity() -> None:
    """Verify README_de.md uses native German umlauts and valid UTF-8 without corruption."""
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "ä" in readme_de
    assert "ö" in readme_de
    assert "ü" in readme_de
    assert "ß" in readme_de
    assert "\ufffd" not in readme_de


def test_gitignore_hygiene() -> None:
    """Verify .gitignore includes sync conflict and lock patterns."""
    gitignore_path = ROOT / ".gitignore"
    assert gitignore_path.is_file()

    content = gitignore_path.read_text(encoding="utf-8")
    assert "*.sync-conflict-*" in content
    assert "*-conflict-*" in content
    assert "LOCK*.txt" in content
    assert "LOCK.*" in content


def test_third_party_licenses_inventory() -> None:
    """Verify THIRD_PARTY_LICENSES.md documents zero runtime dependencies and development tools."""
    licenses_path = ROOT / "THIRD_PARTY_LICENSES.md"
    assert licenses_path.is_file()

    content = licenses_path.read_text(encoding="utf-8")
    assert "Python Standard Library" in content
    assert "pytest" in content
    assert "ruff" in content
    assert "MIT License" in content
    assert "Zero-Copyleft" in content
    assert "RunAsInvoker" in content


def test_target_personas_parity() -> None:
    """Verify all 4 target personas are defined in both English and German READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    for persona in ("[PERSONA-01]", "[PERSONA-02]", "[PERSONA-03]", "[PERSONA-04]"):
        assert persona in readme_en, f"Missing {persona} in README.md"
        assert persona in readme_de, f"Missing {persona} in README_de.md"


def test_comparative_matrix_parity() -> None:
    """Verify 10-dimension comparative matrix vs 4 alternatives exists in both READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    for readme in (readme_en, readme_de):
        assert "INV-LOCAL-01" in readme
        assert "INV-CANON-02" in readme
        assert "INV-PRIV-03" in readme
        assert "INV-DROPIN-04" in readme
        assert "INV-PARENT-05" in readme
        assert "INV-FAILCLOSED-06" in readme
        assert "INV-THREAD-07" in readme
        assert "INV-PLATFORM-08" in readme
        assert "INV-SYNC-09" in readme
        assert "INV-SLA-10" in readme


def test_mermaid_diagram_syntax_linter() -> None:
    """Verify all Mermaid diagrams in the repository have valid syntax without parsing issues."""
    import re
    # Simple regex scanner for mermaid blocks ensuring parens in labels are quoted
    mermaid_block_pattern = re.compile(r"```mermaid\s*\n(.*?)\n```", re.DOTALL)
    bad_unquoted_paren = re.compile(r"-->\|[^\"|]*\([^\"|]*\)[^\"|]*\|")

    for md_file in ROOT.glob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        for match in mermaid_block_pattern.finditer(content):
            block = match.group(1)
            # Ensure no unquoted parens in edge labels like -->|label (text)|
            bad = bad_unquoted_paren.search(block)
            assert not bad, f"Unquoted parens in edge label in {md_file.name}: {bad.group(0)}"


def test_no_network_imports_outside_the_notification_senders() -> None:
    """Networking stays confined to the channel senders -- and this pins it there.

    Until wave 2 the module imported no networking at all. Wave 3 ships webhook,
    Discord, Slack and SMTP senders, so `notify.py` imports urllib and smtplib on
    purpose: they reach the network only when the consumer calls them for a
    destination it configured. A blanket "no network imports" check would now have
    to be deleted -- which would give up the guarantee entirely. Instead the check
    names the one module that may, and fails the moment a second one starts.
    """
    forbidden_modules = {"socket", "http", "urllib", "requests", "httpx", "aiohttp", "urllib3", "smtplib"}
    strict_third_party = {"socket", "requests", "httpx", "aiohttp", "urllib3"}
    allowed_files = {"notify.py"}
    src_dir = ROOT / "src" / "assistant_core"

    files_with_network = set()
    for py_file in src_dir.glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        if py_file.name == "notify.py":
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        pkg = alias.name.split(".")[0]
                        assert pkg not in strict_third_party, f"Forbidden network import '{pkg}' in {py_file}"
                elif isinstance(node, ast.ImportFrom) and node.module:
                    pkg = node.module.split(".")[0]
                    assert pkg not in strict_third_party, f"Forbidden network import '{pkg}' in {py_file}"
            continue

        for node in ast.walk(tree):
            pkg = None
            if isinstance(node, ast.Import):
                pkg = next((a.name.split(".")[0] for a in node.names
                            if a.name.split(".")[0] in forbidden_modules), None)
            elif isinstance(node, ast.ImportFrom) and node.module:
                candidate = node.module.split(".")[0]
                pkg = candidate if candidate in forbidden_modules else None
            if pkg:
                files_with_network.add(py_file.name)
                assert py_file.name in allowed_files, (
                    f"Network import '{pkg}' in {py_file.name}: only {sorted(allowed_files)} "
                    "may reach the network, and only on an explicit consumer call."
                )

    assert files_with_network <= allowed_files


# Backward compatibility alias
test_zero_network_egress_contract = test_no_network_imports_outside_the_notification_senders




def test_gitignore_hygiene_patterns() -> None:
    """Verify .gitignore contains comprehensive multi-host conflict, lock, and cache patterns."""
    gitignore_path = ROOT / ".gitignore"
    content = gitignore_path.read_text(encoding="utf-8")
    required_patterns = [
        "*-conflict-*",
        "*.sync-conflict-*",
        "* (kopie)*",
        "* (copy)*",
        "LOCK",
        "LOCK.*",
        "LOCK.user.*",
        "LOCK.until.*",
        "LOCK.condition.*",
        ".automation-lock",
        "*.lock",
        "LOCK*.txt",
        "LOCK.permissions.json",
        "uv.lock",
        ".coverage.*",
        ".pytest_temp/",
        "Desktop.ini",
        "wheelhouse/",
        ".wheel-smoke/",
    ]
    for pattern in required_patterns:
        assert pattern in content, f"Missing gitignore pattern: {pattern}"


def test_pytest_configuration_and_flags() -> None:
    """Verify pytest configuration in pyproject.toml has standardized -ra -v options."""
    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    ini_opts = data.get("tool", {}).get("pytest", {}).get("ini_options", {})
    addopts = ini_opts.get("addopts", "")
    assert "-ra" in addopts
    assert "-v" in addopts
    assert "--basetemp=.pytest_temp" in addopts
    norecursedirs = ini_opts.get("norecursedirs", [])
    assert ".pytest_temp" in norecursedirs


def test_ci_workflow_pytest_flags() -> None:
    """Verify CI workflow executes pytest with standardized -ra -v flags."""
    ci_path = ROOT / ".github" / "workflows" / "ci.yml"
    content = ci_path.read_text(encoding="utf-8")
    assert "pytest -ra -v" in content


def test_changelog_recent_pfad_a_entry() -> None:
    """Verify CHANGELOG.md contains the latest Pfad A release entries."""
    changelog_path = ROOT / "CHANGELOG.md"
    content = changelog_path.read_text(encoding="utf-8")
    assert "## [0.2.2] - 2026-09-18" in content
    assert "## [0.1.2] - 2026-09-10" in content
    assert "Technical Hygiene" in content


def test_pep639_license_files_metadata() -> None:
    """Verify PEP 639 license-files metadata is declared in pyproject.toml."""
    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    license_files = data.get("project", {}).get("license-files", [])
    assert "LICENSE" in license_files
    assert "NOTICE" in license_files
    assert "THIRD_PARTY_LICENSES.md" in license_files
    assert "THIRD_PARTY_LICENSES.txt" in license_files


def test_pep561_typing_marker_and_packaging() -> None:
    """Verify PEP 561 py.typed marker file exists and is registered in package-data."""
    py_typed = ROOT / "src" / "assistant_core" / "py.typed"
    assert py_typed.is_file(), "Missing PEP 561 marker file src/assistant_core/py.typed"

    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    pkg_data = data.get("tool", {}).get("setuptools", {}).get("package-data", {})
    assert "assistant_core" in pkg_data
    assert "py.typed" in pkg_data["assistant_core"]


def test_ci_security_permissions_and_timeout() -> None:
    """Verify CI workflow enforces explicit read-only permissions and execution timeout."""
    ci_path = ROOT / ".github" / "workflows" / "ci.yml"
    content = ci_path.read_text(encoding="utf-8")
    assert "permissions:" in content
    assert "contents: read" in content
    assert "timeout-minutes: 10" in content


def test_root_notice_attribution_and_legal() -> None:
    """Verify root NOTICE file exists with explicit copyright and umbrella governance."""
    notice_path = ROOT / "NOTICE"
    assert notice_path.is_file(), "Missing root NOTICE file"

    content = notice_path.read_text(encoding="utf-8")
    assert "Copyright (c) 2026 Lukas Geiger" in content
    assert "open201miles" in content
    assert "THIRD_PARTY_LICENSES.md" in content


def test_keywords_saturated_and_project_urls() -> None:
    """Verify pyproject.toml saturated 20 keywords and project URLs include Notice."""
    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project = data.get("project", {})

    keywords = project.get("keywords", [])
    assert len(keywords) == 20, f"Expected exactly 20 saturated keywords, found {len(keywords)}"

    urls = project.get("urls", {})
    assert "Notice" in urls
    assert "LLM Ready" in urls
    assert "Homepage" in urls
    assert "Security" in urls
    assert "Changelog" in urls
    assert "Third-Party Licenses" in urls


def test_level1_sbom_invariant_matrix() -> None:
    """Verify THIRD_PARTY_LICENSES.md includes formal Level 1 SBOM Invariant Matrix."""
    lic_path = ROOT / "THIRD_PARTY_LICENSES.md"
    assert lic_path.is_file()

    content = lic_path.read_text(encoding="utf-8")
    assert "Level 1 SBOM Invariant Cross-Reference Matrix" in content
    assert "zero external runtime dependency" in content.lower()
    assert "[NOTICE](NOTICE)" in content
    for i in range(1, 11):
        if i == 1:
            inv = "INV-LOCAL-01"
        elif i == 2:
            inv = "INV-CANON-02"
        elif i == 3:
            inv = "INV-PRIV-03"
        elif i == 4:
            inv = "INV-DROPIN-04"
        elif i == 5:
            inv = "INV-PARENT-05"
        elif i == 6:
            inv = "INV-FAILCLOSED-06"
        elif i == 7:
            inv = "INV-THREAD-07"
        elif i == 8:
            inv = "INV-PLATFORM-08"
        elif i == 9:
            inv = "INV-SYNC-09"
        elif i == 10:
            inv = "INV-SLA-10"
        assert inv in content, f"Missing invariant {inv} in Level 1 SBOM matrix"


def test_german_statutory_bgb_notice() -> None:
    """Verify German statutory notice (§ 521 BGB Gefälligkeitsrecht) across key documents."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")
    security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")

    assert "521 BGB" in readme_en
    assert "521 BGB" in readme_de
    assert "521 BGB" in security
    assert "Gefälligkeitsrecht" in readme_de
    assert "Gefälligkeitsrecht" in security


def test_ci_lifecycle_workflows_and_labels_manifest() -> None:
    """Verify CI lifecycle workflows and labels manifest exist with required structure."""
    auto_assign = ROOT / ".github" / "workflows" / "auto-assign.yml"
    assert auto_assign.is_file(), "Missing .github/workflows/auto-assign.yml"
    assign_content = auto_assign.read_text(encoding="utf-8")
    assert "actions/github-script@v7" in assign_content
    assert "timeout-minutes: 5" in assign_content
    assert "pull_request_target:" in assign_content

    label_sync = ROOT / ".github" / "workflows" / "label-sync.yml"
    assert label_sync.is_file(), "Missing .github/workflows/label-sync.yml"
    sync_content = label_sync.read_text(encoding="utf-8")
    assert "EndBug/label-sync@v2" in sync_content
    assert "timeout-minutes: 5" in sync_content

    labels_yml = ROOT / ".github" / "labels.yml"
    assert labels_yml.is_file(), "Missing .github/labels.yml"
    labels_content = labels_yml.read_text(encoding="utf-8")
    for lbl in ["bug", "enhancement", "good first issue", "help wanted", "documentation", "duplicate", "wontfix", "priority: high", "priority: low", "needs-triage", "stale"]:
        assert f"name: {lbl}" in labels_content or f"name: '{lbl}'" in labels_content


def test_third_party_licenses_plain_text_companion() -> None:
    """Verify THIRD_PARTY_LICENSES.txt Level 1 SBOM plain-text companion."""
    txt_path = ROOT / "THIRD_PARTY_LICENSES.txt"
    assert txt_path.is_file(), "Missing THIRD_PARTY_LICENSES.txt"
    content = txt_path.read_text(encoding="utf-8")
    assert "MIT License" in content
    assert "Python Standard Library" in content
    assert "PSF-2.0" in content
    for inv in [
        "INV-LOCAL-01", "INV-CANON-02", "INV-PRIV-03", "INV-DROPIN-04", "INV-PARENT-05",
        "INV-FAILCLOSED-06", "INV-THREAD-07", "INV-PLATFORM-08", "INV-SYNC-09", "INV-SLA-10"
    ]:
        assert inv in content, f"Missing invariant {inv} in THIRD_PARTY_LICENSES.txt"


def test_plain_text_licenses_url_in_pyproject() -> None:
    """Verify Plain-Text Licenses URL is registered in pyproject.toml."""
    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = data.get("project", {}).get("urls", {})
    assert "Plain-Text Licenses" in urls
    assert urls["Plain-Text Licenses"] == "https://github.com/open201miles/assistant-core/blob/main/THIRD_PARTY_LICENSES.txt"


def test_changelog_pfad_a_entry_20260928() -> None:
    """Verify CHANGELOG.md contains 2026-09-28 Pfad A entries."""
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "Pfad A Audit - 2026-09-28" in changelog
    assert "auto-assign.yml" in changelog


def test_ascii_four_view_topology_parity() -> None:
    """Verify ASCII 4-View Architectural Topology exists in both READMEs with parity."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "### ASCII Architectural Topology (Four-View Projection)" in readme_en
    assert "### ASCII-Architekturtopologie (Vier-Sichten-Projektion)" in readme_de

    for v in [
        "[VIEW 1: CALLER RUNTIMES, USER INTERFACES & AGENT CLIENTS]",
        "[VIEW 2: ASSISTANT-CORE NEUTRAL DOMAIN ENGINE & TRANSACTIONAL WORKER]",
        "[VIEW 3: RUNTIME PERSISTENCE, SINGLE DATA CANON & AUDIT INTEGRITY]",
        "[VIEW 4: AIR-GAP DEFENSE PERIMETER, ZERO-EGRESS & RUNASINVOKER BOUNDARY]",
    ]:
        assert v in readme_en, f"Missing {v} in README.md"

    for s in [
        "[SICHT 1: CONSUMER-RUNTIMES, BENUTZEROBERFLÄCHEN & AGENTEN-CLIENTS]",
        "[SICHT 2: ASSISTANT-CORE NEUTRALE DOMÄNEN-ENGINE & TRANSAKTIONALER WORKER]",
        "[SICHT 3: RUNTIME-PERSISTENZ, EIN-DATENKANON & AUDIT-INTEGRITÄT]",
        "[SICHT 4: AIR-GAP-SICHERHEITSPERIMETER, ZERO-EGRESS & RUNASINVOKER-SCHUTZGRENZE]",
    ]:
        assert s in readme_de, f"Missing {s} in README_de.md"


def test_contributing_guide_parity_and_invariants() -> None:
    """Verify CONTRIBUTING.md exists, is bilingual, and documents all 10 invariants and Plan D workflow."""
    contributing_path = ROOT / "CONTRIBUTING.md"
    assert contributing_path.is_file(), "Missing CONTRIBUTING.md"

    content = contributing_path.read_text(encoding="utf-8")
    assert "## English" in content
    assert "## Deutsch" in content
    assert "Plan D" in content
    assert "RunAsInvoker" in content
    assert "521 BGB" in content
    assert "48h" in content or "48-Hour" in content or "48 Stunden" in content

    for i in range(1, 11):
        if i == 1:
            inv = "INV-LOCAL-01"
        elif i == 2:
            inv = "INV-CANON-02"
        elif i == 3:
            inv = "INV-PRIV-03"
        elif i == 4:
            inv = "INV-DROPIN-04"
        elif i == 5:
            inv = "INV-PARENT-05"
        elif i == 6:
            inv = "INV-FAILCLOSED-06"
        elif i == 7:
            inv = "INV-THREAD-07"
        elif i == 8:
            inv = "INV-PLATFORM-08"
        elif i == 9:
            inv = "INV-SYNC-09"
        elif i == 10:
            inv = "INV-SLA-10"
        assert inv in content, f"Missing invariant {inv} in CONTRIBUTING.md"


def test_pyproject_level_1_sbom_and_contributing_urls() -> None:
    """Verify pyproject.toml registers Contributing, Level 1 SBOM, and Third-Party Licenses (Text) endpoints."""
    pyproject_path = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = data.get("project", {}).get("urls", {})

    assert "Contributing" in urls
    assert "Level 1 SBOM" in urls
    assert "Third-Party Licenses (Text)" in urls
    assert urls["Homepage"] == "https://github.com/open201miles/assistant-core#readme"


def test_sbom_text_companion_currency_and_fulltext_licenses_20261002() -> None:
    """Verify THIRD_PARTY_LICENSES.txt Level 1 SBOM text companion stand 2026-10-02."""
    txt_path = ROOT / "THIRD_PARTY_LICENSES.txt"
    assert txt_path.is_file()
    content = txt_path.read_text(encoding="utf-8")

    assert "2026-10-02" in content
    assert "MIT License" in content
    assert "PSF-2.0" in content
    assert "521 BGB" in content
    assert "48 hours" in content

    for inv in [
        "INV-LOCAL-01", "INV-CANON-02", "INV-PRIV-03", "INV-DROPIN-04", "INV-PARENT-05",
        "INV-FAILCLOSED-06", "INV-THREAD-07", "INV-PLATFORM-08", "INV-SYNC-09", "INV-SLA-10"
    ]:
        assert inv in content, f"Missing invariant {inv} in THIRD_PARTY_LICENSES.txt"


def test_changelog_pfad_b_currency_20261002() -> None:
    """Verify CHANGELOG.md contains 2026-10-02 Pfad B audit entries."""
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "Pfad B Audit - 2026-10-02" in changelog
    assert "ASCII Four-View Architectural Topology" in changelog
