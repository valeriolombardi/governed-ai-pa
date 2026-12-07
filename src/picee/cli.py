"""
PICEE-PA CLI (`picee`)
Provides instant command-line verification of AEE JSON envelopes and a self-contained
compliance simulation showing fail-closed protection under EU AI Act, L. 132/2025,
AgID Det. 169/2026 and Consiglio di Stato Sent. 8472/2019.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .audit_report import generate_pa_audit_report
from .enforcement import PiceeEnforcementEngine, parse_iso8601, sha256_canonical
from .guard import PiceeGovernanceViolation, PiceePaGuard
from .mcp import PiceeMcpMiddleware
from .models import AEE, ActionClass, Approval, Capability, Decision, PolicyReference


def _check_aee_json(path: Path, approved: bool = False) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = ["aee_id", "purpose", "requester", "agent", "capability", "action_class", "policy"]
    missing = [k for k in required if k not in data]
    if missing:
        print(json.dumps({"decision": "DENY", "reason": f"missing_fields:{','.join(missing)}"}, indent=2))
        return 2

    cls = ActionClass(data["action_class"])
    pol = data["policy"]
    pol_id = pol.get("policy_id") or pol.get("id") or "default-policy"
    pol_ver = pol.get("version", "1.0.0")
    pol_hash = pol.get("policy_hash") or pol.get("sha256") or sha256_canonical({"id": pol_id, "version": pol_ver})

    aee = AEE(
        aee_id=data["aee_id"],
        purpose=data["purpose"],
        legal_framework=data.get("legal_framework") or ["Reg. (UE) 2024/1689 Art. 14", "Det. AgID 169/2026"],
        requester=data["requester"],
        ai_agent=data["agent"],
        delegation_chain=[],
        action_class=cls,
        capability=Capability(
            action=data["capability"]["action"],
            resource=data["capability"]["resource"],
        ),
        approval=Approval(
            required=bool(data.get("approval", {}).get("required", False)),
            approval_id="cli-approved" if approved else data.get("approval", {}).get("approval_id"),
            signature="cli-sig" if approved else data.get("approval", {}).get("signature"),
        ),
        policy=PolicyReference(policy_id=pol_id, version=pol_ver, policy_hash=pol_hash),
    )

    engine = PiceeEnforcementEngine()
    now_str = data.get("evaluated_at") or "2026-12-03T10:00:00+00:00"
    active_policies = {pol_id: {"version": pol_ver, "hash": pol_hash}}
    decision, reason = engine.evaluate(aee, active_policies, now_str)
    print(json.dumps({"aee_id": aee.aee_id, "action_class": cls.value, "decision": decision.value, "reason": reason}, indent=2))
    return 0 if decision == Decision.ALLOW else 1


def _simulate() -> int:
    guard = PiceePaGuard(ipa_code="C_F839_NA", office_code="UOR_SISTEMI_INFORMATIVI", target_ipa="PDND_MODI_CAMPANIA")

    def emit_decree(tender_id: str) -> dict:
        return {"tender_id": tender_id, "status": "issued"}

    print(f"=== PICEE-PA v{__version__} Live Compliance Simulation ===")
    print("[Case 1] Exclusive algorithmic L3 procurement action WITHOUT RUP signature:")
    try:
        guard.execute_guarded(
            emit_decree,
            "CIG-2026-DEMO",
            action="procurement.award.issue",
            resource="procurement/CIG-2026-DEMO",
            purpose="Consequential award determination",
            action_class=ActionClass.L3,
            rup_name="Ing. RUP Demo",
            rup_tax_code="RSSMRA80A01F839X",
            digital_signature_token="",
            is_exclusive_algorithmic=True,
        )
    except PiceeGovernanceViolation as exc:
        print(f"  -> BLOCKED ({exc.decision.value}): {exc.reason}")

    print("\n[Case 2] L3 procurement action WITH valid human RUP co-signature & non-exclusive imputation:")
    outcome = guard.execute_guarded(
        emit_decree,
        "CIG-2026-DEMO",
        action="procurement.award.issue",
        resource="procurement/CIG-2026-DEMO",
        purpose="Consequential award determination",
        action_class=ActionClass.L3,
        rup_name="Ing. RUP Demo",
        rup_tax_code="RSSMRA80A01F839X",
        digital_signature_token="eidas:cms:valid-rup-signature-2026",
        is_exclusive_algorithmic=False,
    )
    ledger_ok, fail_idx, fail_reason = guard.ledger.verify_integrity()
    print(f"  -> ALLOWED ({outcome.decision.value}): {outcome.reason}")
    print(f"  -> Merkle AEB Hash: {outcome.aeb.evidence_hash}")
    print(f"  -> AgID ModI MsgID: {outcome.modi_envelope.message_id if outcome.modi_envelope else 'N/A'}")
    print(f"  -> Ledger Chain Integrity: {ledger_ok} (entries={len(guard.ledger)}, fail_idx={fail_idx}, reason={fail_reason})")
    return 0


def _report() -> int:
    guard = PiceePaGuard(ipa_code="C_F839_NA", office_code="UOR_TRANSIZIONE_DIGITALE", target_ipa="PDND_MODI_CAMPANIA")
    mcp = PiceeMcpMiddleware(guard=guard)
    mcp.register_tool("approve_award", lambda cig: {"cig": cig, "awarded": True}, action_class=ActionClass.L3)
    mcp.handle_jsonrpc({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "approve_award", "arguments": {"cig": "B999888777", "_picee_governance": {
            "rup_name": "Ing. RUP", "rup_tax_code": "RSSMRA80A01F839X",
            "digital_signature_token": "sig", "is_exclusive_algorithmic": True
        }}}
    })
    out = mcp.handle_jsonrpc({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "approve_award", "arguments": {"cig": "B999888777", "_picee_governance": {
            "rup_name": "Ing. RUP", "rup_tax_code": "RSSMRA80A01F839X",
            "digital_signature_token": "eidas:cms:valid-rup-signature-2026", "is_exclusive_algorithmic": False
        }}}
    })
    _ = out
    print(generate_pa_audit_report(guard.ledger, ipa_code="C_F839_NA", procedure_ref="VERIFICA_CONFORMITA_AI_GARA_B999888777"))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="picee", description="PICEE-PA Compliance & Governance CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("version", help="Print installed PICEE-PA version")
    sub.add_parser("simulate", help="Run fail-closed L3 compliance and AgID ModI simulation")
    sub.add_parser("report", help="Generate a Markdown Relazione Tecnica di Conformita (L. 132/2025, Det. AgID 169/2026, Art. 116)")

    chk = sub.add_parser("check", help="Validate an AEE JSON envelope file")
    chk.add_argument("aee_file", type=Path, help="Path to AEE JSON file")
    chk.add_argument("--approved", action="store_true", help="Simulate human approval present")

    args = parser.parse_args(argv)
    if args.command == "version":
        print(f"picee-pa {__version__}")
        return 0
    if args.command == "simulate":
        return _simulate()
    if args.command == "report":
        return _report()
    if args.command == "check":
        return _check_aee_json(args.aee_file, approved=args.approved)
    return 1


if __name__ == "__main__":
    sys.exit(main())
