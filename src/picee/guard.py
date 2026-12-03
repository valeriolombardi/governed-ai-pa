"""
PICEE-PA v1.4 Drop-In Runtime Guard & Python Decorator
Enforces Policy -> Identity -> Capability -> Execution -> Evidence + Administrative Imputation
around any AI agent tool call with fail-closed semantics.
"""

from __future__ import annotations

import functools
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

from .enforcement import PiceeEnforcementEngine, sha256_canonical
from .interop import AdministrativeImputation, ConsiglioDiStatoValidator, InteropGateway, ModIInteropEnvelope
from .ledger import PiceeEvidenceLedger
from .models import AEE, AEB, ActionClass, Approval, Capability, Decision, PolicyReference, RollbackPlan


class PiceeGovernanceViolation(PermissionError):
    """Raised when an AI action fails closed under PICEE-PA / EU AI Act / CdS governance checks."""

    def __init__(self, reason: str, decision: Decision, violations: Optional[List[str]] = None):
        self.reason = reason
        self.decision = decision
        self.violations = violations or []
        detail = f"; violations={self.violations}" if self.violations else ""
        super().__init__(f"PICEE-PA [{decision.value}] blocked execution: {reason}{detail}")


@dataclass(frozen=True)
class GuardedOutcome:
    """Structured result returned alongside AEB and optional AgID ModI/PDND envelope."""

    decision: Decision
    reason: str
    aeb: AEB
    result: Any = None
    modi_envelope: Optional[ModIInteropEnvelope] = None
    violations: Tuple[str, ...] = ()


