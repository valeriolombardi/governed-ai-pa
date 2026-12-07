"""
PICEE-PA v2.0 MCP (Model Context Protocol) Governance Middleware
Intercepts JSON-RPC `tools/call` payloads from MCP clients/agents and enforces
Policy -> Identity -> Capability -> Execution -> Evidence + CdS 8472/2019 checks
before dispatching any underlying tool handler.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional

from .guard import PiceeGovernanceViolation, PiceePaGuard
from .models import ActionClass


class PiceeMcpMiddleware:
    """
    Zero-dependency fail-closed governance middleware for MCP (Model Context Protocol)
    tool servers in Public Administration environments.
    """

    def __init__(
        self,
        guard: Optional[PiceePaGuard] = None,
        tool_policies: Optional[Dict[str, ActionClass]] = None,
        default_class: ActionClass = ActionClass.L2,
    ):
        self.guard = guard or PiceePaGuard()
        self.tool_policies: Dict[str, ActionClass] = dict(tool_policies or {})
        self.default_class = default_class
        self._handlers: Dict[str, Callable[..., Any]] = {}

    def register_tool(
        self,
        name: str,
        handler: Callable[..., Any],
        action_class: Optional[ActionClass] = None,
    ) -> None:
        self._handlers[name] = handler
        if action_class is not None:
            self.tool_policies[name] = action_class

    def handle_jsonrpc(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluates an MCP JSON-RPC 2.0 `tools/call` message fail-closed.
        Governance metadata must be provided in `params.arguments._picee_governance`
        (or `params._meta.picee`). It is stripped before calling the tool handler.
        """
        req_id = request.get("id")
        if request.get("jsonrpc") != "2.0" or request.get("method") != "tools/call":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32600, "message": "PICEE_MCP: Unsupported JSON-RPC method or version"},
            }

        params = request.get("params") or {}
        tool_name = params.get("name")
        if not tool_name or tool_name not in self._handlers:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"PICEE_MCP: Unknown or unregistered tool '{tool_name}'"},
            }

        raw_args = dict(params.get("arguments") or {})
        meta_gov = (params.get("_meta") or {}).get("picee") or {}
        arg_gov = raw_args.pop("_picee_governance", None) or {}
        gov = {**meta_gov, **arg_gov}

        action_class_val = gov.pop("action_class", None) or self.tool_policies.get(tool_name, self.default_class)
        action_class = action_class_val if isinstance(action_class_val, ActionClass) else ActionClass(action_class_val)
        resource = gov.pop("resource", f"mcp/tool/{tool_name}")
        purpose = gov.pop("purpose", f"mcp-tools-call:{tool_name}")

        handler = self._handlers[tool_name]
        try:
            outcome = self.guard.execute_guarded(
                handler,
                action=f"mcp.{tool_name}",
                resource=resource,
                purpose=purpose,
                action_class=action_class,
                **gov,
                **raw_args,
            )
        except PiceeGovernanceViolation as exc:
            latest_aeb = self.guard.ledger._chain[-1].to_dict() if self.guard.ledger._chain else None
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": -32001,
                    "message": str(exc),
                    "data": {
                        "decision": exc.decision.value,
                        "reason": exc.reason,
                        "violations": exc.violations,
                        "aeb_hash": latest_aeb.get("evidence_hash") if latest_aeb else None,
                    },
                },
            }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": outcome.result,
                "isError": False,
                "_picee_evidence": {
                    "decision": outcome.decision.value,
                    "aeb_id": outcome.aeb.aeb_id,
                    "evidence_hash": outcome.aeb.evidence_hash,
                    "modi_message_id": outcome.modi_envelope.message_id if outcome.modi_envelope else None,
                },
            },
        }
