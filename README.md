# PICEE-PA - Governed AI Execution for Public Administration

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22897999.svg)](https://doi.org/10.5281/zenodo.22897999)

**Policy -> Identity -> Capability -> Execution -> Evidence**

PICEE-PA is an independent, vendor-neutral **design proposal / public-administration application profile** for governing AI-initiated actions. It connects administrative authorization (purpose, process, delegation and accountability) to technical authorization (identity, capabilities, policy enforcement and runtime controls), one action at a time.

Author: **Valerio Lombardi**  
ORCID: **https://orcid.org/0009-0006-3949-6228**  
Project Portal: **https://valeriolombardi.github.io/governed-ai-pa/** · [Interoperable Europe Portal](https://interoperable-europe.ec.europa.eu/collection/egovernment/solution/picee-pa)

> Status: v1.3 reference implementation & empirical validation (EU AI Act Reg. 2024/1689 Art. 14, Legge 132/2025 Art. 14, AgID Guidelines Det. DG n. 169/2026, Consiglio di Stato Sent. 8472/2019 non-exclusivity, CAD D.Lgs. 82/2005, AgID ModI / PDND). Open research and technical framework for public administration.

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