class PiceePaGuard:
    """
    Stateful fail-closed guard wrapping AI agent tool calls for Public Administration.
    Connects technical enforcement, Merkle AEB audit trail, Consiglio di Stato non-exclusivity
    checks, and ModI/PDND interoperability packaging.
    """

    def __init__(
        self,
        ipa_code: str = "PA_SAMPLE_001",
        office_code: str = "UOR_TRANSIZIONE_DIGITALE",
        target_ipa: str = "AGID_PDND_GW",
        policy_id: str = "pa-ai-act-agid-169-2026",
        policy_version: str = "1.4.0",
        allowed_actions: Optional[set] = None,
        registered_agents: Optional[Dict[str, Dict[str, Any]]] = None,
    ):
        self.engine = PiceeEnforcementEngine(registered_agents=registered_agents)
        self.ledger = PiceeEvidenceLedger()
        self.gateway = InteropGateway(ipa_code=ipa_code, office_code=office_code)
        self.target_ipa = target_ipa
        self.policy_id = policy_id
        self.policy_version = policy_version
        self.allowed_actions = allowed_actions or set()
        self.policy_hash = sha256_canonical(
            {
                "policy_id": self.policy_id,
                "version": self.policy_version,
                "legal_basis": ["EU_AI_ACT_2024_1689_ART_14", "L_132_2025_ART_14", "AGID_DET_169_2026"],
            }
        )

    def _active_policies(self) -> Dict[str, Dict[str, Any]]:
        meta: Dict[str, Any] = {
            "version": self.policy_version,
            "hash": self.policy_hash,
        }
        if self.allowed_actions:
            meta["allowed_actions"] = set(self.allowed_actions)
        return {self.policy_id: meta}

    def execute_guarded(
        self,
        fn: Callable[..., Any],
        *args: Any,
        action: str,
        resource: str,
        purpose: str,
        action_class: ActionClass = ActionClass.L1,
        legal_framework: Optional[List[str]] = None,
        agent_id: str = "agent:pa-assistant",
        requester_id: str = "user:rup-01",
        requester_role: str = "RUP",
        rup_name: Optional[str] = None,
        rup_tax_code: Optional[str] = None,
        digital_signature_token: Optional[str] = None,
        is_exclusive_algorithmic: bool = False,
        rollback_strategy: Optional[str] = None,
        max_budget: Optional[float] = None,
        **kwargs: Any,
    ) -> GuardedOutcome:
        now_iso = datetime.now(timezone.utc).isoformat()
        fw = legal_framework or [
            "Reg. (UE) 2024/1689 Art. 14",
            "Legge 132/2025 Art. 14",
            "Det. AgID 169/2026",
            "L. 241/1990",
        ]

        approval = Approval(
            required=action_class in (ActionClass.L2, ActionClass.L3) and bool(
                action_class == ActionClass.L3 or digital_signature_token
            ),
            approval_id=f"app-{uuid.uuid4().hex[:8]}" if digital_signature_token else None,
            approver_id=rup_tax_code if digital_signature_token else None,
            approver_role=requester_role if digital_signature_token else None,
            signature=digital_signature_token,
            approved_at=now_iso if digital_signature_token else None,
        )

        rollback = (
            RollbackPlan(
                strategy=rollback_strategy,
                handler="picee.guard.compensate",
                rollback_payload={"resource": resource},
            )
            if rollback_strategy
            else None
        )

        aee = AEE(
            aee_id=f"aee-{uuid.uuid4().hex[:10]}",
            purpose=purpose,
            legal_framework=fw,
            requester={"id": requester_id, "role": requester_role, "organizational_unit": self.gateway.office_code},
            ai_agent={"id": agent_id, "model": "runtime-agent", "runtime_hash": self.policy_hash[:16]},
            delegation_chain=[],
            action_class=action_class,
            capability=Capability(action=action, resource=resource, max_budget=max_budget),
            approval=approval,
            policy=PolicyReference(policy_id=self.policy_id, version=self.policy_version, policy_hash=self.policy_hash),
            rollback_plan=rollback,
        )

        imputation: Optional[AdministrativeImputation] = None
        if rup_name and rup_tax_code:
            imputation = self.gateway.create_imputation(
                rup_name=rup_name,
                rup_tax_code=rup_tax_code,
                administrative_role=requester_role,
                digital_signature_token=digital_signature_token or "",
                is_exclusive=is_exclusive_algorithmic,
            )

        cds_ok, cds_violations = ConsiglioDiStatoValidator.validate_envelope(aee, imputation)
        if not cds_ok:
            aeb = self.ledger.append(
                aee=aee,
                decision=Decision.DENY,
                decision_reason=cds_violations[0],
                execution_status="blocked",
                side_effects=[],
                evaluated_at=now_iso,
                executed_at=now_iso,
            )
            raise PiceeGovernanceViolation(cds_violations[0], Decision.DENY, violations=cds_violations)

        decision, reason = self.engine.evaluate(aee, self._active_policies(), now_iso)
        if decision != Decision.ALLOW:
            aeb = self.ledger.append(
                aee=aee,
                decision=decision,
                decision_reason=reason,
                execution_status="blocked" if decision == Decision.DENY else "reviewed",
                side_effects=[],
                evaluated_at=now_iso,
                executed_at=now_iso,
            )
            raise PiceeGovernanceViolation(reason, decision)

        output = fn(*args, **kwargs)
        done_iso = datetime.now(timezone.utc).isoformat()
        aeb = self.ledger.append(
            aee=aee,
            decision=Decision.ALLOW,
            decision_reason=reason,
            execution_status="executed",
            side_effects=[{"action": action, "resource": resource, "status": "completed"}],
            evaluated_at=now_iso,
            executed_at=done_iso,
        )

        modi = None
        if imputation is not None:
            modi = self.gateway.export_modi_envelope(aeb, imputation, self.target_ipa)

        return GuardedOutcome(
            decision=Decision.ALLOW,
            reason=reason,
            aeb=aeb,
            result=output,
            modi_envelope=modi,
        )


def govern_pa_action(
    action: str,
    action_class: ActionClass = ActionClass.L1,
    purpose: str = "automated-administrative-support",
    resource_prefix: str = "proc",
    guard: Optional[PiceePaGuard] = None,
) -> Callable[[Callable[..., Any]], Callable[..., GuardedOutcome]]:
    """
    Decorator wrapping a Python tool or workflow step with fail-closed PICEE-PA governance.
    Pass `governance={...}` at call time to attach RUP imputation, eIDAS/SPID signature, or rollback_strategy.
    """
    active_guard = guard or PiceePaGuard()

    def decorator(fn: Callable[..., Any]) -> Callable[..., GuardedOutcome]:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> GuardedOutcome:
            gov = dict(kwargs.pop("governance", {}) or {})
            resource = gov.pop("resource", f"{resource_prefix}/{fn.__name__}")
            return active_guard.execute_guarded(
                fn,
                *args,
                action=action,
                resource=resource,
                purpose=gov.pop("purpose", purpose),
                action_class=gov.pop("action_class", action_class),
                **gov,
                **kwargs,
            )

        return wrapper

    return decorator
