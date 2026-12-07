# Changelog

## v2.0.0 — 2026-12-07

- **MCP (`Model Context Protocol`) Governance Middleware (`src/picee/mcp.py`):**
  - Added zero-dependency `PiceeMcpMiddleware` wrapping JSON-RPC `tools/call` agents with fail-closed `L0–L3` human oversight, Consiglio di Stato Sent. 8472/2019 checks, and signed `_picee_evidence` + ModI outputs.
- **PA Compliance Audit Report Generator (`src/picee/audit_report.py`, `picee report`):**
  - Deterministically compiles a Markdown *Relazione Tecnica di Conformità* aligned with `D.Lgs. 36/2023 Art. 116 / Allegato II.14`, `Legge 132/2025 Art. 14`, `AgID Det. DG n. 169/2026`, and `EU AI Act Art. 12 & 14`.
- **Italian PA Reuse Catalog Standard (`publiccode.yml` + `italia/publiccode-parser-action`):**
  - Added bilingual (`it`/`en`) `publiccode.yml` validated automatically in GitHub CI for **Developers Italia** indexing.

## v1.4.0 — 2026-12-03

- **Drop-In Runtime Guard & Python Decorator (`src/picee/guard.py`):**
  - Added `@govern_pa_action` and `PiceePaGuard` to wrap any Python AI agent tool call (`L0–L3`) with fail-closed enforcement, tamper-evident Merkle ledger logging, Consiglio di Stato Sent. 8472/2019 checks, and automatic AgID ModI/PDND envelope export.
- **Zero-Dependency CLI & Installable Package (`pyproject.toml`, `src/picee/cli.py`):**
  - Added PEP 621 packaging (`pip install git+https://github.com/valeriolombardi/governed-ai-pa.git`) and `picee` CLI (`picee simulate`, `picee check <aee.json>`, `picee version`).
- **Live Browser Compliance Simulator & RTD Clause Builder (`docs/index.html`):**
  - Added an interactive client-side simulator with Web Crypto SHA-256 `AEB` / `ModI` proof generation and ready-to-copy `AgID Det. 169/2026` + `L. 132/2025` PA procurement clauses.
- **GitHub Actions CI (`.github/workflows/ci.yml`) & Guard Test Suite (`tests/test_guard_cli.py`):**
  - Multi-version CI matrix (`Python 3.10 / 3.11 / 3.12`) covering all unit, adversarial, interop, guard, and CLI tests (`18/18` passing).

## v1.3.0 — 2026-11-22

- **Consiglio di Stato Administrative Compliance Engine (`src/picee/interop.py`):**
  - Enforced the Constitutional Principle of Non-Exclusivity of Algorithmic Decisions (Sentenza CdS n. 8472/2019): strict fail-closed rejection of autonomous administrative acts lacking human oversight.
  - Implemented total computational explainability and policy binding checks (Sentenza CdS n. 2270/2019).
  - Implemented administrative legal imputation (`AdministrativeImputation`) linking decisions to the physical RUP / Dirigente under L. 241/1990 and CAD Art. 24.
- **AgID ModI & PDND Interoperability Gateway:**
  - Implemented `ModIInteropEnvelope` conforming to AgID standard `INTEGRITY_REST_01` for secure institutional data exchange with the Piattaforma Digitale Nazionale Dati (PDND).
  - Formal JSON Schema definition in `schemas/picee_interop_v1.3.json`.
- **Institutional Research Paper (`paper/PICEE-PA_Administrative_Imputation_Paper_v1.3.md`):**
  - Formal paper by Valerio Lombardi (ORCID: `0009-0006-3949-6228`) connecting algorithmic governance, CAD, EU AI Act Art. 14, and Consiglio di Stato jurisprudence.
- **Automated Interoperability Test Suite (`tests/test_interop.py`):**
  - 13/13 passing tests across adversarial defenses and administrative law compliance.

## v1.2.0 — 2026-11-22

- **Adversarial Benchmark & Empirical Validation:** Implemented validation harness for Hypotheses H1 (Adversarial Protection), H2 (Audit Tampering), and H5 (Delegation Attenuation).
- **Formal Attenuation Engine (`src/picee/enforcement.py`):** Enforced mathematical delegation attenuation across recursive subagent chains, blocking Confused Deputy and privilege escalation attacks.
- **Cryptographic Evidence Ledger (`src/picee/ledger.py`):** Implemented Merkle hash-chaining audit trail for AEBs with 100% mathematical tamper detection under EU AI Act Art. 12 & CAD Art. 20–23.
- **Action Class Gates (L0–L3):** Added mandatory fail-closed human oversight gates for L3 consequential administrative acts and rollback plan registration for L2 acts.
- **Automated Adversarial Test Suite (`tests/test_adversarial.py`):** 8 automated tests covering prompt injection, delegation amplification, temporal escalation, TOCTOU drift, and log tampering.
- **Scientific Research Addendum (`paper/PICEE-PA_Addendum_v1.2_Empirical_Validation.md`):** Formal documentation of mathematical invariants and empirical benchmark results.

## v1.1.0 — 2026-09-22

- Replaced the weak PoC baseline with a strong context-rich authorization baseline.
- Reframed PICEE-PA without claiming a new authorization engine.
- Added authority-reconstruction validation.
- Added comparison matrix against existing governance and authorization approaches.
- Added institutional brief.
- Added technical discussion paper focused on administrative authority, technical authorization, execution and evidence.
- Added validation PoC and automated tests.

## v1.0.0

- Initial public design proposal.
- Final Italian paper.
- AEE/AEB schemas and synthetic examples.
- Minimal reference implementation and tests.
- GitHub Pages landing page.
