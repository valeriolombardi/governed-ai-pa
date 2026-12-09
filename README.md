# PICEE-PA - Governed AI Execution for Public Administration

[![CI](https://github.com/valeriolombardi/governed-ai-pa/actions/workflows/ci.yml/badge.svg)](https://github.com/valeriolombardi/governed-ai-pa/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/picee-pa.svg)](https://pypi.org/project/picee-pa/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25014712.svg)](https://doi.org/10.5281/zenodo.25014712)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE-CODE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-3776ab.svg)](pyproject.toml)

**Policy -> Identity -> Capability -> Execution -> Evidence**

PICEE-PA is an independent, vendor-neutral **open-source runtime guard & application profile** for governing AI-initiated actions in European and Italian Public Administration. It connects **administrative authorization** (purpose, legal basis, RUP/Dirigente imputation, non-exclusivity) to **technical execution controls** (bounded capability, delegation attenuation, fail-closed human oversight, SHA-256 Merkle evidence ledger, and AgID ModI/PDND envelope generation).

- **Try the Live Browser Simulator & RTD Clause Generator:** **[valeriolombardi.github.io/governed-ai-pa/#simulator](https://valeriolombardi.github.io/governed-ai-pa/#simulator)**
- **Developers Italia Metadata Standard:** Validated [`publiccode.yml`](publiccode.yml) (`0.3` + Italian extension `0.2`) for Italian Public Administration Reuse Catalog discovery
- **European Commission Index:** [Interoperable Europe Portal](https://interoperable-europe.ec.europa.eu/collection/egovernment/solution/picee-pa)
- **Author:** **Valerio Lombardi** ([ORCID 0009-0006-3949-6228](https://orcid.org/0009-0006-3949-6228))

> Status: `v2.0.0` — Installable Python Guard (`@govern_pa_action`), **MCP (`tools/call`) Governance Middleware (`PiceeMcpMiddleware`)**, **Relazione di Conformità (`picee report` — Art. 116 D.Lgs. 36/2023 / Det. AgID 169/2026)**, `publiccode.yml` Developers Italia compliance, Live Interactive Simulator, and CI/CD (**EU AI Act Reg. 2024/1689 Art. 12–14**, **Legge 132/2025 Art. 14**, **AgID Guidelines Det. DG n. 169/2026**, **Consiglio di Stato Sent. 8472/2019**, **CAD D.Lgs. 82/2005**, **AgID ModI / PDND**).

## 30-Second Quickstart (Zero Third-Party Dependencies)

```bash
pip install picee-pa
picee simulate
picee report
```

Wrap any AI agent tool or workflow function in 6 lines with fail-closed `EU AI Act Art. 14` & `CdS 8472/2019` enforcement:

```python
from picee import ActionClass, PiceePaGuard, govern_pa_action

guard = PiceePaGuard(ipa_code="C_F839_NA", office_code="UOR_TRANSIZIONE_DIGITALE")

@govern_pa_action(action="award.approve", action_class=ActionClass.L3, guard=guard)
def issue_act(cig: str) -> dict:
    return {"cig": cig, "status": "issued"}

# Blocks without RUP co-signature or if flagged as exclusive algorithmic decision:
outcome = issue_act("B123456789", governance={
    "rup_name": "Ing. RUP",
    "rup_tax_code": "RSSMRA80A01F839X",
    "digital_signature_token": "eidas:spid:token-ok",
    "is_exclusive_algorithmic": False,
})
print(outcome.aeb.evidence_hash, outcome.modi_envelope.message_id)
```

Wrap any **MCP (`tools/call`) agent** and generate an **Art. 116 / Det. AgID 169/2026 Compliance Audit Report**:

```python
from picee import ActionClass, PiceeMcpMiddleware, generate_pa_audit_report

mcp = PiceeMcpMiddleware()
mcp.register_tool("approve_award", lambda cig: {"cig": cig}, action_class=ActionClass.L3)
# Blocks exclusive algorithmic calls; emits AEB SHA-256 + ModI proof when signed by RUP
report_md = generate_pa_audit_report(mcp.guard.ledger, ipa_code="C_F839_NA")
```

## Ready-to-Use RTD / Procurement Clause (`Det. AgID 169/2026` + `L. 132/2025`)

Public Administrations (RTD, RUP, DPO) adopting AI tools or SaaS/agentic workflows can test compliance online in the **[Interactive Simulator & Clause Builder](https://valeriolombardi.github.io/governed-ai-pa/#simulator)** and copy the standardized tender/deliberation clause mapping `L0–L3` human-in-the-command gates, mandatory Merkle audit trail (`AEE`/`AEB`), and human accountability.

## Regulatory Alignment (Updated Dec 2026)

PICEE-PA operationalizes accountability-by-design controls aligned with:
- **EU AI Act (Regulation (EU) 2024/1689)** — human oversight (Art. 14), risk classification, logging and traceability;
- **Italian AI Law (Legge 132/2025, Art. 14)** — transparency, traceability, and non-delegable human administrative accountability in public proceedings;
- **AgID Guidelines for AI Adoption in Public Administration (Determinazione DG n. 169 of 9 November 2026, Art. 71 CAD)** — Plan-Do-Check-Act (PDCA / ISO/IEC 42001) governance led by the RTD, data quality prerequisites, adversarial robustness (*evasion* / *poisoning* / privacy risks), and human-in-the-command execution;
- **Italian Administrative Jurisprudence & Digital Framework** — Consiglio di Stato Sent. 2270/2019 & 8472/2019, CAD (D.Lgs. 82/2005), AgID ModI / PDND, and public ICT procurement controls (D.Lgs. 36/2023).

> Independent vendor-neutral research & open-source reference profile (*Under development* on the European Commission's Interoperable Europe Portal; not formally adopted by a PA).

## Why PICEE-PA

Modern agentic systems can call tools and create side effects. General governance and technical controls already exist (EU AI Act, NIST, Canada, Microsoft Agent Governance Toolkit, OPA/Cedar, etc.). PICEE-PA does **not** claim to invent those components. It proposes a public-sector profile that makes the authorization chain explicit for each significant action:

1. **Policy** - purpose, process, rules, constraints and risk.
2. **Identity** - requester, agent/workload, sponsor and delegation.
3. **Capability** - bounded action, resource, data scope and budget.
4. **Execution** - fail-closed enforcement, approvals, isolation and recovery.
5. **Evidence** - policy decision, approval, actual side effects, provenance and versions.

Two proposed interoperable artefacts are included:

- **AEE - Administrative Execution Envelope**: pre-execution contract.
- **AEB - Administrative Evidence Bundle**: post-execution evidence package.

## Repository contents

- `paper/` - final paper (Italian; English abstract/spec summary can be added later)
- `spec/PICEE-PA-SPEC.md` - implementer-oriented specification draft
- `schemas/` - JSON Schemas for AEE and AEB
- `examples/` - synthetic example envelopes/bundles
- `src/` + `tests/` - minimal synthetic reference implementation
- `docs/` - GitHub Pages landing page
- `references/` - annotated source list

## Action classes

| Class | Meaning | Default control |
|---|---|---|
| L0 | Assistive/read/draft | proportionate logging |
| L1 | Preparatory/triage/recommend | policy + traceability + correction |
| L2 | Reversible state change | narrow capability + risk-based approval + recovery |
| L3 | Consequential/rights/finance/irreversible | meaningful human authorization by default + strong evidence |

## Citation

If you use PICEE-PA, its specification, schemas or reference implementation,
please cite the archived release (`v1.3.0`):

> Lombardi, V. (2026). *PICEE-PA: Governed AI Execution for Public Administration* (v1.3.0). Zenodo. DOI: 10.5281/zenodo.22897999

- **Release `v1.3.0` DOI:** **10.5281/zenodo.22897999**
- **Concept / `v1.0.0` DOI:** **10.5281/zenodo.22229330**

Citation metadata are also available in [`CITATION.cff`](CITATION.cff).

## Independence

This repository contains independent personal research. The views expressed are solely those of the author and do not represent any organisation, institution, or employer.

## Licensing

- Code and JSON schemas: Apache License 2.0 (`LICENSE-CODE`)
- Paper, specification, diagrams and documentation: CC BY 4.0 (`LICENSE-DOCS`)
