"""
PICEE-PA v2.0 Institutional Compliance & Art. 116 D.Lgs. 36/2023 Audit Report Generator
Generates a human-readable, verifiable technical compliance report (Markdown) from a
PiceeEvidenceLedger and ModI envelopes for AgID Det. 169/2026, L. 132/2025, EU AI Act Art. 12/14,
and Italian Public Contract execution checks (D.Lgs. 36/2023 Art. 116 / Allegato II.14).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, Optional

from .interop import ModIInteropEnvelope
from .ledger import PiceeEvidenceLedger


def generate_pa_audit_report(
    ledger: PiceeEvidenceLedger,
    ipa_code: str = "PA_SAMPLE_001",
    procedure_ref: str = "VERIFICA_CONFORMITA_AI_PA",
    modi_envelopes: Optional[Iterable[ModIInteropEnvelope]] = None,
) -> str:
    """
    Renders a deterministic compliance audit report suitable for RUP / DEC / RTD verification files.
    """
    chain_ok, fail_idx, fail_reason = ledger.verify_integrity()
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    bundles = list(ledger._chain)
    modi_list = list(modi_envelopes or [])

    allowed = sum(1 for b in bundles if b.decision.value == "ALLOW")
    blocked = sum(1 for b in bundles if b.decision.value == "DENY")
    reviewed = sum(1 for b in bundles if b.decision.value == "REVIEW")

    lines = [
        "# Relazione Tecnica di Conformità & Tracciabilità Algoritmica (PICEE-PA v2.0)",
        f"- **Ente (Codice IPA):** `{ipa_code}`",
        f"- **Procedimento / Contratto:** `{procedure_ref}`",
        f"- **Data Generazione:** `{now_str}`",
        f"- **Integrità Catena Merkle (`SHA-256`):** `{'VERIFICATA (INTATTA)' if chain_ok else f'COMPROMESSA @ index={fail_idx} ({fail_reason})'}`",
        f"- **Root / Latest Evidence Hash:** `{ledger.latest_evidence_hash}`",
        "",
        "## 1. Riepilogo Esecuzioni Regolate",
        f"- **Totale azioni AI valutate:** `{len(bundles)}`",
        f"- **Consentite ed eseguite (`ALLOW`):** `{allowed}`",
        f"- **Bloccate fail-closed (`DENY`):** `{blocked}`",
        f"- **Sospese per firma umana (`REVIEW`):** `{reviewed}`",
        "",
        "## 2. Quadro Normativo Verificato",
        "- **Reg. (UE) 2024/1689 (EU AI Act):** Art. 12 (*Record-keeping*) e Art. 14 (*Human oversight*).",
        "- **Legge 132/2025, Art. 14:** Trasparenza, tracciabilità e imputabilità umana non delegabile nei procedimenti PA.",
        "- **Linee Guida AgID (Det. DG n. 169/2026):** Governo RTD, robustezza e controlli pre/post-esecuzione.",
        "- **Giurisprudenza Consiglio di Stato (Sent. 8472/2019 & 2270/2019):** Divieto di decisione algoritmica esclusiva e piena conoscibilità.",
        "- **Codice dei Contratti Pubblici (D.Lgs. 36/2023, Art. 116 & All. II.14):** Evidenze oggettive verificabili dal DEC/RUP.",
        "",
        "## 3. Registro Cronologico delle Evidenze (`AEB`)",
        "| # | AEB ID | AEE ID | Esito | Stato Esecuzione | Target | Evidence SHA-256 (prefisso) |",
        "|---|--------|--------|-------|------------------|--------|-----------------------------|",
    ]

    for b in bundles:
        lines.append(
            f"| {b.chain_index} | `{b.aeb_id}` | `{b.aee_id}` | **{b.decision.value}** | `{b.execution_status}` | `{b.execution_target}` | `{b.evidence_hash[:16]}...` |"
        )

    if modi_list:
        lines.extend([
            "",
            "## 4. Buste di Interoperabilità AgID ModI / PDND",
            "| Message ID | Issuer IPA | Target IPA | Pattern | Legal Imputation Digest (prefisso) |",
            "|------------|------------|------------|---------|------------------------------------|",
        ])
        for env in modi_list:
            lines.append(
                f"| `{env.message_id}` | `{env.issuer_ipa}` | `{env.target_ipa}` | `{env.security_pattern}` | `{env.imputation_digest[:16]}...` |"
            )

    lines.append("")
    return "\n".join(lines)
